"""Perfis, escopo, canais, quarentena, correções, propostas e importação (AT01-AT03, AT12, AT17, AT30,
AT41, AT61, AT63, AT71-AT74, AT102)."""

from typing import Any

from fastapi.testclient import TestClient

from maximolock.seed import DEVICE_OP, SITE_A, demo_id
from tests.conftest import PASSWORD, grant_id, login, new_id, opening, send_photo, unlock
from tests.test_flow_integrated import ago, board, post


def test_unauthenticated_and_wrong_password_at01(app_client: TestClient) -> None:
    assert app_client.get("/api/v1/dashboard").status_code == 401
    bad = app_client.post("/api/v1/auth/login", json={"login": "op.demo", "password": "x", "channel": "WEB"})
    assert bad.status_code == 401


def test_lockout_after_repeated_failures_at74(app_client: TestClient) -> None:
    for _ in range(5):
        app_client.post("/api/v1/auth/login", json={"login": "op2.demo", "password": "errada", "channel": "WEB"})
    ok = app_client.post("/api/v1/auth/login", json={"login": "op2.demo", "password": PASSWORD, "channel": "WEB"})
    assert ok.status_code == 401  # bloqueio temporário mesmo com a senha correta


def test_mobile_login_requires_provisioned_device(app_client: TestClient) -> None:
    body = {"login": "op2.demo", "password": PASSWORD, "channel": "MOBILE", "deviceId": DEVICE_OP}
    assert app_client.post("/api/v1/auth/login", json=body).status_code == 403


def test_photo_access_by_profile_and_site_at17_at71(app_client: TestClient, op: dict[str, Any]) -> None:
    card = new_id()
    post(app_client, op, opening(card, "F-1", occurred=ago(2), grant=grant_id(op)))
    evidence_id = send_photo(app_client, op["headers"], card, "INICIAL").json()["evidenceId"]
    url = f"/api/v1/evidence/{evidence_id}"
    assert app_client.get(url, headers=op["headers"]).status_code == 200
    consulta = login(app_client, "consulta.demo", "WEB")
    assert app_client.get(url, headers=consulta["headers"]).status_code == 403
    other_site = login(app_client, "op.b", "WEB")
    assert app_client.get(url, headers=other_site["headers"]).status_code == 404
    dash = login(app_client, "consulta.demo", "DASHBOARD")
    assert app_client.get(url, headers=dash["headers"]).status_code == 403  # canal do painel não lê fotos
    detail = app_client.get(f"/api/v1/cards/{card}", headers=consulta["headers"]).json()
    assert "solicitante" not in detail["snapshot"]  # nomes restritos por perfil (ADR-006)


def test_dashboard_scope_and_read_only_at102(app_client: TestClient, op: dict[str, Any]) -> None:
    card = new_id()
    post(app_client, op, opening(card, "S-1", occurred=ago(2), grant=grant_id(op)))
    dash_a = login(app_client, "consulta.demo", "DASHBOARD")
    dash_b = login(app_client, "consulta.b", "DASHBOARD")
    assert any(i["id"] == card for i in board(app_client, dash_a)["ativos"])
    assert all(i["id"] != card for i in board(app_client, dash_b)["ativos"])
    write = app_client.post("/api/v1/sync/events", headers=dash_a["headers"],
                            json={"events": [opening(new_id(), "S-2", occurred=ago(1))]})
    assert write.status_code == 403
    app_client.post("/api/v1/auth/logout", headers=dash_a["headers"])
    assert app_client.get("/api/v1/dashboard", headers=dash_a["headers"]).status_code == 401  # sessão encerrada


def test_consulta_cannot_record_at61(app_client: TestClient) -> None:
    consulta = login(app_client, "consulta.demo", "WEB")
    res = post(app_client, consulta, opening(new_id(), "Q-1", occurred=ago(1)))[0]
    assert res["result"] == "rejected" and res["errorCode"] == "SEM_PERMISSAO"


def test_other_site_cannot_record_at71(app_client: TestClient) -> None:
    other = login(app_client, "op.b", "WEB")
    res = post(app_client, other, opening(new_id(), "X-1", occurred=ago(1)))[0]
    assert res["result"] == "rejected" and res["errorCode"] == "FORA_DO_ESCOPO"


def test_quarantine_without_valid_grant_at72_at73(app_client: TestClient, op: dict[str, Any]) -> None:
    ev = opening(new_id(), "G-1", occurred=ago(1), grant=None)
    res = post(app_client, op, ev)[0]
    assert res["result"] == "quarantined" and res["errorCode"] == "CONCESSAO_AUSENTE"
    stale = opening(new_id(), "G-2", occurred=ago(30), grant=grant_id(op))
    stale["recordedAt"] = ago(30)  # registrado antes da concessão vigente
    assert post(app_client, op, stale)[0]["errorCode"] == "FORA_DA_CONCESSAO"
    assert post(app_client, op, ev)[0]["result"] == "quarantined"  # retry não vira aceitação
    admin = login(app_client, "admin.demo", "WEB")
    queue = app_client.get("/api/v1/admin/quarantine", headers=admin["headers"]).json()
    assert {q["reason"] for q in queue} >= {"CONCESSAO_AUSENTE", "FORA_DA_CONCESSAO"}


