"""Consulta autorizada de cartões e histórico (RF08, RF12, RF17). Inclui cartões após a janela do painel."""

from typing import Any

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from maximolock.config import Settings
from maximolock.domain.enums import Role
from maximolock.domain.errors import NotFound
from maximolock.infra.models_cards import AuditEvent, Card, CardEvent, Conflict, Evidence, Unlock
from maximolock.infra.models_catalog import User
from maximolock.services.common import Actor
from maximolock.services.evidence import can_view_photos


def _summary(card: Card, unlock: Unlock | None) -> dict[str, Any]:
    return {"id": card.id, "serial": card.serial, "type": card.card_type, "siteId": card.site_id,
            "tag": card.tag_code, "tagLevel": card.tag_level, "department": card.department_label,
            "docState": card.doc_state, "version": card.version, "openedAt": card.opened_at_raw,
            "unlockAt": unlock.occurred_at_raw if unlock else None,
            "baixaConfirmada": card.baixa_confirmada_em is not None, "prototype": card.prototype}


def search(session: Session, actor: Actor, q: str | None = None, state: str | None = None,
           limit: int = 50, offset: int = 0) -> dict[str, Any]:
    stmt = select(Card, Unlock).outerjoin(Unlock, Unlock.card_id == Card.id).where(
        Card.site_id.in_(sorted(actor.site_ids)))
    if q:
        term = q.strip().upper()
        stmt = stmt.where(or_(Card.serial == q.strip(), Card.id == q.strip(),
                              Card.tag_code.like(f"{term}%"), Card.serial.like(f"%{q.strip()}%")))
    if state == "ativos":
        stmt = stmt.where(Card.baixa_confirmada_em.is_(None))
    elif state == "baixados":
        stmt = stmt.where(Card.baixa_confirmada_em.is_not(None))
    rows = session.execute(stmt.order_by(Card.opened_at.desc()).limit(min(limit, 200)).offset(offset)).all()
    return {"items": [_summary(c, u) for c, u in rows], "limit": limit, "offset": offset}


def detail(session: Session, settings: Settings, actor: Actor, card_id: str) -> dict[str, Any]:
    card = session.get(Card, card_id)
    if card is None or card.site_id not in actor.site_ids:
        raise NotFound("NAO_ENCONTRADO", "cartão não encontrado")
    unlock = session.get(Unlock, card_id)
    data = _summary(card, unlock)
    sensitive = actor.role in (Role.OPERADOR, Role.ADMIN)
    data["snapshot"] = card.snapshot if sensitive else _minimal(card.snapshot)
    data["unlock"] = (unlock.snapshot if sensitive else None) if unlock else None
    data["pendingFields"] = card.pending_fields
    data["evidences"] = [
        {"id": e.id, "phase": e.phase, "state": e.state, "sha256": e.sha256, "mime": e.mime,
         "receivedAt": e.received_at.isoformat(), "viewable": can_view_photos(actor)}
        for e in session.execute(select(Evidence).where(Evidence.card_id == card_id)).scalars()]
    data["conflicts"] = [
        {"id": c.id, "reason": c.reason, "status": c.status, "eventId": c.event_id}
        for c in session.execute(select(Conflict).where(Conflict.card_id == card_id)).scalars()]
    names = dict(session.execute(select(User.id, User.display_name)).all())
    data["events"] = [
        {"id": e.id, "type": e.type, "version": e.result_version, "occurredAt": e.occurred_at_raw,
         "receivedAt": e.received_at.astimezone(settings.timezone).isoformat(), "channel": e.channel,
         "actor": names.get(e.actor_id, "")}
        for e in session.execute(select(CardEvent).where(CardEvent.card_id == card_id)
                                 .order_by(CardEvent.result_version)).scalars()]
    if actor.role == Role.ADMIN:
        data["audit"] = [
            {"action": a.action, "actor": names.get(a.actor_id or "", ""), "reason": a.reason,
             "before": a.before, "after": a.after, "receivedAt": a.received_at.isoformat()}
            for a in session.execute(select(AuditEvent).where(AuditEvent.resource_id == card_id)
                                     .order_by(AuditEvent.id)).scalars()]
    return data


def find_by_serial(session: Session, actor: Actor, serial: str) -> list[dict[str, Any]]:
    rows = session.execute(select(Card, Unlock).outerjoin(Unlock, Unlock.card_id == Card.id).where(
        Card.site_id.in_(sorted(actor.site_ids)), Card.serial == serial.strip())).all()
    return [_summary(c, u) for c, u in rows]


def _minimal(snapshot: dict[str, Any]) -> dict[str, Any]:
    """Perfil consulta: sem nomes de pessoas (ADR-006)."""
    keep = ("tag", "departamento", "os", "descricaoServico", "localServico")
    return {k: snapshot.get(k) for k in keep}
