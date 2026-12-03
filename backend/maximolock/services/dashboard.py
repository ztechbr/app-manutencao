"""Projeção do painel (RF11/RN06/RF21): classificação no servidor a cada consulta, por escopo do usuário."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from sqlalchemy import false, func, or_, select
from sqlalchemy.orm import Session

from maximolock.config import Settings
from maximolock.domain import tags as tag_rules
from maximolock.domain import window
from maximolock.domain.enums import CardType, DocState, Presentation
from maximolock.infra.db import utcnow
from maximolock.infra.models_cards import Card, CardEvent, Conflict, Evidence, Unlock
from maximolock.infra.models_catalog import Device, User
from maximolock.services.card_apply import open_conflict_card_ids
from maximolock.services.common import Actor


@dataclass(frozen=True)
class Filters:
    card_type: str | None = None
    tag: str | None = None
    tag_scope: str = "direto"  # direto | relacionados
    level: str | None = None
    serial: str | None = None
    department: str | None = None
    os_numero: str | None = None
    site_id: str | None = None


def _os_text(snapshot: dict[str, Any]) -> str:
    os_data = snapshot.get("os") or {}
    if os_data.get("mode") == "REFERENCIA_NAO_VERIFICADA":
        return f"Referência não verificada: {os_data.get('numero')}"
    if os_data.get("mode") == "INTENCAO":
        return "Intenção de criação — integração futura"
    return "Integração futura"


def _status(card: Card, presentation: Presentation) -> str:
    if presentation == Presentation.NEUTRO:
        return "Desbloqueio confirmado"
    if card.doc_state == DocState.DESBLOQUEIO_REGISTRADO.value:
        return "Desbloqueio registrado — baixa pendente"
    return "FORCE ativo" if card.card_type == CardType.FORCE.value else "Bloqueio ativo"


def _pendencias(card: Card, unlock_at: datetime | None, now: datetime, conflict: bool,
                final_ok: bool) -> list[str]:
    items = []
    if conflict:
        items.append("Conflito em revisão")
    if card.doc_state == DocState.DESBLOQUEIO_REGISTRADO.value and not final_ok:
        items.append("Evidência final pendente")
    if unlock_at is not None and unlock_at > now:
        items.append("Data de desbloqueio futura em revisão")
    if card.pending_fields:
        items.append("Registro incompleto: " + ", ".join(card.pending_fields))
    if card.prototype:
        items.append("Modelo de ficha protótipo (não homologado)")
    if card.clock_flag:
        items.append("Relógio do dispositivo divergente")
    return items


def _matches(card: Card, f: Filters) -> bool:
    if f.card_type and card.card_type != f.card_type:
        return False
    if f.serial and f.serial.strip().upper() not in card.serial.upper():
        return False
    if f.level and card.tag_level != f.level:
        return False
    if f.department and f.department.lower() not in (card.department_label or "").lower():
        return False
    if f.os_numero and f.os_numero not in str((card.snapshot.get("os") or {}).get("numero") or ""):
        return False
    if f.tag:
        key = tag_rules.search_key(f.tag)
        if f.tag_scope == "relacionados":
            return tag_rules.is_related(card.tag_code, key)
        return tag_rules.search_key(card.tag_code) == key
    return True


def build(session: Session, settings: Settings, actor: Actor, f: Filters, now: datetime | None = None
          ) -> dict[str, Any]:
    now = now or utcnow()
    tz = settings.timezone
    win = window.civil_window(now, tz)
    sites = [f.site_id] if f.site_id and f.site_id in actor.site_ids else sorted(actor.site_ids)
    conflict_cards = select(Conflict.card_id).where(Conflict.status == "ABERTO")
    rows = session.execute(
        select(Card, Unlock.occurred_at).outerjoin(Unlock, Unlock.card_id == Card.id)
        .where(Card.site_id.in_(sites))
        .where(or_(Card.baixa_confirmada_em.is_(None), Unlock.occurred_at >= win.start - timedelta(days=1),
                   Card.id.in_(conflict_cards)))).all()
    conflicts = open_conflict_card_ids(session, [c.id for c, _ in rows])
    finals = set(session.execute(select(Evidence.card_id).where(
        Evidence.phase == "FINAL", Evidence.state == "VALIDADA_SERVIDOR",
        Evidence.card_id.in_([c.id for c, _ in rows] or [""]))).scalars())
    creators = dict(session.execute(select(User.id, User.display_name)).all())
    ativos: list[dict[str, Any]] = []
    recentes: list[dict[str, Any]] = []
    for card, unlock_at in rows:
        confirmed = card.baixa_confirmada_em is not None and card.id not in conflicts
        presentation = window.classify(now, tz, unlock_at, confirmed)
        if presentation == Presentation.HISTORICO or not _matches(card, f):
            continue
        item = {"id": card.id, "serial": card.serial, "type": card.card_type, "tag": card.tag_code,
                "tagLevel": card.tag_level, "department": card.department_label, "openedAt": card.opened_at_raw,
                "unlockAt": unlock_at.astimezone(tz).isoformat() if unlock_at else None,
                "presentation": presentation.value, "status": _status(card, presentation),
                "pendencias": _pendencias(card, unlock_at, now, card.id in conflicts, card.id in finals),
                "os": _os_text(card.snapshot), "version": card.version, "channel": card.source_channel,
                "createdBy": creators.get(card.created_by, ""),
                "activeHours": int(((unlock_at or now) - card.opened_at).total_seconds() // 3600)}
        (recentes if presentation == Presentation.NEUTRO else ativos).append(item)
    ativos.sort(key=lambda i: i["openedAt"])
    recentes.sort(key=lambda i: i["unlockAt"] or "", reverse=True)
    return {"asOf": now.astimezone(tz).isoformat(), "timezone": settings.tz_name,
            "window": {"start": win.start.isoformat(), "end": win.end.isoformat()},
            "ativos": ativos, "desbloqueadosRecentes": recentes,
            "counts": _counts(ativos, recentes), "coverage": _coverage(session, settings, actor, now)}


def _counts(ativos: list[dict[str, Any]], recentes: list[dict[str, Any]]) -> dict[str, int]:
    return {"ativos": len(ativos), "forceAtivos": sum(1 for a in ativos if a["type"] == "FORCE"),
            "baixaPendente": sum(1 for a in ativos if "baixa pendente" in a["status"]),
            "desbloqueadosRecentes": len(recentes)}


def _coverage(session: Session, settings: Settings, actor: Actor, now: datetime) -> dict[str, Any]:
    stale_limit = now - timedelta(hours=settings.device_stale_hours)
    devices = session.execute(select(Device).where(Device.revoked == false())).scalars().all()
    stale = [d for d in devices if d.last_contact_at is None or d.last_contact_at < stale_limit]
    last_event = session.execute(select(func.max(CardEvent.received_at))).scalar()
    return {"devicesKnown": len(devices), "devicesWithoutRecentContact": len(stale),
            "lastEventReceivedAt": last_event.isoformat() if last_event else None,
            "notice": "O painel mostra apenas registros recebidos pelo servidor. Registros ainda não "
                      "sincronizados não aparecem. A ausência de cartão não indica condição segura."}
