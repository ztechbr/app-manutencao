"""Web operacional Jinja2: login por cookie, CSRF, abertura/DESBLOQUEIO com conferência, OCR e perfis.

Casos: AT57-AT62 (web), AT42/AT44 (sugestões e provisório), AT78 (CSRF/XSS), AT13 (OS não verificada).
"""

import re
from typing import Any

from fastapi.testclient import TestClient

from maximolock.seed import SITE_A, demo_id
from tests.conftest import PASSWORD, png

FORBIDDEN = ("Equipamento liberado", "Sem risco", "OS aprovada")


def web_login(client: TestClient, user: str = "op.demo") -> None:
    client.cookies.clear()
    resp = client.post("/web/login", data={"login": user, "password": PASSWORD}, follow_redirects=False)
    assert resp.status_code == 303 and "ml_session" in resp.cookies
    assert "httponly" in resp.headers["set-cookie"].lower() and "samesite=strict" in resp.headers["set-cookie"].lower()


def csrf(html: str) -> str:
    match = re.search(r'name="csrf" value="([^"]+)"', html)
    assert match
    return match.group(1)


def hidden(html: str, name: str) -> str:
    match = re.search(rf'name="{name}" value="([^"]*)"', html)
    assert match, name
    return match.group(1)


def open_card(client: TestClient, serial: str = "92001", tag: str = "N3MO3", job: str = "") -> tuple[str, str]:
    page = client.get("/web/registro").text
    token = csrf(page)
    review = client.post("/web/registro/conferir", data={
        "csrf": token, "site": SITE_A, "modo": "abertura", "tipo": "ELETRICO", "serial": serial, "tag": tag,
        "solicitante": "0047", "departamento": "", "operador": "", "quando": "2026-12-01T08:30", "job": job})
    assert review.status_code == 200
    assert f"entity:{demo_id('t-n3m03')}" in review.text  # sugestão top-3 corrige N3MO3
    form: dict[str, Any] = {"csrf": token, "event_id": hidden(review.text, "event_id"),
                            "card": hidden(review.text, "card"), "base": "0", "site": SITE_A, "modo": "abertura",
                            "tipo": "ELETRICO", "serial": serial, "tag": tag, "solicitante": "0047", "job": job,
                            "escolha_tag": f"entity:{demo_id('t-n3m03')}",
                            "escolha_solicitante": f"entity:{demo_id('p-1')}",
                            "quando": "2026-12-01T08:30", "data_confirmada": "on"}
    saved = client.post("/web/registro/salvar", data=form, files={"arquivo": ("f.png", png(), "image/png")}
                        if not job else None)
    assert saved.status_code == 200, saved.text
    assert "Registro confirmado pelo servidor" in saved.text
    return form["card"], token


def test_login_required_and_wrong_password(app_client: TestClient) -> None:
    assert app_client.get("/web", follow_redirects=False).headers["location"] == "/web/login"
    bad = app_client.post("/web/login", data={"login": "op.demo", "password": "errada-123"})
    assert bad.status_code == 401 and "inválidos" in bad.text


def test_security_headers_and_static_only(app_client: TestClient) -> None:
    page = app_client.get("/web/login")
    csp = page.headers["content-security-policy"]
    assert "default-src 'self'" in csp and "http" not in csp
    assert "cdn" not in page.text.lower() and "googleapis" not in page.text
    assert page.headers["cache-control"] == "no-store"


def test_web_opening_and_unlock_flow(app_client: TestClient) -> None:
    web_login(app_client)
    card_id, token = open_card(app_client)
    detail = app_client.get(f"/web/cartoes/{card_id}").text
    assert "Bloqueio ativo" in detail and "INICIAL" in detail and "Integração futura" in detail
    form = app_client.get(f"/web/cartoes/{card_id}/desbloqueio").text
    review = app_client.post("/web/registro/conferir", data={
        "csrf": token, "modo": "desbloqueio", "card": card_id, "site": SITE_A, "tipo": "ELETRICO",
        "serial": "92001", "solicitante": "J. Silva", "executor": "", "quando": hidden(form, "quando")})
    assert review.status_code == 200 and "Conferir DESBLOQUEIO" in review.text
    saved = app_client.post("/web/registro/salvar", data={
        "csrf": token, "event_id": hidden(review.text, "event_id"), "card": card_id, "base": "1", "site": SITE_A,
        "modo": "desbloqueio", "tipo": "ELETRICO", "serial": "92001", "solicitante": "J. Silva",
        "escolha_solicitante": f"entity:{demo_id('p-1')}", "quando": "2026-12-01T17:00", "data_confirmada": "on"},
        files={"arquivo": ("f.png", png((10, 10, 10)), "image/png")})
    assert saved.status_code == 200 and "baixa confirmada" in saved.text
    detail = app_client.get(f"/web/cartoes/{card_id}").text
    assert "Desbloqueio confirmado" in detail
    for term in FORBIDDEN:
        assert term not in detail


