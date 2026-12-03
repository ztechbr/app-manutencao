"""Transições de cartão aplicadas pela API (autoridade central, ADR-004). Sem cascata por TAG (RN10)."""

from datetime import datetime
from typing import Any

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from maximolock.domain import cards as rules
from maximolock.domain.enums import DocState, EvidencePhase, EvidenceState, OsMode
from maximolock.domain.errors import ConflictDetected, ValidationFailed
from maximolock.infra.db import utcnow
from maximolock.infra.models_cards import Card, Conflict, Evidence, OsReference, Unlock
from maximolock.infra.models_catalog import Department, Person, Proposal, TagTarget
from maximolock.services.common import Actor, audit, next_seq

_REF_MODELS: dict[str, type[Any]] = {"tag": TagTarget, "departamento": Department, "solicitante": Person,
                                     "operador": Person, "executor": Person}


def _ref_dict(ref: rules.Ref | None) -> dict[str, Any] | None:
    if ref is None:
        return None
    return {"value": ref.value, "entityId": ref.entity_id, "proposalId": ref.proposal_id, "raw": ref.raw,
            "origin": ref.origin, "catalogVersion": ref.catalog_version, "level": ref.level,
            "provisional": ref.provisional}


def check_ref(session: Session, site_id: str, name: str, ref: rules.Ref | None) -> None:
    """Entidade oficial do mesmo site ou proposta existente; nunca cria vínculo automático."""
    if ref is None:
        return
    model = _REF_MODELS.get(name, Person)
    if ref.entity_id:
        row = session.get(model, ref.entity_id)
        if row is None or row.site_id != site_id:
            raise ValidationFailed("REFERENCIA_INVALIDA", f"cadastro inexistente: {name}", [name])
    elif ref.proposal_id:
        prop = session.get(Proposal, ref.proposal_id)
        if prop is None or prop.site_id != site_id:
            raise ValidationFailed("PROPOSTA_INEXISTENTE", f"proposta inexistente: {name}", [name])


def apply_opening(session: Session, actor: Actor, card_id: str, payload: dict[str, Any],
                  occurred: datetime, occurred_raw: str, clock_flag: bool) -> Card:
    opening = rules.parse_opening(payload, occurred)
    actor.require_site(opening.site_id)
    if session.get(Card, card_id) is not None:
        raise ConflictDetected("CARTAO_EXISTENTE", "cartão já registrado com outro evento")
    dup = session.execute(select(Card.id).where(
        Card.site_id == opening.site_id, Card.card_type == opening.card_type.value,
        Card.serie == opening.serie, Card.serial == opening.serial)).first()
    if dup is not None:
        raise ConflictDetected("SERIAL_DUPLICADO", "serial já registrado neste escopo")
    for name in ("tag", "departamento", "solicitante", "operador", "executor"):
        check_ref(session, opening.site_id, name, getattr(opening, name))
    if opening.os_mode == OsMode.REFERENCIA_NAO_VERIFICADA and opening.os_numero:
        taken = session.execute(select(OsReference.card_id).where(
            OsReference.site_id == opening.site_id, OsReference.numero == opening.os_numero)).first()
        if taken is not None:
            raise ConflictDetected("OS_JA_ASSOCIADA", "referência de OS já associada a outro cartão")
    snapshot: dict[str, Any] = {name: _ref_dict(getattr(opening, name))
                for name in ("tag", "departamento", "solicitante", "operador", "executor")}
    snapshot |= {"lacre": opening.lacre, "descricaoServico": opening.descricao_servico,
                 "localServico": opening.local_servico, "procedimentoRef": opening.procedimento_ref,
                 "os": {"mode": opening.os_mode.value, "numero": opening.os_numero},
                 "forceFields": opening.force_fields, "evidenceIds": list(opening.evidence_ids)}
    card = Card(id=card_id, site_id=opening.site_id, card_type=opening.card_type.value,
                serial=opening.serial, serie=opening.serie, model=opening.model, prototype=opening.prototype,
                doc_state=DocState.ABERTURA_REGISTRADA.value, version=1, opened_at=occurred,
                opened_at_raw=occurred_raw, tag_code=opening.tag.value, tag_level=opening.tag.level,
                tag_id=opening.tag.entity_id,
                department_label=opening.departamento.value if opening.departamento else None,
                snapshot=snapshot, pending_fields=opening.missing_fields(), created_by=actor.user_id,
                source_channel=actor.channel.value, clock_flag=clock_flag, seq=next_seq(session))
    session.add(card)
    if opening.os_mode == OsMode.REFERENCIA_NAO_VERIFICADA and opening.os_numero:
        session.add(OsReference(card_id=card_id, site_id=opening.site_id, numero=opening.os_numero,
                                mode=opening.os_mode.value))
    session.flush()
    audit(session, card_id, "ABERTURA_REGISTRADA", actor, after=snapshot, event_at=occurred_raw)
    return card


