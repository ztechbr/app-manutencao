"""Administração web: provisórios, conflitos, quarentena, cadastros, dispositivos e usuários (somente ADMIN)."""

from typing import Any

from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.datastructures import UploadFile

from maximolock.api.deps import AppContext, ctx, db_session
from maximolock.domain.enums import Role
from maximolock.domain.errors import DomainError
from maximolock.infra.models_catalog import Device, User
from maximolock.services import admin, auth, catalog, imports, users
from maximolock.services.common import Actor, audit, new_id
from maximolock.web.common import check_csrf, redirect, render, web_actor

router = APIRouter(prefix="/web/admin")
ADMIN = (Role.ADMIN,)
IMPORT_LIMIT = 5 * 1024 * 1024
XLSX_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def _page(request: Request, session: Session, actor: Actor, status_code: int = 200, **extra: Any) -> Response:
    users = [{"id": u.id, "login": u.login} for u in session.execute(select(User).order_by(User.login)).scalars()]
    return render(request, "admin.html", actor, status_code, proposals=admin.list_proposals(session, actor),
                  conflicts=admin.list_conflicts(session, actor), quarantine=admin.list_quarantine(session, actor),
                  devices=admin.list_devices(session, actor), users=users, **extra)


@router.get("")
def page(request: Request, session: Session = Depends(db_session)) -> Response:
    return _page(request, session, web_actor(request, session, ADMIN))


@router.post("/propostas")
async def decide_proposal(request: Request, session: Session = Depends(db_session)) -> Response:
    actor = web_actor(request, session, ADMIN)
    form = await request.form()
    check_csrf(actor, str(form.get("csrf")))
    try:
        catalog.decide_proposal(session, actor, str(form.get("id")), str(form.get("decision")),
                                str(form.get("officialId") or "") or None, str(form.get("reason") or ""))
    except DomainError as exc:
        session.rollback()
        return _page(request, session, actor, 422, error=exc.message)
    return redirect("/web/admin")


@router.post("/conflitos")
async def decide_conflict(request: Request, c: AppContext = Depends(ctx),
                          session: Session = Depends(db_session)) -> Response:
    actor = web_actor(request, session, ADMIN)
    form = await request.form()
    check_csrf(actor, str(form.get("csrf")))
    try:
        admin.decide_conflict(session, c.settings, actor, str(form.get("id")), str(form.get("decision")),
                              str(form.get("reason") or ""))
    except DomainError as exc:
        session.rollback()
        return _page(request, session, actor, 422, error=exc.message)
    return redirect("/web/admin")


@router.post("/importacao")
async def run_import(request: Request, session: Session = Depends(db_session)) -> Response:
    """Prévia por padrão; aplicar exige marcação explícita. Erros por linha, sem fórmulas."""
    actor = web_actor(request, session, ADMIN)
    form = await request.form()
    check_csrf(actor, str(form.get("csrf")))
    upload = form.get("arquivo")
    if not isinstance(upload, UploadFile) or not upload.filename:
        return _page(request, session, actor, 422, error="Selecione um arquivo CSV ou XLSX.")
    data = await upload.read(IMPORT_LIMIT + 1)
    if len(data) > IMPORT_LIMIT:
        return _page(request, session, actor, 413, error="Arquivo acima de 5 MB.")
    try:
        report = imports.import_file(session, actor, str(form.get("kind")), upload.filename, data,
                                     form.get("apply") == "on")
    except DomainError as exc:
        session.rollback()
        return _page(request, session, actor, 422, error=exc.message)
    return _page(request, session, actor, import_report=report)


@router.get("/exportacao")
def run_export(request: Request, kind: str = "", session: Session = Depends(db_session)) -> Response:
    """XLSX no mesmo layout da importação (com coluna id), para ajuste no Excel e reimportação."""
    actor = web_actor(request, session, ADMIN)
    try:
        data = imports.export_xlsx(session, actor, kind)
    except DomainError as exc:
        session.rollback()
        return _page(request, session, actor, 422, error=exc.message)
    return Response(data, media_type=XLSX_TYPE,
                    headers={"Content-Disposition": f'attachment; filename="{kind}.xlsx"',
                             "Cache-Control": "no-store"})


