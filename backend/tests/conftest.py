"""Fixtures: banco migrado (SQLite ou SQL Server), seed sintético, cliente HTTP e construtores de evento."""

import hashlib
import io
import os
import secrets
import uuid
from collections.abc import Iterator
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine, text

from maximolock.config import Settings
from maximolock.infra.db import Database
from maximolock.infra.migrate import upgrade
from maximolock.main import create_app
from maximolock.seed import DEVICE_OP, SITE_A, demo_id, seed

PASSWORD = "Senha-Demo-123"


def _mssql_fresh(base_url: str) -> str:
    name = f"ml_test_{secrets.token_hex(4)}"
    engine = create_engine(base_url, isolation_level="AUTOCOMMIT")
    with engine.connect() as conn:
        conn.execute(text(f"CREATE DATABASE [{name}]"))
    engine.dispose()
    return base_url.replace("/master?", f"/{name}?")


@pytest.fixture(scope="session")
def db_url(tmp_path_factory: pytest.TempPathFactory) -> str:
    mssql = os.environ.get("MAXIMOLOCK_TEST_MSSQL_URL")
    if mssql:
        return _mssql_fresh(mssql)
    return f"sqlite:///{(tmp_path_factory.mktemp('db') / 'test.db').as_posix()}"


@pytest.fixture
def settings(tmp_path: Path, db_url: str) -> Settings:
    url = db_url
    if url.startswith("sqlite"):
        url = f"sqlite:///{(tmp_path / 'test.db').as_posix()}"
    elif "ml_test_" in url:
        url = _mssql_fresh(os.environ["MAXIMOLOCK_TEST_MSSQL_URL"])
    return Settings(database_url=url, evidence_dir=tmp_path / "evidence", upload_dir=tmp_path / "uploads",
                    evidence_key=secrets.token_bytes(32), upload_key=secrets.token_bytes(32),
                    grant_key_seed=secrets.token_bytes(32), timezone=ZoneInfo("America/Sao_Paulo"),
                    cookie_secure=False, ocr_queue_limit=3)


@pytest.fixture
def app_client(settings: Settings) -> Iterator[TestClient]:
    upgrade(settings.database_url)
    with Database(settings.database_url).unit_of_work() as session:
        seed(session, PASSWORD)
    app = create_app(settings)
    with TestClient(app) as client:
        yield client


def login(client: TestClient, user: str, channel: str = "WEB", device: str | None = None) -> dict[str, Any]:
    body = {"login": user, "password": PASSWORD, "channel": channel}
    if device:
        body["deviceId"] = device
    resp = client.post("/api/v1/auth/login", json=body)
    assert resp.status_code == 200, resp.text
    data = resp.json()
    data["headers"] = {"Authorization": f"Bearer {data['token']}"}
    return data


@pytest.fixture
def op(app_client: TestClient) -> dict[str, Any]:
    return login(app_client, "op.demo", "MOBILE", DEVICE_OP)


def grant_id(session_data: dict[str, Any]) -> str:
    import base64
    import json

    body = session_data["offlineGrant"].split(".")[0]
    return str(json.loads(base64.urlsafe_b64decode(body))["gid"])


def ref(short: str, value: str, **extra: Any) -> dict[str, Any]:
    return {"value": value, "entityId": demo_id(short), "origin": "MANUAL", **extra}


def opening(card_id: str, serial: str, tag: tuple[str, str] = ("t-n3m03", "N3M03"),
            occurred: str = "2026-11-29T09:00:00-03:00", evidence: list[str] | None = None,
            grant: str | None = None, **payload: Any) -> dict[str, Any]:
    body = {"serial": serial, "cardType": "ELETRICO", "siteId": SITE_A, "dateConfirmed": True,
            "tag": ref(tag[0], tag[1], level="EQUIPAMENTO"), "solicitante": ref("p-1", "João Silva"),
            "departamento": ref("d-mele", "Manutenção Elétrica"), "operador": ref("p-2", "João Silva"),
            "executor": ref("p-3", "Joana Silveira"), "evidenceIds": evidence or []}
    body.update(payload)
    return {"eventId": str(uuid.uuid4()), "cardId": card_id, "baseVersion": 0, "type": "OPENING_RECORDED",
            "occurredAt": occurred, "payload": body, "grantId": grant, "recordedAt": _now()}


def unlock(card_id: str, base: int, occurred: str = "2026-11-29T17:00:00-03:00",
           evidence: list[str] | None = None, grant: str | None = None) -> dict[str, Any]:
    return {"eventId": str(uuid.uuid4()), "cardId": card_id, "baseVersion": base, "type": "UNLOCK_RECORDED",
            "occurredAt": occurred, "grantId": grant, "recordedAt": _now(),
            "payload": {"dateConfirmed": True, "solicitante": ref("p-1", "João Silva"),
                        "executor": ref("p-3", "Joana Silveira"), "evidenceIds": evidence or []}}


def _now() -> str:
    from datetime import UTC, datetime

    return datetime.now(UTC).replace(microsecond=0).isoformat()


def png(color: tuple[int, int, int] = (200, 30, 30)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (64, 48), color).save(buf, format="PNG")
    return buf.getvalue()


def send_photo(client: TestClient, headers: dict[str, str], card_id: str, phase: str,
               data: bytes | None = None, evidence_id: str | None = None, sha: str | None = None) -> Any:
    data = data if data is not None else png()
    form = {"evidenceId": evidence_id or str(uuid.uuid4()), "cardId": card_id, "phase": phase,
            "sha256": sha or hashlib.sha256(data).hexdigest()}
    return client.post("/api/v1/evidence", data=form, files={"file": ("f.png", data, "image/png")},
                       headers=headers)


def new_id() -> str:
    return str(uuid.uuid4())