def test_resubmit_is_idempotent_and_requires_choice(app_client: TestClient) -> None:
    web_login(app_client)
    token = csrf(app_client.get("/web/registro").text)
    base = {"csrf": token, "event_id": "8f0b8c1e-1111-4a3a-9a52-000000000001",
            "card": "8f0b8c1e-2222-4a3a-9a52-000000000002", "base": "0", "site": SITE_A, "modo": "abertura",
            "tipo": "ELETRICO", "serial": "92002", "tag": "N3M03", "solicitante": "0047",
            "quando": "2026-12-01T08:30"}
    missing = app_client.post("/web/registro/salvar", data=base)
    assert missing.status_code == 422 and "Escolha ou proponha TAG" in missing.text and "Confirme data" in missing.text
    full = {**base, "escolha_tag": f"entity:{demo_id('t-n3m03')}", "escolha_solicitante": f"entity:{demo_id('p-1')}",
            "data_confirmada": "on"}
    first = app_client.post("/web/registro/salvar", data=full)
    again = app_client.post("/web/registro/salvar", data=full)
    assert first.status_code == again.status_code == 200 and "envio repetido reconhecido" in again.text


def test_provisional_person_from_web(app_client: TestClient) -> None:
    web_login(app_client)
    token = csrf(app_client.get("/web/registro").text)
    form = {"csrf": token, "event_id": "8f0b8c1e-1111-4a3a-9a52-000000000003",
            "card": "8f0b8c1e-2222-4a3a-9a52-000000000004", "base": "0", "site": SITE_A, "modo": "abertura",
            "tipo": "ELETRICO", "serial": "92003", "tag": "N3M03", "solicitante": "Pedro Exemplo",
            "escolha_tag": f"entity:{demo_id('t-n3m03')}", "escolha_solicitante": "novo",
            "matricula_solicitante": "0099", "quando": "2026-12-01T08:30", "data_confirmada": "on"}
    assert app_client.post("/web/registro/salvar", data=form).status_code == 200
    web_login(app_client, "admin.demo")
    admin = app_client.get("/web/admin").text
    assert "Pedro Exemplo" in admin and "matrícula 0099" in admin


def test_csrf_and_profiles(app_client: TestClient) -> None:
    web_login(app_client)
    no_csrf = app_client.post("/web/registro/conferir", data={"site": SITE_A, "modo": "abertura"})
    assert no_csrf.status_code == 403 and "CSRF" in no_csrf.text
    web_login(app_client, "consulta.demo")
    assert app_client.get("/web/registro").status_code == 403
    assert app_client.get("/web/admin").status_code == 403
    assert "Registrar abertura" not in app_client.get("/web").text
    assert app_client.post("/web/login", data={"login": "op.b", "password": PASSWORD}).status_code == 200


def test_ocr_job_cancel_and_promotion(app_client: TestClient) -> None:
    web_login(app_client)
    page = app_client.get("/web/registro").text
    token = csrf(page)
    fake = app_client.post("/web/registro/ocr", data={"csrf": token, "key": "k-fake", "site": SITE_A},
                           files={"arquivo": ("x.png", b"not-an-image", "image/png")})
    assert fake.status_code == 422
    started = app_client.post("/web/registro/ocr", data={"csrf": token, "key": hidden(page, "key"), "site": SITE_A,
                                                         "modo": "abertura", "tipo": "ELETRICO"},
                              files={"arquivo": ("f.png", png(), "image/png")})
    assert started.status_code == 200 and "Lendo ficha" in started.text
    job = hidden(started.text, "job")
    polled = app_client.post("/web/registro/ocr/status", data={"csrf": token, "job": job, "site": SITE_A,
                                                              "modo": "abertura"})
    assert "na fila" in polled.text
    cancelled = app_client.post("/web/registro/ocr/status", data={"csrf": token, "job": job, "site": SITE_A,
                                                                 "modo": "abertura", "cancelar": "1"})
    assert "Leitura cancelada" in cancelled.text
    card_id, _ = open_card(app_client, "92004", "N3M03", job=job)  # imagem do job promovida a evidência
    assert "INICIAL" in app_client.get(f"/web/cartoes/{card_id}").text


def test_escapes_user_content(app_client: TestClient) -> None:
    web_login(app_client)
    token = csrf(app_client.get("/web/registro").text)
    review = app_client.post("/web/registro/conferir", data={
        "csrf": token, "site": SITE_A, "modo": "abertura", "tipo": "ELETRICO", "serial": "<script>x</script>",
        "tag": "<img src=x onerror=1>", "solicitante": "", "quando": "2026-12-01T08:30"})
    assert "<script>x</script>" not in review.text and "&lt;script&gt;" in review.text
    assert "<img src=x" not in review.text


def test_compiled_css_served_locally(app_client: TestClient) -> None:
    css = app_client.get("/static/web.css")
    assert css.status_code == 200 and "text/css" in css.headers["content-type"]
    assert ".bg-lock-active-bg" in css.text and "@import" not in css.text
