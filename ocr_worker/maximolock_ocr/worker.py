"""Laço do worker: reivindica job atômico, lê upload privado, aplica timeout e grava só se não cancelado."""

import argparse
import logging
import time
from collections.abc import Callable
from pathlib import Path

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from maximolock.config import Settings, load_settings
from maximolock.domain.enums import JobStatus
from maximolock.infra.db import Database, utcnow
from maximolock.infra.evidence_store import EvidenceStore
from maximolock.infra.models_cards import RecognitionJob
from maximolock_ocr.engine import Engine, EngineUnavailable, Reading, load_engine, read_with_timeout

log = logging.getLogger("maximolock_ocr")
Reader = Callable[[Engine, bytes, float], Reading]


def expire_stale(session: Session) -> int:
    result = session.execute(update(RecognitionJob).where(
        RecognitionJob.status.in_([JobStatus.QUEUED.value, JobStatus.RUNNING.value]),
        RecognitionJob.expires_at <= utcnow()).values(status=JobStatus.EXPIRED.value, error="TEMPO_ESGOTADO"))
    return int(getattr(result, "rowcount", 0) or 0)


def claim(session: Session) -> RecognitionJob | None:
    """Reivindicação com UPDATE condicional: dois workers nunca processam o mesmo job."""
    for job_id in session.execute(select(RecognitionJob.id).where(RecognitionJob.status == JobStatus.QUEUED.value)
                                  .order_by(RecognitionJob.created_at).limit(5)).scalars():
        won = session.execute(update(RecognitionJob).where(
            RecognitionJob.id == job_id, RecognitionJob.status == JobStatus.QUEUED.value)
            .values(status=JobStatus.RUNNING.value, started_at=utcnow()))
        if getattr(won, "rowcount", 0) == 1:
            return session.get(RecognitionJob, job_id)
    return None


def finish(session: Session, job_id: str, **values: object) -> bool:
    """Resultado de job cancelado/expirado é descartado (WHERE status=RUNNING)."""
    done = session.execute(update(RecognitionJob).where(
        RecognitionJob.id == job_id, RecognitionJob.status == JobStatus.RUNNING.value)
        .values(finished_at=utcnow(), **values))
    return getattr(done, "rowcount", 0) == 1


def process_one(db: Database, uploads: EvidenceStore, engine: Engine, timeout_s: float,
                reader: Reader = read_with_timeout) -> str | None:
    with db.unit_of_work() as session:
        expire_stale(session)
        job = claim(session)
        if job is None:
            return None
        job_id, key, sha = job.id, job.upload_key, job.sha256
    try:
        image = uploads.get(key, job_id, sha)
        reading = reader(engine, image, timeout_s)
        values: dict[str, object] = {"status": JobStatus.DONE.value, "result": {"fields": reading.fields},
                                     "model_version": reading.model_version}
    except (EngineUnavailable, TimeoutError) as exc:
        values = {"status": JobStatus.FAILED.value, "error": str(exc)[:80], "model_version": engine.model_version}
    except Exception:
        log.exception("falha no job %s", job_id)
        values = {"status": JobStatus.FAILED.value, "error": "FALHA_INTERNA", "model_version": engine.model_version}
    with db.unit_of_work() as session:
        if not finish(session, job_id, **values):
            log.info("job %s cancelado/expirado; resultado descartado", job_id)
    return job_id


def run(settings: Settings, model_dir: Path | None, timeout_s: float, poll_s: float) -> None:
    db = Database(settings.database_url)
    uploads = EvidenceStore(settings.upload_dir, settings.upload_key)
    engine = load_engine(model_dir)
    log.info("worker OCR iniciado; modelo=%s", engine.model_version)
    while True:
        if process_one(db, uploads, engine, timeout_s) is None:
            time.sleep(poll_s)


def main() -> None:
    from maximolock.cli import load_env

    parser = argparse.ArgumentParser(prog="maximolock_ocr")
    parser.add_argument("--env-file", default="var/secrets.env")
    parser.add_argument("--model-dir", type=Path, default=None)
    parser.add_argument("--timeout", type=float, default=4.0)
    parser.add_argument("--poll", type=float, default=0.5)
    args = parser.parse_args()
    load_env(Path(args.env_file))
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    run(load_settings(), args.model_dir, args.timeout, args.poll)


if __name__ == "__main__":
    main()
