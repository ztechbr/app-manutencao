"""Gestão de usuários e senhas pela administração web (ADR-028, RF27, AT113-AT115)."""

from fastapi.testclient import TestClient

from maximolock.seed import SITE_A, SITE_B, demo_id
from tests.conftest import PASSWORD
from tests.test_web import csrf, web_login

NEW_PASSWORD = "Nova-Senha-2026"


def _token(client: TestClient) -> str:
    page = client.get("/web/admin/usuarios")
    assert page.status_code == 200
    return csrf(page.text)


def _create(client: TestClient, **extra: object) -> object:
    data: dict[str, object] = {"csrf": _token(client), "login": "tecnico.novo", "displayName": "Técnico Novo",
                               "role": "OPERADOR", "sites": [SITE_A], "password": NEW_PASSWORD,
                               "confirm": NEW_PASSWORD}
    data.update(extra)
    return client.post("/web/admin/usuarios", data=data)


def _api_login(client: TestClient, user: str, password: str) -> int:
    return client.post("/api/v1/auth/login", json={"login": user, "password": password,
                                                    "channel": "WEB"}).status_code


def _user_id(client: TestClient, login: str) -> str:
    page = client.get("/web/admin/usuarios").text
    block = page.split(f">{login}", 1)[1]
    return block.split('name="id" value="', 1)[1].split('"', 1)[0]


def test_admin_creates_user_and_new_user_logs_in_at113(app_client: TestClient) -> None:
    web_login(app_client, "admin.demo")
    assert "/web/admin/usuarios" in app_client.get("/web/admin").text
    resp = _create(app_client)
    assert resp.status_code == 200 and "Usuário tecnico.novo criado" in resp.text
    assert NEW_PASSWORD not in resp.text
    assert _create(app_client).status_code == 422  # login repetido
    assert _create(app_client, login="com espaco").status_code == 422
    weak = _create(app_client, login="fraca", password="curta1", confirm="curta1")
    assert weak.status_code == 422 and "10 a 128" in weak.text
    mismatch = _create(app_client, login="difere", confirm="Outra-Senha-2026")
    assert mismatch.status_code == 422 and "confirmação" in mismatch.text
    assert _create(app_client, login="sem.unidade", sites=[]).status_code == 422
    app_client.cookies.clear()
    assert _api_login(app_client, "tecnico.novo", NEW_PASSWORD) == 200


def test_edit_deactivate_and_reset_password_at114(app_client: TestClient) -> None:
    web_login(app_client, "admin.demo")
    _create(app_client)
    uid = _user_id(app_client, "tecnico.novo")
    other = TestClient(app_client.app)
    assert _api_login(other, "tecnico.novo", NEW_PASSWORD) == 200
    edit = app_client.post("/web/admin/usuarios/editar", data={
        "csrf": _token(app_client), "id": uid, "displayName": "Técnico Renomeado", "role": "CONSULTA",
        "sites": [SITE_A, SITE_B]})  # sem "active": desativa
    assert edit.status_code == 200 and "Técnico Renomeado" in edit.text and "INATIVO" in edit.text
    assert _api_login(other, "tecnico.novo", NEW_PASSWORD) == 401
    app_client.post("/web/admin/usuarios/editar", data={
        "csrf": _token(app_client), "id": uid, "displayName": "Técnico Renomeado", "role": "CONSULTA",
        "sites": [SITE_A], "active": "on"})
    reset = app_client.post("/web/admin/usuarios/senha", data={
        "csrf": _token(app_client), "id": uid, "password": "Trocada-Senha-77", "confirm": "Trocada-Senha-77"})
    assert reset.status_code == 200 and "Senha redefinida" in reset.text
    assert _api_login(other, "tecnico.novo", NEW_PASSWORD) == 401
    assert _api_login(other, "tecnico.novo", "Trocada-Senha-77") == 200
    contains_login = app_client.post("/web/admin/usuarios/senha", data={
        "csrf": _token(app_client), "id": uid, "password": "tecnico.novo123", "confirm": "tecnico.novo123"})
    assert contains_login.status_code == 422


def test_guards_self_lockout_csrf_and_profiles_at115(app_client: TestClient) -> None:
    web_login(app_client, "admin.demo")
    me = demo_id("u-admin", "user")
    demote = app_client.post("/web/admin/usuarios/editar", data={
        "csrf": _token(app_client), "id": me, "displayName": "Admin", "role": "OPERADOR",
        "sites": [SITE_A, SITE_B], "active": "on"})
    assert demote.status_code == 422 and "próprio usuário" in demote.text
    no_csrf = app_client.post("/web/admin/usuarios/senha", data={"csrf": "x", "id": me,
                                                                 "password": NEW_PASSWORD, "confirm": NEW_PASSWORD})
    assert no_csrf.status_code == 403
    # a própria senha pode ser trocada sem perder a sessão atual
    own = app_client.post("/web/admin/usuarios/senha", data={"csrf": _token(app_client), "id": me,
                                                             "password": NEW_PASSWORD, "confirm": NEW_PASSWORD})
    assert own.status_code == 200 and app_client.get("/web/admin/usuarios").status_code == 200
    assert _api_login(TestClient(app_client.app), "admin.demo", PASSWORD) == 401
    web_login(app_client, "op.demo")
    assert app_client.get("/web/admin/usuarios").status_code == 403
