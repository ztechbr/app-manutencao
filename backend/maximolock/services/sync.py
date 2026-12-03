"""Recepção idempotente de eventos (ADR-003, docs/sync.md). ACK somente após commit."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from maximolock.config import Settings
from maximolock.domain import cards as rules
from maximolock.domain.canonical import content_hash
from maximolock.domain.enums import Channel, EventResult, EventType
from maximolock.domain.errors import ConflictDetected, DomainError, Forbidden, ValidationFailed
from maximolock.infra.db import utcnow
from maximolock.infra.models_cards import Card, CardEvent, Conflict, Evidence, Inbox, Quarantine
from maximolock.infra.models_catalog import OfflineGrant
from maximolock.services import card_apply
from maximolock.services.common import Actor, audit, new_id, next_seq


@dataclass(frozen=True)
class Envelope:
    event_id: str
    card_id: str
    base_version: int
    type: EventType
    occurred_at: str
    payload: dict[str, Any]
    grant_id: str | None = None
    recorded_at: str | None = None

    def hash(self) -> str:
        return content_hash(self.card_id, self.base_version, self.type.value, self.occurred_at, self.payload)

    def as_dict(self) -> dict[str, Any]:
        return {"eventId": self.event_id, "cardId": self.card_id, "baseVersion": self.base_version,
                "type": self.type.value, "occurredAt": self.occurred_at, "payload": self.payload,
                "grantId": self.grant_id, "recordedAt": self.recorded_at}


def _result(env: Envelope, result: EventResult, version: int | None, code: str | None = None,
            message: str | None = None, pending: list[str] | None = None) -> dict[str, Any]:
    return {"eventId": env.event_id, "cardId": env.card_id, "result": result.value, "serverVersion": version,
            "receivedAt": utcnow().isoformat(), "errorCode": code, "message": message,
            "pendingEvidenceIds": pending or []}


def _parse_instant(raw: str) -> datetime:
    try:
        value = datetime.fromisoformat(raw)
    except ValueError as exc:
        raise ValidationFailed("DATA_INVALIDA", "data/hora inválida", ["occurredAt"]) from exc
    if value.tzinfo is None:
        raise ValidationFailed("DATA_SEM_FUSO", "data/hora exige deslocamento de fuso", ["occurredAt"])
    return value


def _quarantine_reason(session: Session, settings: Settings, actor: Actor, env: Envelope) -> str | None:
    """Eventos mobile exigem concessão offline válida no instante em que foram registrados no aparelho
    (recordedAt), distinto da data/hora de negócio escrita na ficha (AT72/AT73)."""
    if actor.channel != Channel.MOBILE:
        return None
    if not env.grant_id or not env.recorded_at:
        return "CONCESSAO_AUSENTE"
    try:
        recorded = _parse_instant(env.recorded_at)
    except ValidationFailed:
        return "REGISTRO_SEM_HORARIO"
    grant = session.get(OfflineGrant, env.grant_id)
    if grant is None or grant.user_id != actor.user_id or grant.device_id != actor.device_id:
        return "CONCESSAO_INVALIDA"
    if grant.revoked:
        return "CONCESSAO_REVOGADA"
    tolerance = timedelta(minutes=settings.clock_tolerance_minutes)
    if not (grant.issued_at - tolerance <= recorded <= grant.expires_at):
        return "FORA_DA_CONCESSAO"
    return None


def _pending_evidence(session: Session, card_id: str, declared: list[str]) -> list[str]:
    done = {e.id for e in session.query(Evidence).filter(Evidence.card_id == card_id)
            if e.state == "VALIDADA_SERVIDOR"}
    return [e for e in declared if e not in done]


def process_event(session: Session, settings: Settings, actor: Actor, env: Envelope) -> dict[str, Any]:
    digest = env.hash()
    previous = session.get(Inbox, env.event_id)
    if previous is not None:
        if previous.actor_id != actor.user_id:
            raise Forbidden("SEM_PERMISSAO", "evento pertence a outro usuário")
        if previous.content_hash == digest:
            stored = dict(previous.result)
            if stored["result"] == EventResult.ACCEPTED.value:
                stored["result"] = EventResult.DUPLICATE.value
            return stored
        return _record_conflict(session, actor, env, "EVENTO_REUTILIZADO", None, store_inbox=False)
    actor.require_write_channel()
    rules.check_can_record(actor.role)
    occurred = _parse_instant(env.occurred_at)
    reason = _quarantine_reason(session, settings, actor, env)
    if reason is not None:
        session.add(Quarantine(event_id=env.event_id, reason=reason, envelope=env.as_dict(),
                               actor_id=actor.user_id, device_id=actor.device_id, status="EM_REVISAO",
                               received_at=utcnow()))
        audit(session, env.card_id, "EVENTO_EM_QUARENTENA", actor, reason=reason)
        result = _result(env, EventResult.QUARANTINED, None, reason, "evento retido para revisão")
        _store_inbox(session, actor, env, digest, result)
        return result
    clock_flag = occurred > utcnow() + timedelta(minutes=settings.clock_tolerance_minutes)
    nested = session.begin_nested()
    try:
        result = _apply(session, actor, env, occurred, clock_flag)
        _store_inbox(session, actor, env, digest, result)
        nested.commit()
        return result
    except ConflictDetected as exc:
        nested.rollback()
        card = session.get(Card, env.card_id)
        return _record_conflict(session, actor, env, exc.code, card.version if card else None)
    except (ValidationFailed, Forbidden) as exc:
        nested.rollback()
        card = session.get(Card, env.card_id)
        result = _result(env, EventResult.REJECTED, card.version if card else None, exc.code, exc.message)
        if exc.code != "CARTAO_NAO_ENCONTRADO":
            _store_inbox(session, actor, env, digest, result)
        return result
    except IntegrityError:
        nested.rollback()
        if session.get(Inbox, env.event_id) is not None:
            return process_event(session, settings, actor, env)
        return _record_conflict(session, actor, env, "CONCORRENCIA", None)


def _apply(session: Session, actor: Actor, env: Envelope, occurred: datetime, clock_flag: bool
           ) -> dict[str, Any]:
    if env.type == EventType.OPENING_RECORDED:
        if env.base_version != 0:
            raise ConflictDetected("VERSAO_DIVERGENTE", "abertura exige versão base 0")
        card = card_apply.apply_opening(session, actor, env.card_id, env.payload, occurred, env.occurred_at,
                                        clock_flag)
    else:
        found = session.get(Card, env.card_id)
        if found is None:
            raise ValidationFailed("CARTAO_NAO_ENCONTRADO", "abertura ainda não recebida pelo servidor")
        card = found
        if env.type == EventType.UNLOCK_RECORDED:
            card_apply.apply_unlock(session, actor, card, env.base_version, env.payload, occurred,
                                    env.occurred_at)
        else:
            card_apply.apply_correction(session, actor, card, env.base_version, env.payload)
    session.add(CardEvent(id=env.event_id, card_id=card.id, type=env.type.value, base_version=env.base_version,
                          result_version=card.version, occurred_at_raw=env.occurred_at, received_at=utcnow(),
                          actor_id=actor.user_id, device_id=actor.device_id, channel=actor.channel.value,
                          payload=env.payload, content_hash=env.hash(), seq=next_seq(session)))
    declared = env.payload.get("evidenceIds") or []
    session.flush()
    return _result(env, EventResult.ACCEPTED, card.version, pending=_pending_evidence(session, card.id, declared))


def _store_inbox(session: Session, actor: Actor, env: Envelope, digest: str, result: dict[str, Any]) -> None:
    session.add(Inbox(event_id=env.event_id, content_hash=digest, actor_id=actor.user_id, result=result,
                      received_at=utcnow()))
    session.flush()


def _record_conflict(session: Session, actor: Actor, env: Envelope, code: str, version: int | None,
                     store_inbox: bool = True) -> dict[str, Any]:
    """Conflito preserva ambos os valores para revisão administrativa; nunca sobrescreve histórico."""
    session.add(Conflict(id=new_id(), card_id=env.card_id, event_id=env.event_id, reason=code,
                         server_version=version, client_base_version=env.base_version,
                         client_envelope=env.as_dict(), actor_id=actor.user_id, status="ABERTO",
                         created_at=utcnow()))
    audit(session, env.card_id, "CONFLITO_REGISTRADO", actor, reason=code)
    result = _result(env, EventResult.CONFLICT, version, code, "conflito encaminhado para revisão")
    if store_inbox:
        _store_inbox(session, actor, env, env.hash(), result)
    return result


def safe_process(session: Session, settings: Settings, actor: Actor, env: Envelope) -> dict[str, Any]:
    """Para lotes: erros de permissão viram resultado individual sem abortar os demais."""
    try:
        return process_event(session, settings, actor, env)
    except DomainError as exc:
        return _result(env, EventResult.REJECTED, None, exc.code, exc.message)