def test_revoked_device_loses_access(app_client: TestClient, op: dict[str, Any]) -> None:
    admin = login(app_client, "admin.demo", "WEB")
    resp = app_client.post(f"/api/v1/admin/devices/{DEVICE_OP}/revoke", headers=admin["headers"],
                           json={"reason": "Aparelho extraviado (teste)"})
    assert resp.status_code == 200
    assert app_client.get("/api/v1/catalogs", headers=op["headers"]).status_code == 401


def test_correction_after_unlock_admin_only_with_reason_at12_at30(app_client: TestClient,
                                                                   op: dict[str, Any]) -> None:
    gid, card = grant_id(op), new_id()
    post(app_client, op, opening(card, "K-1", occurred=ago(4), grant=gid))
    post(app_client, op, unlock(card, 1, occurred=ago(1), grant=gid))
    change = {"eventId": new_id(), "cardId": card, "baseVersion": 2, "type": "CORRECTION_RECORDED",
              "occurredAt": ago(0), "grantId": gid, "recordedAt": ago(0),
              "payload": {"motivo": "Lacre transcrito errado", "changes": {"lacre": "L-123"}}}
    assert post(app_client, op, change)[0]["errorCode"] == "SOMENTE_ADMIN"
    admin = login(app_client, "admin.demo", "WEB")
    no_reason = {**change, "eventId": new_id(), "payload": {"changes": {"lacre": "L-123"}}}
    assert post(app_client, admin, no_reason)[0]["errorCode"] == "MOTIVO_OBRIGATORIO"
    ok = post(app_client, admin, {**change, "eventId": new_id()})[0]
    assert ok["result"] == "accepted" and ok["serverVersion"] == 3
    detail = app_client.get(f"/api/v1/cards/{card}", headers=admin["headers"]).json()
    correction = next(a for a in detail["audit"] if a["action"] == "CORRECAO")
    assert correction["before"]["lacre"] is None and correction["after"]["lacre"] == "L-123"
    assert correction["reason"] == "Lacre transcrito errado"


def test_mobile_cannot_use_server_ocr_at63(app_client: TestClient, op: dict[str, Any]) -> None:
    resp = app_client.post("/api/v1/web/recognitions", headers=op["headers"], data={"idempotencyKey": "k1"},
                           files={"file": ("a.png", b"x", "image/png")})
    assert resp.status_code == 403


def test_provisional_tag_proposal_flow_at03_at44(app_client: TestClient, op: dict[str, Any]) -> None:
    prop_id = new_id()
    body = {"id": prop_id, "siteId": SITE_A, "kind": "TAG", "value": "N3M07", "details": {"description": "?"}}
    created = app_client.post("/api/v1/catalog-proposals", json=body, headers=op["headers"]).json()
    assert created["status"] == "PENDENTE" and created["details"]["levelSintatico"] == "EQUIPAMENTO"
    card = new_id()
    ev = opening(card, "P-1", occurred=ago(1), grant=grant_id(op))
    ev["payload"]["tag"] = {"value": "N3M07", "proposalId": prop_id, "origin": "MANUAL"}
    assert post(app_client, op, ev)[0]["result"] == "accepted"
    detail = app_client.get(f"/api/v1/cards/{card}", headers=op["headers"]).json()
    assert detail["snapshot"]["tag"]["provisional"] is True
    admin = login(app_client, "admin.demo", "WEB")
    decided = app_client.post("/api/v1/admin/catalog-decisions", headers=admin["headers"], json={
        "proposalId": prop_id, "decision": "MAPEAR", "officialId": demo_id("t-n3m08"),
        "reason": "Leitura confirmada em campo"}).json()
    assert decided["status"] == "APROVADA" and decided["officialId"] == demo_id("t-n3m08")
    after = app_client.get(f"/api/v1/cards/{card}", headers=op["headers"]).json()
    assert after["snapshot"]["tag"]["value"] == "N3M07"  # histórico não muda com o cadastro
    delta = app_client.get("/api/v1/catalogs", params={"cursor": 0}, headers=op["headers"]).json()
    mapped = next(p for p in delta["items"]["proposals"] if p["id"] == prop_id)
    assert mapped["officialId"] == demo_id("t-n3m08")


