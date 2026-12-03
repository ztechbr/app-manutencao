"""Fluxo integrado: abertura, foto, sync idempotente, desbloqueio e baixa (AT07, AT08, AT10, AT11, AT32, AT35)."""

from datetime import datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from fastapi.testclient import TestClient

from tests.conftest import grant_id, login, new_id, opening, send_photo, unlock

TZ = ZoneInfo("America/Sao_Paulo")


def ago(hours: float) -> str:
    return (datetime.now(TZ) - timedelta(hours=hours)).replace(microsecond=0).isoformat()


def post(client: TestClient, s: dict[str, Any], *events: dict[str, Any]) -> list[dict[str, Any]]:
    resp = client.post("/api/v1/sync/events", json={"events": list(events)}, headers=s["headers"])
    assert resp.status_code == 200, resp.text
    return resp.json()["results"]  # type: ignore[no-any-return]


def board(client: TestClient, s: dict[str, Any], **params: str) -> dict[str, Any]:
    resp = client.get("/api/v1/dashboard", params=params, headers=s["headers"])
    assert resp.status_code == 200, resp.text
    return resp.json()  # type: ignore[no-any-return]


def find(data: dict[str, Any], card_id: str) -> tuple[str, dict[str, Any]] | None:
    for group in ("ativos", "desbloqueadosRecentes"):
        for item in data[group]:
            if item["id"] == card_id:
                return group, item
    return None


def test_open_photo_sync_unlock_and_confirmed_baixa(app_client: TestClient, op: dict[str, Any]) -> None:
    gid, card, photo_i, photo_f = grant_id(op), new_id(), new_id(), new_id()
    ev = opening(card, "91002", occurred=ago(5), evidence=[photo_i], grant=gid)
    first = post(app_client, op, ev)[0]
    assert first["result"] == "accepted" and first["serverVersion"] == 1
    assert first["pendingEvidenceIds"] == [photo_i]
    assert post(app_client, op, ev)[0]["result"] == "duplicate"  # queda entre envio e ACK (AT10)
    assert send_photo(app_client, op["headers"], card, "INICIAL", evidence_id=photo_i).json()["result"] == "accepted"
    group, item = find(board(app_client, op), card) or ("", {})
    assert group == "ativos" and item["presentation"] == "DESTAQUE" and item["status"] == "Bloqueio ativo"
    assert item["os"] == "Integração futura"
    res = post(app_client, op, unlock(card, 1, occurred=ago(1), evidence=[photo_f], grant=gid))[0]
    assert res["result"] == "accepted" and res["serverVersion"] == 2
    group, item = find(board(app_client, op), card) or ("", {})
    assert group == "ativos" and "baixa pendente" in item["status"]  # AT32
    assert "Evidência final pendente" in item["pendencias"]
    up = send_photo(app_client, op["headers"], card, "FINAL", evidence_id=photo_f).json()
    assert up["baixaConfirmada"] is True
    group, item = find(board(app_client, op), card) or ("", {})
    assert group == "desbloqueadosRecentes" and item["presentation"] == "NEUTRO"
    assert item["status"] == "Desbloqueio confirmado"


def test_two_cards_same_tag_only_one_unlocked_at35_at53(app_client: TestClient, op: dict[str, Any]) -> None:
    gid, a, b = grant_id(op), new_id(), new_id()
    assert post(app_client, op, opening(a, "A-1", occurred=ago(3), grant=gid),
                opening(b, "A-2", occurred=ago(3), grant=gid))[1]["result"] == "accepted"
    post(app_client, op, unlock(a, 1, occurred=ago(1), grant=gid))
    send_photo(app_client, op["headers"], a, "FINAL")
    data = board(app_client, op)
    assert find(data, a)[0] == "desbloqueadosRecentes"  # type: ignore[index]
    assert find(data, b)[0] == "ativos"  # type: ignore[index]
    detail = app_client.get(f"/api/v1/cards/{b}", headers=op["headers"]).json()
    assert detail["docState"] == "ABERTURA_REGISTRADA" and detail["version"] == 1


def test_repeated_card_is_conflict_not_duplicate_at07(app_client: TestClient, op: dict[str, Any]) -> None:
    gid = grant_id(op)
    assert post(app_client, op, opening(new_id(), "SER-9", occurred=ago(2), grant=gid))[0]["result"] == "accepted"
    res = post(app_client, op, opening(new_id(), "SER-9", occurred=ago(2), grant=gid))[0]
    assert res["result"] == "conflict" and res["errorCode"] == "SERIAL_DUPLICADO"
    cards = app_client.get("/api/v1/cards", params={"q": "SER-9"}, headers=op["headers"]).json()["items"]
    assert len(cards) == 1