@router.post("/dispositivos")
async def provision(request: Request, session: Session = Depends(db_session)) -> Response:
    actor = web_actor(request, session, ADMIN)
    form = await request.form()
    check_csrf(actor, str(form.get("csrf")))
    user_id = str(form.get("userId") or "")
    if session.get(User, user_id) is None:
        return _page(request, session, actor, 422, error="Usuário inexistente.")
    device = Device(id=new_id(), user_id=user_id, platform="ANDROID")
    session.add(device)
    audit(session, device.id, "DISPOSITIVO_PROVISIONADO", actor, after={"userId": user_id})
    session.flush()
    return _page(request, session, actor, notice=f"Dispositivo provisionado: {device.id}")


@router.post("/dispositivos/revogar")
async def revoke(request: Request, session: Session = Depends(db_session)) -> Response:
    actor = web_actor(request, session, ADMIN)
    form = await request.form()
    check_csrf(actor, str(form.get("csrf")))
    try:
        auth.revoke_device(session, actor, str(form.get("id")), str(form.get("reason") or ""))
    except DomainError as exc:
        session.rollback()
        return _page(request, session, actor, 422, error=exc.message)
    return redirect("/web/admin")


def _users_page(request: Request, session: Session, actor: Actor, status_code: int = 200,
                **extra: Any) -> Response:
    return render(request, "usuarios.html", actor, status_code, users=users.list_users(session, actor),
                  sites=users.list_sites(session, actor), roles=[r.value for r in Role], **extra)


@router.get("/usuarios")
def users_page(request: Request, session: Session = Depends(db_session)) -> Response:
    return _users_page(request, session, web_actor(request, session, ADMIN))


@router.post("/usuarios")
async def create_user(request: Request, session: Session = Depends(db_session)) -> Response:
    actor = web_actor(request, session, ADMIN)
    form = await request.form()
    check_csrf(actor, str(form.get("csrf")))
    login = str(form.get("login") or "")
    if str(form.get("password") or "") != str(form.get("confirm") or ""):
        return _users_page(request, session, actor, 422, error="A confirmação não confere com a senha.",
                           draft={"login": login, "displayName": form.get("displayName") or ""})
    try:
        created = users.create_user(session, actor, login, str(form.get("displayName") or ""),
                                    str(form.get("role") or ""), [str(s) for s in form.getlist("sites")],
                                    str(form.get("password") or ""))
    except DomainError as exc:
        session.rollback()
        return _users_page(request, session, actor, 422, error=exc.message,
                           draft={"login": login, "displayName": form.get("displayName") or ""})
    return _users_page(request, session, actor, notice=f"Usuário {created['login']} criado.")


@router.post("/usuarios/editar")
async def update_user(request: Request, session: Session = Depends(db_session)) -> Response:
    actor = web_actor(request, session, ADMIN)
    form = await request.form()
    check_csrf(actor, str(form.get("csrf")))
    try:
        updated = users.update_user(session, actor, str(form.get("id") or ""), str(form.get("displayName") or ""),
                                    str(form.get("role") or ""), form.get("active") == "on",
                                    [str(s) for s in form.getlist("sites")])
    except DomainError as exc:
        session.rollback()
        return _users_page(request, session, actor, 422, error=exc.message)
    return _users_page(request, session, actor, notice=f"Usuário {updated['login']} atualizado.")


@router.post("/usuarios/senha")
async def reset_password(request: Request, session: Session = Depends(db_session)) -> Response:
    actor = web_actor(request, session, ADMIN)
    form = await request.form()
    check_csrf(actor, str(form.get("csrf")))
    if str(form.get("password") or "") != str(form.get("confirm") or ""):
        return _users_page(request, session, actor, 422, error="A confirmação não confere com a senha.")
    try:
        users.reset_password(session, actor, str(form.get("id") or ""), str(form.get("password") or ""))
    except DomainError as exc:
        session.rollback()
        return _users_page(request, session, actor, 422, error=exc.message)
    return _users_page(request, session, actor, notice="Senha redefinida; as sessões do usuário foram encerradas.")