def test_import_errors_per_line_and_text_matricula_at02_at41(app_client: TestClient) -> None:
    admin = login(app_client, "admin.demo", "WEB")
    csv_bad = ("site;codigo_externo;matricula;nome;departamento_codigo\n"
               "SITE-DEMO;E1;0099;Pessoa Sintética;MAN-ELE\nSITE-DEMO;E2;47;Outra Pessoa;PROD\n")
    report = app_client.post("/api/v1/admin/imports", headers=admin["headers"], data={"kind": "pessoas",
                             "apply": "true"}, files={"file": ("p.csv", csv_bad.encode(), "text/csv")}).json()
    assert report["applied"] is False and report["errors"][0]["line"] == 3
    good = csv_bad.splitlines()[0] + "\n" + csv_bad.splitlines()[1] + "\n"
    ok = app_client.post("/api/v1/admin/imports", headers=admin["headers"], data={"kind": "pessoas",
                         "apply": "true"}, files={"file": ("p.csv", good.encode(), "text/csv")}).json()
    assert ok["applied"] is True and ok["errors"] == []
    op_web = login(app_client, "op.demo", "WEB")
    people = app_client.get("/api/v1/catalogs", headers=op_web["headers"]).json()["items"]["people"]
    assert any(p["matricula"] == "0099" for p in people)


def test_export_then_reimport_updates_without_duplicating(app_client: TestClient) -> None:
    import io

    from openpyxl import load_workbook

    admin = login(app_client, "admin.demo", "WEB")
    resp = app_client.get("/api/v1/admin/exports/pessoas", headers=admin["headers"])
    assert resp.status_code == 200 and resp.headers["content-type"].startswith("application/vnd.openxml")
    wb = load_workbook(io.BytesIO(resp.content))
    ws = wb.active
    header = [c.value for c in ws[1]]
    assert header[:2] == ["id", "site"] and "matricula" in header
    total = ws.max_row - 1
    assert total > 0
    name_col = header.index("nome") + 1
    ws.cell(row=2, column=name_col, value="Nome Ajustado Excel")
    ws.append([None, ws.cell(row=2, column=2).value, "EXT-NOVO", "0777", "Pessoa Nova", None, None])
    buf = io.BytesIO()
    wb.save(buf)

    def send(apply: bool) -> dict:
        return app_client.post("/api/v1/admin/imports", headers=admin["headers"],
                               data={"kind": "pessoas", "apply": str(apply).lower()},
                               files={"file": ("p.xlsx", buf.getvalue(), "application/octet-stream")}).json()

    preview = send(False)
    assert preview["errors"] == [] and preview["updated"] == 1 and preview["inserted"] == 1
    assert preview["unchanged"] == total - 1 and preview["applied"] is False
    applied = send(True)
    assert applied["applied"] is True
    again = send(True)  # reimportar o mesmo arquivo não duplica (exceto a linha sem id cuja chave agora existe)
    assert again["inserted"] == 0 and again["updated"] == 0
    after = load_workbook(io.BytesIO(app_client.get("/api/v1/admin/exports/pessoas",
                                                    headers=admin["headers"]).content)).active
    names = [r[name_col - 1] for r in after.iter_rows(min_row=2, values_only=True)]
    assert after.max_row - 1 == total + 1 and "Nome Ajustado Excel" in names


def test_import_upsert_by_natural_key_and_duplicates_in_file(app_client: TestClient) -> None:
    admin = login(app_client, "admin.demo", "WEB")

    def send(kind: str, body: str, apply: bool = True) -> dict:
        return app_client.post("/api/v1/admin/imports", headers=admin["headers"],
                               data={"kind": kind, "apply": str(apply).lower()},
                               files={"file": ("x.csv", body.encode(), "text/csv")}).json()

    first = send("departamentos", "site;codigo;nome\nSITE-DEMO;DX1;Depto X\n")
    assert first["applied"] and first["inserted"] == 1
    second = send("departamentos", "site;codigo;nome\nSITE-DEMO;DX1;Depto X renomeado\n")
    assert second["applied"] and second["inserted"] == 0 and second["updated"] == 1
    dup = send("departamentos", "site;codigo;nome\nSITE-DEMO;DX2;A\nSITE-DEMO;DX2;B\n")
    assert dup["applied"] is False and dup["errors"][0]["line"] == 3
    tags = send("tags", "site;tag;descricao;pai\nSITE-DEMO;Z9;Area Z\nSITE-DEMO;Z9A01;Equip Z;Z9\n")
    assert tags["applied"] and tags["inserted"] == 2, tags
    tags2 = send("tags", "site;tag;descricao;pai\nSITE-DEMO;z9a01;Equip Z novo;Z9\n")
    assert tags2["applied"] and tags2["updated"] == 1 and tags2["inserted"] == 0
    cycle = send("tags", "site;tag;descricao;pai\nSITE-DEMO;Z9;Area Z;Z9A01\n")
    assert cycle["applied"] is False and cycle["errors"][0]["field"] == "pai"


def test_web_admin_export_download(app_client: TestClient) -> None:
    from tests.test_web import web_login

    web_login(app_client, "admin.demo")
    page = app_client.get("/web/admin").text
    assert "/web/admin/exportacao?kind=tags" in page
    resp = app_client.get("/web/admin/exportacao", params={"kind": "tags"})
    assert resp.status_code == 200 and "attachment" in resp.headers["content-disposition"]
    assert app_client.get("/web/admin/exportacao", params={"kind": "x"}).status_code == 422
