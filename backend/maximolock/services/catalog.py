"""Delta de cadastros, propostas provisórias e decisões administrativas (RF02, RF03, RF16, RF20, RF21)."""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from maximolock.domain import ranking
from maximolock.domain import tags as tag_rules
from maximolock.domain.enums import CatalogStatus, ProposalStatus, Role
from maximolock.domain.errors import NotFound, ValidationFailed
from maximolock.domain.people import normalize_matricula
from maximolock.infra.db import utcnow
from maximolock.infra.models_cards import Card
from maximolock.infra.models_catalog import CostCenter, Department, Person, Proposal, Site, TagTarget
from maximolock.services.common import Actor, audit, new_id, next_seq

KINDS = {"PESSOA", "TAG", "DEPARTAMENTO"}


def _person(p: Person) -> dict[str, Any]:
    return {"id": p.id, "siteId": p.site_id, "name": p.name, "matricula": p.matricula,
            "externalCode": p.external_code, "departmentId": p.department_id, "roles": p.roles,
            "status": p.status, "version": p.version}


def _tag(t: TagTarget) -> dict[str, Any]:
    return {"id": t.id, "siteId": t.site_id, "tag": t.tag, "level": t.level, "parentId": t.parent_id,
            "description": t.description, "status": t.status, "version": t.version}


def _dept(d: Department) -> dict[str, Any]:
    return {"id": d.id, "siteId": d.site_id, "code": d.code, "name": d.name, "costCenterId": d.cost_center_id,
            "status": d.status, "version": d.version}


def _cc(c: CostCenter) -> dict[str, Any]:
    return {"id": c.id, "siteId": c.site_id, "code": c.code, "description": c.description,
            "status": c.status, "version": c.version}


def _prop(p: Proposal) -> dict[str, Any]:
    return {"id": p.id, "siteId": p.site_id, "kind": p.kind, "value": p.value, "status": p.status,
            "officialId": p.official_id, "details": p.details}


_SOURCES: list[tuple[str, Any, Any]] = [("people", Person, _person), ("tags", TagTarget, _tag),
                                        ("departments", Department, _dept), ("costCenters", CostCenter, _cc),
                                        ("proposals", Proposal, _prop)]


def delta(session: Session, actor: Actor, cursor: int, limit: int = 500) -> dict[str, Any]:
    """Página de alterações após o cursor; o cliente aplica atomicamente e avança o cursor."""
    sites = sorted(actor.site_ids)
    merged: list[tuple[int, str, dict[str, Any]]] = []
    for name, model, fn in _SOURCES:
        rows = session.execute(select(model).where(model.seq > cursor, model.site_id.in_(sites))
                               .order_by(model.seq).limit(limit)).scalars()
        merged.extend((row.seq, name, fn(row)) for row in rows)
    merged.sort(key=lambda r: r[0])
    page = merged[:limit]
    out: dict[str, list[dict[str, Any]]] = {name: [] for name, _, _ in _SOURCES}
    for _, name, item in page:
        out[name].append(item)
    site_rows = session.execute(select(Site).where(Site.id.in_(sites))).scalars()
    return {"items": out, "sites": [{"id": s.id, "code": s.code, "name": s.name} for s in site_rows],
            "nextCursor": page[-1][0] if page else cursor, "hasMore": len(merged) > limit}


def card_changes(session: Session, actor: Actor, cursor: int, limit: int = 200) -> dict[str, Any]:
    """Estado central aceito para os aparelhos (inclui registros feitos pelo web)."""
    rows = session.execute(select(Card).where(Card.seq > cursor, Card.site_id.in_(sorted(actor.site_ids)))
                           .order_by(Card.seq).limit(limit)).scalars().all()
    items = [{"id": c.id, "serial": c.serial, "type": c.card_type, "siteId": c.site_id, "tag": c.tag_code,
              "tagLevel": c.tag_level, "docState": c.doc_state, "version": c.version,
              "openedAt": c.opened_at_raw, "baixaConfirmada": c.baixa_confirmada_em is not None}
             for c in rows]
    return {"items": items, "nextCursor": rows[-1].seq if rows else cursor, "hasMore": len(rows) == limit}


