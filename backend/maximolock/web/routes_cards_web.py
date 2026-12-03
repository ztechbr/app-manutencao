"""W05/W06/W07 — busca, detalhe com histórico e início do DESBLOQUEIO pelo PC."""

from datetime import datetime

from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response
from sqlalchemy.orm import Session

from maximolock.api.deps import AppContext, ctx, db_session
from maximolock.domain.enums import Role
from maximolock.services import cards_query, evidence
from maximolock.web.common import render, web_actor

router = APIRouter(prefix="/web")


@router.get("/cartoes")
def search(request: Request, q: str = "", estado: str = "", session: Session = Depends(db_session)) -> Response:
    actor = web_actor(request, session)
    data = cards_query.search(session, actor, q.strip()[:60] or None, estado or None)
    return render(request, "cartoes.html", actor, items=data["items"], q=q, estado=estado)


@router.get("/cartoes/{card_id}")
def detail(request: Request, card_id: str, c: AppContext = Depends(ctx),
           session: Session = Depends(db_session)) -> Response:
    actor = web_actor(request, session)
    data = cards_query.detail(session, c.settings, actor, card_id)
    return render(request, "detalhe.html", actor, card=data, can_write=actor.role in (Role.OPERADOR, Role.ADMIN),
                  can_photos=evidence.can_view_photos(actor))


@router.get("/cartoes/{card_id}/desbloqueio")
def unlock_form(request: Request, card_id: str, c: AppContext = Depends(ctx),
                session: Session = Depends(db_session)) -> Response:
    actor = web_actor(request, session, (Role.OPERADOR, Role.ADMIN))
    data = cards_query.detail(session, c.settings, actor, card_id)
    values = {"modo": "desbloqueio", "card": card_id, "site": data["siteId"], "tipo": data["type"],
              "serial": data["serial"], "quando": datetime.now(c.settings.timezone).strftime("%Y-%m-%dT%H:%M")}
    return render(request, "desbloqueio.html", actor, card=data, values=values)


@router.get("/evidencias/{evidence_id}")
def photo(request: Request, evidence_id: str, c: AppContext = Depends(ctx),
          session: Session = Depends(db_session)) -> Response:
    """Foto servida sob autorização e auditoria; nunca por URL pública estática."""
    actor = web_actor(request, session)
    data, mime = evidence.read(session, c.evidence, actor, evidence_id)
    return Response(data, media_type=mime, headers={"Cache-Control": "no-store"})
