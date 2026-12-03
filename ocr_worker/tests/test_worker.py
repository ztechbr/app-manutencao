"""Worker OCR: reivindicação atômica, motor não provisionado, timeout, cancelamento descarta resultado."""

import hashlib
import secrets
import time
from datetime import timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from maximolock.config import Settings
from maximolock.domain.enums import JobStatus
from maximolock.infra.db import Database, utcnow
from maximolock.infra.evidence_store import EvidenceStore
from maximolock.infra.migrate import upgrade
from maximolock.infra.models_cards import RecognitionJob
from maximolock.seed import seed, user_id
from maximolock_ocr.engine import Engine, Reading, UnprovisionedEngine, load_engine, read_with_timeout
from maximolock_ocr.worker import claim, process_one


class FakeEngine:
    model_version = "fake-1"

    def read(self, image: bytes) -> Reading:
        return Reading({"serial": "123456"}, self.model_version)


class SlowEngine:
    model_version = "slow-1"

    def read(self, image: bytes) -> Reading:
        time.sleep(5)
        return Reading({}, self.model_version)


@pytest.fixture
def env(tmp_path: Path) -> tuple[Database, EvidenceStore]:
    settings = Settings(database_url=f"sqlite:///{(tmp_path / 'w.db').as_posix()}", evidence_dir=tmp_path / "ev",
                        upload_dir=tmp_path / "up", evidence_key=secrets.token_bytes(32),
                        upload_key=secrets.token_bytes(32), grant_key_seed=secrets.token_bytes(32),
                        timezone=ZoneInfo("America/Sao_Paulo"), cookie_secure=False)
    upgrade(settings.database_url)
    db = Database(settings.database_url)
    with db.unit_of_work() as session:
        seed(session, "Senha-Demo-123")
    return db, EvidenceStore(settings.upload_dir, settings.upload_key)


def make_job(db: Database, uploads: EvidenceStore, key: str = "k1") -> str:
    data = b"imagem-sintetica-" + key.encode()
    sha = hashlib.sha256(data).hexdigest()
    job_id = f"00000000-0000-4000-8000-{secrets.token_hex(6)}"
    storage = uploads.put(job_id, sha, data)
    now = utcnow()
    with db.unit_of_work() as session:
        session.add(RecognitionJob(id=job_id, owner_id=user_id("u-op"), idempotency_key=key, upload_key=storage,
                                   sha256=sha, mime="image/png", status=JobStatus.QUEUED.value, created_at=now,
                                   expires_at=now + timedelta(minutes=30)))
    return job_id


def status(db: Database, job_id: str) -> RecognitionJob:
    with db.unit_of_work() as session:
        job = session.get(RecognitionJob, job_id)
        assert job is not None
        session.expunge(job)
        return job


def direct(engine: Engine, image: bytes, timeout_s: float) -> Reading:
    return engine.read(image)


def test_job_done_with_raw_fields(env: tuple[Database, EvidenceStore]) -> None:
    db, uploads = env
    job_id = make_job(db, uploads)
    assert process_one(db, uploads, FakeEngine(), 4, reader=direct) == job_id
    job = status(db, job_id)
    assert job.status == "DONE" and job.result == {"fields": {"serial": "123456"}} and job.model_version == "fake-1"
    assert process_one(db, uploads, FakeEngine(), 4, reader=direct) is None


def test_unprovisioned_model_fails_recoverably(env: tuple[Database, EvidenceStore], tmp_path: Path) -> None:
    db, uploads = env
    assert isinstance(load_engine(None), UnprovisionedEngine)
    assert isinstance(load_engine(tmp_path), UnprovisionedEngine)
    job_id = make_job(db, uploads)
    process_one(db, uploads, UnprovisionedEngine(), 4, reader=direct)
    job = status(db, job_id)
    assert job.status == "FAILED" and job.error == "MODELO_NAO_PROVISIONADO"


def test_cancelled_while_running_discards_result(env: tuple[Database, EvidenceStore]) -> None:
    db, uploads = env
    job_id = make_job(db, uploads)

    def cancel_then_read(engine: Engine, image: bytes, timeout_s: float) -> Reading:
        with db.unit_of_work() as session:
            job = session.get(RecognitionJob, job_id)
            assert job is not None
            job.status = JobStatus.CANCELLED.value
        return engine.read(image)

    process_one(db, uploads, FakeEngine(), 4, reader=cancel_then_read)
    job = status(db, job_id)
    assert job.status == "CANCELLED" and job.result is None


def test_claim_is_exclusive(env: tuple[Database, EvidenceStore]) -> None:
    db, uploads = env
    make_job(db, uploads)
    with db.unit_of_work() as s1:
        assert claim(s1) is not None
    with db.unit_of_work() as s2:
        assert claim(s2) is None


def test_timeout_kills_child_process() -> None:
    start = time.monotonic()
    with pytest.raises(TimeoutError):
        read_with_timeout(SlowEngine(), b"x", 1.0)
    assert time.monotonic() - start < 4.5
    assert read_with_timeout(FakeEngine(), b"x", 10).fields == {"serial": "123456"}