def create_proposal(session: Session, actor: Actor, proposal_id: str, site_id: str, kind: str, value: str,
                    details: dict[str, Any] | None) -> dict[str, Any]:
    actor.require_write_channel()
    actor.require_role(Role.OPERADOR, Role.ADMIN)
    actor.require_site(site_id)
    existing = session.get(Proposal, proposal_id)
    if existing is not None:
        if existing.created_by != actor.user_id:
            raise ValidationFailed("ID_EM_USO", "identificador de proposta já utilizado")
        return _prop(existing)
    if kind not in KINDS or not value.strip():
        raise ValidationFailed("PROPOSTA_INVALIDA", "tipo ou valor inválido", ["kind", "value"])
    details = dict(details or {})
    if kind == "PESSOA" and details.get("matricula"):
        mat = normalize_matricula(str(details["matricula"]))
        if mat is None:
            raise ValidationFailed("MATRICULA_INVALIDA", "matrícula deve ter 4 dígitos", ["matricula"])
        details["matricula"] = mat
    if kind == "TAG":
        details["levelSintatico"] = (tag_rules.classify(value).level or "FORA_DO_PADRAO")
    row = Proposal(id=proposal_id, site_id=site_id, kind=kind, value=value.strip(), details=details,
                   created_by=actor.user_id, created_at=utcnow(), status=ProposalStatus.PENDENTE.value,
                   seq=next_seq(session))
    session.add(row)
    audit(session, proposal_id, "PROPOSTA_CRIADA", actor, after=_prop(row))
    return _prop(row)


def decide_proposal(session: Session, admin: Actor, proposal_id: str, decision: str,
                    official_id: str | None, reason: str) -> dict[str, Any]:
    admin.require_role(Role.ADMIN)
    admin.require_write_channel()
    prop = session.get(Proposal, proposal_id)
    if prop is None or prop.site_id not in admin.site_ids:
        raise NotFound("NAO_ENCONTRADO", "proposta não encontrada")
    if prop.status != ProposalStatus.PENDENTE.value:
        raise ValidationFailed("JA_DECIDIDA", "proposta já decidida")
    if len(reason.strip()) < 3:
        raise ValidationFailed("MOTIVO_OBRIGATORIO", "informe o motivo", ["reason"])
    if decision == "REJEITAR":
        prop.status = ProposalStatus.REJEITADA.value
    elif decision == "MAPEAR":
        target: Person | TagTarget | Department | None = None
        if official_id and prop.kind == "PESSOA":
            target = session.get(Person, official_id)
        elif official_id and prop.kind == "TAG":
            target = session.get(TagTarget, official_id)
        elif official_id:
            target = session.get(Department, official_id)
        if target is None or target.site_id != prop.site_id:
            raise ValidationFailed("OFICIAL_INEXISTENTE", "cadastro oficial inexistente", ["officialId"])
        prop.status, prop.official_id = ProposalStatus.APROVADA.value, target.id
    elif decision == "CRIAR_OFICIAL":
        prop.status, prop.official_id = ProposalStatus.APROVADA.value, _create_official(session, prop)
    else:
        raise ValidationFailed("DECISAO_INVALIDA", "decisão inválida", ["decision"])
    prop.decision_reason, prop.decided_by, prop.decided_at = reason.strip(), admin.user_id, utcnow()
    prop.seq = next_seq(session)
    audit(session, proposal_id, f"PROPOSTA_{decision}", admin, after=_prop(prop), reason=reason)
    return _prop(prop)


def _create_official(session: Session, prop: Proposal) -> str:
    oid, seq, details = new_id(), next_seq(session), prop.details or {}
    if prop.kind == "PESSOA":
        session.add(Person(id=oid, site_id=prop.site_id, name=prop.value, name_search=ranking.norm_text(prop.value),
                           matricula=details.get("matricula"), status=CatalogStatus.OFICIAL.value, seq=seq))
    elif prop.kind == "TAG":
        shape = tag_rules.classify(prop.value)
        session.add(TagTarget(id=oid, site_id=prop.site_id, tag=prop.value, tag_search=shape.key,
                              level=shape.level.value if shape.level else None,
                              description=str(details.get("description", "")),
                              status=CatalogStatus.OFICIAL.value, seq=seq))
    else:
        session.add(Department(id=oid, site_id=prop.site_id, code=str(details.get("code") or prop.value)[:40],
                               name=prop.value, status=CatalogStatus.OFICIAL.value, seq=seq))
    session.flush()
    return oid
