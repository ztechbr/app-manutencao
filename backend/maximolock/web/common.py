"""Base do web operacional Jinja2: sessão por cookie HttpOnly, CSRF em formulário e sugestões top-3.

O ranking roda no servidor com o mesmo contrato (contracts/ranking.md) para não persistir catálogo de
pessoas no navegador (docs/security.md). Divergência registrada em docs/implementacao/decisoes.md.
"""

from pathlib import Path
from typing import Any

from fastapi import Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session

from maximolock.domain import ranking
from maximolock.domain.enums import Channel, Role
from maximolock.domain.errors import Forbidden
from maximolock.domain.tags import classify
from maximolock.infra.models_catalog import Department, Person, Proposal, TagTarget
from maximolock.infra.security import same
from maximolock.services import auth
from maximolock.services.common import Actor

COOKIE = "ml_session"
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))  # autoescape em .html

TYPE_LABEL = {"ELETRICO": "Bloqueio elétrico", "MECANICO": "Bloqueio mecânico", "FORCE": "Cartão FORCE"}
LEVEL_LABEL = {"AREA": "Área", "EQUIPAMENTO": "Equipamento", "DISPOSITIVO": "Dispositivo", None: "Fora do padrão"}
FIELD_LABEL = {"tag": "TAG", "departamento": "Departamento", "solicitante": "Solicitante",
               "operador": "Operador", "executor": "Executor"}
templates.env.globals.update(TYPE_LABEL=TYPE_LABEL, LEVEL_LABEL=LEVEL_LABEL, FIELD_LABEL=FIELD_LABEL)


class LoginRequired(Exception):
    """Sem sessão web válida: redireciona para W01 sem expor detalhes."""


def web_actor(request: Request, session: Session, roles: tuple[Role, ...] = ()) -> Actor:
    try:
        actor = auth.resolve(session, request.cookies.get(COOKIE), (Channel.WEB,))
    except auth.AuthFailed as exc:
        raise LoginRequired from exc
    if roles:
        actor.require_role(*roles)
    return actor


def check_csrf(actor: Actor, sent: str | None) -> None:
    if not sent or not same(sent, actor.csrf_token):
        raise Forbidden("CSRF", "token CSRF inválido; recarregue a página")


def render(request: Request, name: str, actor: Actor | None, status_code: int = 200, **ctx: Any) -> Any:
    return templates.TemplateResponse(request, name, {"actor": actor, **ctx}, status_code=status_code)


def redirect(url: str) -> RedirectResponse:
    return RedirectResponse(url, status_code=303)


def status_text(doc_state: str, card_type: str, baixa: bool) -> tuple[str, str]:
    """Texto + tom visual; nunca "liberado"/"sem risco"."""
    if doc_state == "DESBLOQUEIO_REGISTRADO":
        if baixa:
            return "Desbloqueio confirmado", "confirmed"
        return "Desbloqueio registrado — baixa pendente", "force"
    return ("FORCE ativo", "force") if card_type == "FORCE" else ("Bloqueio ativo", "lock")


templates.env.globals.update(status_text=status_text)


def suggestions(session: Session, actor: Actor, site_id: str, field: str, query: str) -> list[dict[str, Any]]:
    """Top-3 do catálogo autorizado + propostas pendentes da unidade; nunca autoconfirma."""
    actor.require_site(site_id)
    query = (query or "").strip()
    if not query:
        return []
    out: list[dict[str, Any]] = []
    if field == "tag":
        tags = {t.id: t for t in session.execute(select(TagTarget).where(
            TagTarget.site_id == site_id, TagTarget.status != "INATIVO")).scalars()}
        for s in ranking.rank_tags(query, [ranking.Candidate(t.id, t.tag) for t in tags.values()]):
            t = tags[s.id]
            out.append({"kind": "entity", "id": t.id, "value": t.tag, "level": t.level, "version": t.version,
                        "detail": f"{t.description} · {LEVEL_LABEL.get(t.level, 'Fora do padrão')}"})
    elif field == "departamento":
        q = ranking.norm_text(query)
        for d in session.execute(select(Department).where(Department.site_id == site_id,
                                                          Department.status != "INATIVO")).scalars():
            if q in ranking.norm_text(d.name) or d.code.upper().startswith(q):
                out.append({"kind": "entity", "id": d.id, "value": d.name, "level": None, "version": d.version,
                            "detail": d.code})
        out = out[:ranking.LIMIT]
    else:
        people = {p.id: p for p in session.execute(select(Person).where(
            Person.site_id == site_id, Person.status != "INATIVO")).scalars()}
        depts = {d.id: d.name for d in session.execute(
            select(Department).where(Department.site_id == site_id)).scalars()}
        for s in ranking.rank_people(query, [ranking.Candidate(p.id, p.name, p.matricula) for p in people.values()]):
            p = people[s.id]
            mat = f"Matrícula {p.matricula}" if p.matricula else "Sem matrícula"
            out.append({"kind": "entity", "id": p.id, "value": p.name, "level": None, "version": None,
                        "detail": f"{mat} · {depts.get(p.department_id or '', '—')}"})
    kind = {"tag": "TAG", "departamento": "DEPARTAMENTO"}.get(field, "PESSOA")
    norm = ranking.norm_text(query)
    for prop in session.execute(select(Proposal).where(Proposal.site_id == site_id, Proposal.kind == kind,
                                                    Proposal.status == "PENDENTE")).scalars():
        if ranking.norm_text(prop.value) == norm:
            out.append({"kind": "proposal", "id": prop.id, "value": prop.value, "level": None, "version": None,
                        "detail": "Proposta provisória — pendente de validação"})
    return out


def ref_from_choice(choice: str, raw: str | None, options: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Converte a escolha explícita do formulário ("entity:<id>" / "proposal:<id>") em referência do contrato."""
    for opt in options:
        if choice == f"{opt['kind']}:{opt['id']}":
            is_entity = opt["kind"] == "entity"
            level = opt["level"] if is_entity else None
            return {"value": opt["value"], "entityId": opt["id"] if is_entity else None,
                    "proposalId": None if is_entity else opt["id"], "raw": raw or None,
                    "origin": "SUGESTAO", "catalogVersion": opt["version"], "level": level}
    return None


def tag_level(value: str) -> str | None:
    level = classify(value).level
    return level.value if level else None