def test_event_id_reuse_with_other_content_is_conflict(app_client: TestClient, op: dict[str, Any]) -> None:
    ev = opening(new_id(), "R-1", occurred=ago(2), grant=grant_id(op))
    post(app_client, op, ev)
    tampered = {**ev, "payload": {**ev["payload"], "lacre": "L-99"}}
    res = post(app_client, op, tampered)[0]
    assert res["result"] == "conflict" and res["errorCode"] == "EVENTO_REUTILIZADO"


def test_unlock_before_opening_rejected_at08(app_client: TestClient, op: dict[str, Any]) -> None:
    gid, card = grant_id(op), new_id()
    post(app_client, op, opening(card, "D-1", occurred=ago(3), grant=gid))
    res = post(app_client, op, unlock(card, 1, occurred=ago(4), grant=gid))[0]
    assert res["result"] == "rejected" and res["errorCode"] == "DESBLOQUEIO_ANTES_ABERTURA"


def test_unlock_without_central_opening_is_not_invented(app_client: TestClient, op: dict[str, Any]) -> None:
    res = post(app_client, op, unlock(new_id(), 1, occurred=ago(1), grant=grant_id(op)))[0]
    assert res["result"] == "rejected" and res["errorCode"] == "CARTAO_NAO_ENCONTRADO"


def test_concurrent_unlocks_web_and_mobile_at23_at60(app_client: TestClient, op: dict[str, Any]) -> None:
    gid, card = grant_id(op), new_id()
    web = login(app_client, "op2.demo", "WEB")
    post(app_client, op, opening(card, "C-1", occurred=ago(5), grant=gid))
    first = post(app_client, web, unlock(card, 1, occurred=ago(2)))[0]
    second = post(app_client, op, unlock(card, 1, occurred=ago(1), grant=gid))[0]
    assert first["result"] == "accepted"
    assert second["result"] == "conflict" and second["errorCode"] == "DESBLOQUEIO_JA_REGISTRADO"
    send_photo(app_client, web["headers"], card, "FINAL")
    group, item = find(board(app_client, op), card) or ("", {})
    assert group == "ativos" and "Conflito em revisão" in item["pendencias"]  # conflito impeditivo
    admin = login(app_client, "admin.demo", "WEB")
    conflicts = app_client.get("/api/v1/admin/conflicts", headers=admin["headers"]).json()
    target = next(c for c in conflicts if c["cardId"] == card)
    assert target["clientEnvelope"]["occurredAt"]  # ambos os valores preservados
    resp = app_client.post("/api/v1/admin/conflict-decisions", headers=admin["headers"],
                           json={"conflictId": target["id"], "decision": "MANTER_SERVIDOR",
                                 "reason": "Registro web conferido com a ficha física"})
    assert resp.status_code == 200
    assert find(board(app_client, op), card)[0] == "desbloqueadosRecentes"  # type: ignore[index]


def test_photo_hash_mismatch_rejected_at21(app_client: TestClient, op: dict[str, Any]) -> None:
    card = new_id()
    post(app_client, op, opening(card, "H-1", occurred=ago(2), grant=grant_id(op)))
    resp = send_photo(app_client, op["headers"], card, "INICIAL", sha="0" * 64)
    assert resp.status_code == 422 and resp.json()["detail"]["errorCode"] == "HASH_DIVERGENTE"
    fake = send_photo(app_client, op["headers"], card, "INICIAL", data=b"%PDF-1.4 not an image")
    assert fake.status_code == 422 and fake.json()["detail"]["errorCode"] == "IMAGEM_INVALIDA"


def test_os_reference_not_reused_at13(app_client: TestClient, op: dict[str, Any]) -> None:
    gid, os_ref = grant_id(op), {"mode": "REFERENCIA_NAO_VERIFICADA", "numero": "OS-777"}
    assert post(app_client, op, opening(new_id(), "O-1", occurred=ago(2), grant=gid, os=os_ref))[0][
        "result"] == "accepted"
    res = post(app_client, op, opening(new_id(), "O-2", occurred=ago(2), grant=gid, os=os_ref))[0]
    assert res["result"] == "conflict" and res["errorCode"] == "OS_JA_ASSOCIADA"
    item = board(app_client, op, serial="O-1")["ativos"][0]
    assert item["os"] == "Referência não verificada: OS-777"
