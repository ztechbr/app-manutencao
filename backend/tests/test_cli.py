"""CLI operacional: geração de chaves para o orquestrador (ADR-008)."""

import base64
from pathlib import Path

import pytest

from maximolock.cli import main


def test_gen_keys_print_writes_nothing(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    env_file = tmp_path / "secrets.env"
    assert main(["--env-file", str(env_file), "gen-keys", "--print"]) == 0
    lines = capsys.readouterr().out.strip().splitlines()
    names = [line.split("=", 1)[0] for line in lines]
    assert names == ["MAXIMOLOCK_EVIDENCE_KEY", "MAXIMOLOCK_UPLOAD_KEY", "MAXIMOLOCK_GRANT_KEY"]
    assert all(len(base64.b64decode(line.split("=", 1)[1])) == 32 for line in lines)
    assert len({line.split("=", 1)[1] for line in lines}) == 3
    assert not env_file.exists()
