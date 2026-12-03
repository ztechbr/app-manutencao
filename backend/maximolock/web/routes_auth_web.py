"""W01/W02 — login web com cookie HttpOnly/SameSite e início operacional."""

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from maximolock.api.deps import AppContext, ctx, db_session
from maximolock.domain.enums import Channel, Role
from maximolock.domain.errors import Forbidden
from maximolock.infra.models_cards import Card, Conflict
from maximolock.services import auth
from maximolock.web.common import COOKIE, check_csrf, redirect, render, web_actor

router = APIRouter(prefix="/web")


@router.get("/login")
def login_page(request: Request) -> Response:
    return render(request, "login.html", None)


@router.post("/login")
def login_submit(request: Request, login: str = Form(..., max_length=80), password: str = Form(..., max_length=200),
                 c: AppContext = Depends(ctx), session: Session = Depends(db_session)) -> Response:
    try:
        result = auth.login(session, c.settings, c.signer, login.strip(), password, Channel.WEB)
    except (auth.AuthFailed, Forbidden):
        return render(request, "login.html", None, 401, error="Usuário ou senha inválidos, ou conta bloqueada.")
    if result.actor.role not in (Role.OPERADOR, Role.ADMIN, Role.CONSULTA):
        return render(request, "login.html", None, 403, error="Perfil sem acesso ao web operacional.")
    response = redirect("/web")
    response.set_cookie(COOKIE, result.token, httponly=True, secure=c.settings.cookie_secure, samesite="strict",
                        max_age=c.settings.web_session_hours * 3600, path="/")
    return response


@router.post("/logout")
def logout(request: Request, csrf: str = Form(""), session: Session = Depends(db_session)) -> Response:
    actor = web_actor(request, session)
    check_csrf(actor, csrf)
    auth.logout(session, actor)
    response = redirect("/web/login")
    response.delete_cookie(COOKIE, path="/")
    return response


@router.get("")
def home(request: Request, session: Session = Depends(db_session)) -> Response:
    actor = web_actor(request, session)
    sites = sorted(actor.site_ids)
    ativos = session.execute(select(func.count()).select_from(Card).where(
        Card.site_id.in_(sites), Card.baixa_confirmada_em.is_(None))).scalar_one()
    conflitos = session.execute(select(func.count()).select_from(Conflict).join(Card, Card.id == Conflict.card_id)
                                .where(Card.site_id.in_(sites), Conflict.status == "ABERTO")).scalar_one()
    return render(request, "inicio.html", actor, ativos=ativos, conflitos=conflitos,
                  can_write=actor.role in (Role.OPERADOR, Role.ADMIN), is_admin=actor.role == Role.ADMIN)
