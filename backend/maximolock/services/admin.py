"""Decisão de conflitos e quarentena, sempre auditada (RF12, RF16, AT16, AT23, AT73)."""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from maximolock.config import Settings
from maximolock.domain.cards import CORRECTABLE
from maximolock.domain.enums import EventType, Role
from maximolock.domain.errors import NotFound, ValidationFailed
from maximolock.infra.db import utcnow
from maximolock.infra.models_cards import Card, Conflict, Quarantine
from maximolock.infra.models_catalog import Device, Proposal, User
from maximolock.services import card_apply
from maximolock.services.common import Actor, audit


def list_conflicts(session: Session, admin: Actor, status: str = "ABERTO") -> list[dict[str, Any]]:
    admin.require_role(Role.ADMIN)
    rows = session.execute(select(Conflict).where(Conflict.status == status)
                           .order_by(Conflict.created_at)).scalars()
    out = []
    for c in rows:
        card = session.get(Card, c.card_id)
        if card is not None and card.site_id not in admin.site_ids:
            continue
        out.append({"id": c.id, "cardId": c.card_id, "serial": card.serial if card else None,
                    "reason": c.reason, "serverVersion": c.server_version,
                    "clientBaseVersion": c.client_base_version, "clientEnvelope": c.client_envelope,
                    "serverSnapshot": card.snapshot if card else None, "createdAt": c.created_at.isoformat()})
    return out


def decide_conflict(session: Session, settings: Settings, admin: Actor, conflict_id: str, decision: str,
                    reason: str) -> dict[str, Any]:
    """MANTER_SERVIDOR preserva o estado central; APLICAR_COMO_CORRECAO aplica os campos do cliente como
    correção versionada. Em ambos os casos o envelope do cliente permanece preservado no conflito."""
    admin.require_role(Role.ADMIN)
    admin.require_write_channel()
    conflict = session.get(Conflict, conflict_id)
    if conflict is None or conflict.status != "ABERTO":
        raise NotFound("NAO_ENCONTRADO", "conflito não encontrado ou já decidido")
    if len(reason.strip()) < 5:
        raise ValidationFailed("MOTIVO_OBRIGATORIO", "justificativa obrigatória", ["reason"])
    card = session.get(Card, conflict.card_id)
    if card is not None:
        admin.require_site(card.site_id)
    if decision == "APLICAR_COMO_CORRECAO":
        if card is None:
            raise ValidationFailed("SEM_CARTAO", "cartão inexistente no servidor")
        env = conflict.client_envelope
        changes = {k: v for k, v in env["payload"].items()
                   if k in CORRECTABLE and v is not None}
        if env["type"] == EventType.UNLOCK_RECORDED.value:
            changes = {"observacao": f"Desbloqueio divergente recebido em {env['occurredAt']}"}
        if not changes:
            raise ValidationFailed("SEM_ALTERACOES", "nada aplicável como correção")
        card_apply.apply_correction(session, admin, card, card.version,
                                    {"motivo": reason, "changes": changes})
    elif decision != "MANTER_SERVIDOR":
        raise ValidationFailed("DECISAO_INVALIDA", "decisão inválida", ["decision"])
    conflict.status, conflict.decision = "DECIDIDO", decision
    conflict.decision_reason, conflict.decided_by, conflict.decided_at = reason.strip(), admin.user_id, utcnow()
    audit(session, conflict.card_id, f"CONFLITO_{decision}", admin, reason=reason,
          before={"conflictId": conflict.id})
    if card is not None:
        card_apply.refresh_baixa(session, card, admin)
    return {"id": conflict.id, "status": conflict.status, "decision": decision}


def list_quarantine(session: Session, admin: Actor) -> list[dict[str, Any]]:
    admin.require_role(Role.ADMIN)
    rows = session.execute(select(Quarantine).where(Quarantine.status == "EM_REVISAO")).scalars()
    return [{"eventId": q.event_id, "reason": q.reason, "actorId": q.actor_id, "deviceId": q.device_id,
             "envelope": q.envelope, "receivedAt": q.received_at.isoformat()} for q in rows]


def list_proposals(session: Session, admin: Actor, status: str = "PENDENTE") -> list[dict[str, Any]]:
    """Fila de cadastros provisórios para validação humana (RF03)."""
    admin.require_role(Role.ADMIN)
    rows = session.execute(select(Proposal).where(Proposal.status == status,
                                                  Proposal.site_id.in_(sorted(admin.site_ids)))
                           .order_by(Proposal.created_at)).scalars()
    return [{"id": p.id, "kind": p.kind, "value": p.value, "details": p.details or {}, "siteId": p.site_id,
             "createdAt": p.created_at.isoformat()} for p in rows]


def list_devices(session: Session, admin: Actor) -> list[dict[str, Any]]:
    admin.require_role(Role.ADMIN)
    users = {u.id: u for u in session.execute(select(User)).scalars()}
    return [{"id": d.id, "user": users[d.user_id].login if d.user_id in users else "", "platform": d.platform,
             "revoked": d.revoked, "lastContactAt": d.last_contact_at.isoformat() if d.last_contact_at else None,
             "appVersion": d.app_version} for d in session.execute(select(Device)).scalars()]