def _bump(session: Session, card: Card, base_version: int) -> None:
    """Confere a versão na própria escrita (sem último-escritor-vence)."""
    result = session.execute(update(Card).where(Card.id == card.id, Card.version == base_version)
                             .values(version=base_version + 1, seq=next_seq(session)))
    if result.rowcount != 1:  # type: ignore[attr-defined]
        raise ConflictDetected("VERSAO_DIVERGENTE", "versão do cartão mudou")
    session.refresh(card)


def apply_unlock(session: Session, actor: Actor, card: Card, base_version: int, payload: dict[str, Any],
                 occurred: datetime, occurred_raw: str) -> None:
    actor.require_site(card.site_id)
    if card.doc_state == DocState.DESBLOQUEIO_REGISTRADO.value:
        raise ConflictDetected("DESBLOQUEIO_JA_REGISTRADO", "desbloqueio já registrado para este cartão")
    if base_version != card.version:
        raise ConflictDetected("VERSAO_DIVERGENTE", "versão do cartão mudou")
    unlock = rules.parse_unlock(payload, occurred, card.opened_at)
    for name in ("solicitante", "executor"):
        check_ref(session, card.site_id, name, getattr(unlock, name))
    snapshot = {"solicitante": _ref_dict(unlock.solicitante), "executor": _ref_dict(unlock.executor),
                "observacao": unlock.observacao, "evidenceIds": list(unlock.evidence_ids)}
    _bump(session, card, base_version)
    card.doc_state = DocState.DESBLOQUEIO_REGISTRADO.value
    session.add(Unlock(card_id=card.id, occurred_at=occurred, occurred_at_raw=occurred_raw,
                       snapshot=snapshot, recorded_by=actor.user_id, received_at=utcnow()))
    session.flush()
    audit(session, card.id, "DESBLOQUEIO_REGISTRADO", actor, after=snapshot, event_at=occurred_raw)
    refresh_baixa(session, card, actor)


def apply_correction(session: Session, actor: Actor, card: Card, base_version: int,
                     payload: dict[str, Any]) -> None:
    actor.require_site(card.site_id)
    changes = rules.check_can_correct(actor.role, DocState(card.doc_state), payload)
    if base_version != card.version:
        raise ConflictDetected("VERSAO_DIVERGENTE", "versão do cartão mudou")
    before = dict(card.snapshot)
    snapshot = dict(card.snapshot)
    for key, value in changes.items():
        if key in ("tag", "departamento", "solicitante", "operador", "executor"):
            ref = rules.parse_ref({key: value}, key)
            check_ref(session, card.site_id, key, ref)
            snapshot[key] = _ref_dict(ref)
            if key == "tag" and ref is not None:
                card.tag_code, card.tag_level, card.tag_id = ref.value, ref.level, ref.entity_id
        elif key == "serial":
            card.serial = str(value).strip()
        else:
            snapshot[key] = value
    _bump(session, card, base_version)
    card.snapshot = snapshot
    audit(session, card.id, "CORRECAO", actor, before=before, after=snapshot, reason=payload["motivo"])


def refresh_baixa(session: Session, card: Card, actor: Actor | None) -> None:
    """Baixa documental confirmada = desbloqueio aceito + evidência final validada no servidor."""
    if card.doc_state != DocState.DESBLOQUEIO_REGISTRADO.value or card.baixa_confirmada_em is not None:
        return
    final_ok = session.execute(select(Evidence.id).where(
        Evidence.card_id == card.id, Evidence.phase == EvidencePhase.FINAL.value,
        Evidence.state == EvidenceState.VALIDADA_SERVIDOR.value)).first()
    if final_ok is None:
        return
    card.baixa_confirmada_em = utcnow()
    card.seq = next_seq(session)
    audit(session, card.id, "BAIXA_CONFIRMADA", actor)


def open_conflict_card_ids(session: Session, card_ids: list[str]) -> set[str]:
    if not card_ids:
        return set()
    rows = session.execute(select(Conflict.card_id).where(
        Conflict.status == "ABERTO", Conflict.card_id.in_(card_ids))).scalars()
    return set(rows)
