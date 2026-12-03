"""Tabelas de cartões, evidências, eventos, inbox, conflitos, quarentena, auditoria e jobs OCR web."""

from datetime import datetime
from typing import Any

from sqlalchemy import BigInteger, Boolean, ForeignKey, Index, Integer, String, Unicode, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from maximolock.infra.db import Base, JsonText, UtcDateTime


class Card(Base):
    __tablename__ = "cards"
    __table_args__ = (UniqueConstraint("site_id", "card_type", "serie", "serial", name="uq_card_scope"),
                      Index("ix_cards_state", "doc_state"), Index("ix_cards_tag", "site_id", "tag_code"))
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    site_id: Mapped[str] = mapped_column(ForeignKey("sites.id"))
    card_type: Mapped[str] = mapped_column(String(20))
    serial: Mapped[str] = mapped_column(String(40))
    serie: Mapped[str] = mapped_column(String(20), default="")
    model: Mapped[str] = mapped_column(String(40))
    prototype: Mapped[bool] = mapped_column(Boolean)
    doc_state: Mapped[str] = mapped_column(String(30))
    version: Mapped[int] = mapped_column(Integer)
    opened_at: Mapped[datetime] = mapped_column(UtcDateTime)
    opened_at_raw: Mapped[str] = mapped_column(String(40))
    tag_code: Mapped[str] = mapped_column(String(60))
    tag_level: Mapped[str | None] = mapped_column(String(20), nullable=True)
    tag_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    department_label: Mapped[str | None] = mapped_column(Unicode(160), nullable=True)
    snapshot: Mapped[Any] = mapped_column(JsonText)
    pending_fields: Mapped[Any] = mapped_column(JsonText)
    created_by: Mapped[str] = mapped_column(ForeignKey("users.id"))
    source_channel: Mapped[str] = mapped_column(String(20))
    clock_flag: Mapped[bool] = mapped_column(Boolean, default=False)
    baixa_confirmada_em: Mapped[datetime | None] = mapped_column(UtcDateTime, nullable=True)
    seq: Mapped[int] = mapped_column(BigInteger, index=True)


class Unlock(Base):
    __tablename__ = "unlocks"
    card_id: Mapped[str] = mapped_column(ForeignKey("cards.id"), primary_key=True)
    occurred_at: Mapped[datetime] = mapped_column(UtcDateTime, index=True)
    occurred_at_raw: Mapped[str] = mapped_column(String(40))
    snapshot: Mapped[Any] = mapped_column(JsonText)
    recorded_by: Mapped[str] = mapped_column(ForeignKey("users.id"))
    received_at: Mapped[datetime] = mapped_column(UtcDateTime)


class OsReference(Base):
    """Referência manual não verificada ou intenção; uma OS por cartão e vice-versa no escopo (RN02)."""

    __tablename__ = "os_references"
    __table_args__ = (UniqueConstraint("site_id", "numero", name="uq_os_scope"),)
    card_id: Mapped[str] = mapped_column(ForeignKey("cards.id"), primary_key=True)
    site_id: Mapped[str] = mapped_column(ForeignKey("sites.id"))
    numero: Mapped[str] = mapped_column(String(40))
    mode: Mapped[str] = mapped_column(String(30))


