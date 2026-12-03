"""T022/RNF07: backup conjunto banco + evidências, verificação de integridade e restauração em destino vazio."""

import dataclasses
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from maximolock import backup
from maximolock.config import Settings
from maximolock.infra.evidence_store import EvidenceStore
from tests.conftest import grant_id, new_id, opening, send_photo

pytestmark = pytest.mark.filterwarnings("ignore::DeprecationWarning")


def test_backup_verify_restore(app_client: TestClient, settings: Settings, op: dict[str, Any],
                               tmp_path: Path) -> None:
    if not settings.database_url.startswith("sqlite"):
        pytest.skip("restauração automatizada coberta apenas em SQLite; SQL Server segue runbook")
    card = new_id()
    event = opening(card, "93001", grant=grant_id(op))
    assert app_client.post("/api/v1/sync/events", json={"events": [event]}, headers=op["headers"]).status_code == 200
    assert send_photo(app_client, op["headers"], card, "INICIAL").status_code == 200

    out = tmp_path / "bkp"
    manifest = backup.create(settings, out)
    assert manifest["database"]["kind"] == "sqlite" and any(k.startswith("evidence/") for k in manifest["files"])
    with pytest.raises(backup.BackupError):
        backup.create(settings, out)  # nunca sobrescreve backup existente

    target = dataclasses.replace(settings, database_url=f"sqlite:///{(tmp_path / 'r' / 'db.sqlite').as_posix()}",
                                 evidence_dir=tmp_path / "r" / "evidence")
    result = backup.restore(out, target)
    assert result == {"evidences": 1, "orphanFiles": 0}
    with pytest.raises(backup.BackupError):
        backup.restore(out, target)  # destino não vazio

    evidence_file = next(p for p in out.rglob("*.mle"))
    evidence_file.write_bytes(evidence_file.read_bytes()[:-1] + b"\x00")
    with pytest.raises(backup.BackupError, match="divergente"):
        backup.verify(out)
    assert EvidenceStore(target.evidence_dir, settings.evidence_key).orphans(set()) is not None
