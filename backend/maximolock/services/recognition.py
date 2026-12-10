"""Jobs OCR do PC: upload privado, fila limitada, proprietário, cancelamento e expiração (RF23, ADR-020)."""

import hashlib
from datetime import timedelta
from typing import Any

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from maximolock.config import Settings
from maximolock.domain.enums import Channel, JobStatus, Role
from maximolock.domain.errors import ConflictDetected, Forbidden, NotFound, ValidationFailed
from maximolock.infra.db import utcnow
from maximolock.infra.evidence_store import EvidenceStore
from maximolock.infra.models_cards import RecognitionJob
from maximolock.services.common import Actor, audit, new_id
from maximolock.services.evidence import inspect_image


class QueueFull(Exception):
    """Fila do worker saturada: erro recuperável (503); formulário manual continua disponível."""


def _require_web(actor: Actor) -> None:
    if actor.channel != Channel.WEB:
        raise Forbidden("CANAL_NAO_PERMITIDO", "OCR do servidor é exclusivo do web operacional")
    actor.require_role(Role.OPERADOR, Role.ADMIN)


def _view(job: RecognitionJob) -> dict[str, Any]:
    return {"id": job.id, "status": job.status, "modelVersion": job.model_version, "result": job.result,
            "error": job.error, "createdAt": job.created_at.isoformat(), "expiresAt": job.expires_at.isoformat(),
            "sha256": job.sha256}


def create_job(session: Session, settings: Settings, uploads: EvidenceStore, actor: Actor,
               idempotency_key: str, data: bytes) -> dict[str, Any]:
    _require_web(actor)
    if not idempotency_key or len(idempotency_key) > 64:
        raise ValidationFailed("CHAVE_INVALIDA", "chave de idempotência inválida", ["idempotencyKey"])
    existing = session.execute(select(RecognitionJob).where(
        RecognitionJob.owner_id == actor.user_id, RecognitionJob.idempotency_key == idempotency_key)).scalar()
    sha = hashlib.sha256(data).hexdigest()
    if existing is not None:
        if existing.sha256 != sha:
            raise ConflictDetected("CHAVE_REUTILIZADA", "chave já usada com outro arquivo")
        return _view(existing)
    info = inspect_image(data, settings)
    active = session.execute(select(func.count()).select_from(RecognitionJob).where(
        RecognitionJob.status.in_([JobStatus.QUEUED.value, JobStatus.RUNNING.value]))).scalar_one()
    if active >= settings.ocr_queue_limit:
        raise QueueFull("fila de reconhecimento cheia")
    job_id = new_id()
    key = uploads.put(job_id, sha, data)
    now = utcnow()
    job = RecognitionJob(id=job_id, owner_id=actor.user_id, idempotency_key=idempotency_key, upload_key=key,
                         sha256=sha, mime=info.mime, status=JobStatus.QUEUED.value, created_at=now,
                         expires_at=now + timedelta(minutes=settings.ocr_job_ttl_minutes))
    session.add(job)
    audit(session, job_id, "OCR_JOB_CRIADO", actor)
    return _view(job)


def owned_job(session: Session, actor: Actor, job_id: str) -> RecognitionJob:
    job = session.get(RecognitionJob, job_id)
    if job is None or job.owner_id != actor.user_id:
        raise NotFound("NAO_ENCONTRADO", "job não encontrado")
    return job


def get_job(session: Session, actor: Actor, job_id: str) -> dict[str, Any]:
    _require_web(actor)
    job = owned_job(session, actor, job_id)
    if job.expires_at <= utcnow() and job.status in (JobStatus.QUEUED.value, JobStatus.RUNNING.value):
        job.status, job.error = JobStatus.EXPIRED.value, "TEMPO_ESGOTADO"
    return _view(job)


def cancel_job(session: Session, actor: Actor, job_id: str) -> dict[str, Any]:
    _require_web(actor)
    job = owned_job(session, actor, job_id)
    session.execute(update(RecognitionJob).where(
        RecognitionJob.id == job_id,
        RecognitionJob.status.in_([JobStatus.QUEUED.value, JobStatus.RUNNING.value]))
        .values(status=JobStatus.CANCELLED.value, finished_at=utcnow()))
    session.refresh(job)
    return _view(job)


def read_upload(session: Session, uploads: EvidenceStore, actor: Actor, job_id: str) -> bytes:
    """Promove a imagem do job a evidência sem novo upload do usuário."""
    job = owned_job(session, actor, job_id)
    if job.expires_at <= utcnow() or not uploads.exists(job.upload_key):
        raise ValidationFailed("UPLOAD_EXPIRADO", "imagem temporária expirou; selecione o arquivo novamente")
    return uploads.get(job.upload_key, job.id, job.sha256)