class Evidence(Base):
    __tablename__ = "evidences"
    __table_args__ = (Index("ix_evidence_card_phase", "card_id", "phase"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    card_id: Mapped[str] = mapped_column(ForeignKey("cards.id"))
    phase: Mapped[str] = mapped_column(String(10))
    mime: Mapped[str] = mapped_column(String(40))
    size: Mapped[int] = mapped_column(Integer)
    sha256: Mapped[str] = mapped_column(String(64))
    storage_key: Mapped[str] = mapped_column(String(80))
    key_version: Mapped[int] = mapped_column(Integer, default=1)
    origin: Mapped[str] = mapped_column(String(20))
    state: Mapped[str] = mapped_column(String(30))
    uploaded_by: Mapped[str] = mapped_column(ForeignKey("users.id"))
    received_at: Mapped[datetime] = mapped_column(UtcDateTime)


class CardEvent(Base):
    """Eventos aceitos, append-only lógico."""

    __tablename__ = "card_events"
    __table_args__ = (Index("ix_events_card_version", "card_id", "result_version"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    card_id: Mapped[str] = mapped_column(String(36))
    type: Mapped[str] = mapped_column(String(30))
    base_version: Mapped[int] = mapped_column(Integer)
    result_version: Mapped[int] = mapped_column(Integer)
    occurred_at_raw: Mapped[str] = mapped_column(String(40))
    received_at: Mapped[datetime] = mapped_column(UtcDateTime)
    actor_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    device_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    channel: Mapped[str] = mapped_column(String(20))
    payload: Mapped[Any] = mapped_column(JsonText)
    content_hash: Mapped[str] = mapped_column(String(64))
    seq: Mapped[int] = mapped_column(BigInteger, index=True)


class Inbox(Base):
    __tablename__ = "inbox"
    event_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    content_hash: Mapped[str] = mapped_column(String(64))
    actor_id: Mapped[str] = mapped_column(String(36))
    result: Mapped[Any] = mapped_column(JsonText)
    received_at: Mapped[datetime] = mapped_column(UtcDateTime)


class Conflict(Base):
    __tablename__ = "conflicts"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    card_id: Mapped[str] = mapped_column(String(36), index=True)
    event_id: Mapped[str] = mapped_column(String(36))
    reason: Mapped[str] = mapped_column(String(40))
    server_version: Mapped[int | None] = mapped_column(Integer, nullable=True)
    client_base_version: Mapped[int] = mapped_column(Integer)
    client_envelope: Mapped[Any] = mapped_column(JsonText)
    actor_id: Mapped[str] = mapped_column(String(36))
    status: Mapped[str] = mapped_column(String(20))
    decision: Mapped[str | None] = mapped_column(String(30), nullable=True)
    decision_reason: Mapped[str | None] = mapped_column(Unicode(500), nullable=True)
    decided_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime)
    decided_at: Mapped[datetime | None] = mapped_column(UtcDateTime, nullable=True)


class Quarantine(Base):
    __tablename__ = "quarantine"
    event_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    reason: Mapped[str] = mapped_column(String(40))
    envelope: Mapped[Any] = mapped_column(JsonText)
    actor_id: Mapped[str] = mapped_column(String(36))
    device_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    status: Mapped[str] = mapped_column(String(20))
    received_at: Mapped[datetime] = mapped_column(UtcDateTime)


class AuditEvent(Base):
    __tablename__ = "audit_events"
    id: Mapped[int] = mapped_column(BigInteger().with_variant(Integer, "sqlite"), primary_key=True,
                                    autoincrement=True)
    resource_id: Mapped[str] = mapped_column(String(36), index=True)
    actor_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    device_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    action: Mapped[str] = mapped_column(String(40))
    before: Mapped[Any] = mapped_column(JsonText, nullable=True)
    after: Mapped[Any] = mapped_column(JsonText, nullable=True)
    reason: Mapped[str | None] = mapped_column(Unicode(500), nullable=True)
    event_at: Mapped[str | None] = mapped_column(String(40), nullable=True)
    received_at: Mapped[datetime] = mapped_column(UtcDateTime)


class RecognitionJob(Base):
    """Job OCR do PC: separado do cartão, com proprietário e expiração (RF23)."""

    __tablename__ = "recognition_jobs"
    __table_args__ = (UniqueConstraint("owner_id", "idempotency_key", name="uq_job_owner_key"),
                      Index("ix_jobs_status", "status"))
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    idempotency_key: Mapped[str] = mapped_column(String(64))
    upload_key: Mapped[str] = mapped_column(String(80))
    sha256: Mapped[str] = mapped_column(String(64))
    mime: Mapped[str] = mapped_column(String(40))
    status: Mapped[str] = mapped_column(String(20))
    model_version: Mapped[str | None] = mapped_column(String(80), nullable=True)
    result: Mapped[Any] = mapped_column(JsonText, nullable=True)
    error: Mapped[str | None] = mapped_column(String(80), nullable=True)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime)
    started_at: Mapped[datetime | None] = mapped_column(UtcDateTime, nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(UtcDateTime, nullable=True)
    expires_at: Mapped[datetime] = mapped_column(UtcDateTime)
