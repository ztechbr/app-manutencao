"""Backup/restauração conjunta de banco e evidências (T022, RNF07): manifesto SHA-256 e verificação cruzada.

Banco SQLite (ADR-025): cópia consistente online pela API de backup do sqlite3, conferida com
`PRAGMA integrity_check`. Os arquivos de evidência continuam cifrados (chave fora do backup).
"""

import hashlib
import json
import shutil
import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.engine import make_url

from maximolock.config import Settings
from maximolock.infra.db import Database
from maximolock.infra.models_cards import Evidence


class BackupError(Exception):
    """Backup incompleto ou divergente: nunca restaurar parcialmente."""


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _sqlite_path(url: str) -> Path:
    database = make_url(url).database
    if not database:
        raise BackupError("URL SQLite sem arquivo")
    return Path(database)


def _integrity(path: Path) -> None:
    conn = sqlite3.connect(path)
    try:
        result = conn.execute("PRAGMA integrity_check").fetchall()
    finally:
        conn.close()
    if result != [("ok",)]:
        raise BackupError(f"integrity_check falhou: {result[:3]}")


def create(settings: Settings, out: Path) -> dict[str, Any]:
    if out.exists() and any(out.iterdir()):
        raise BackupError(f"destino não vazio: {out}")
    out.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, Any] = {"format": 1, "createdAt": datetime.now(UTC).isoformat(), "files": {}}
    src = sqlite3.connect(_sqlite_path(settings.database_url))
    dst = sqlite3.connect(out / "database.sqlite")
    try:
        with dst:
            src.backup(dst)
    finally:
        src.close()
        dst.close()
    _integrity(out / "database.sqlite")
    manifest["database"] = {"kind": "sqlite", "file": "database.sqlite"}
    for root_name, root in (("evidence", settings.evidence_dir),):
        if root.exists():
            for f in sorted(p for p in root.rglob("*") if p.is_file() and not p.name.endswith(".tmp")):
                rel = f"{root_name}/{f.relative_to(root).as_posix()}"
                target = out / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, target)
    for f in sorted(p for p in out.rglob("*") if p.is_file()):
        manifest["files"][f.relative_to(out).as_posix()] = _sha(f)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    return manifest


def verify(backup: Path) -> dict[str, Any]:
    manifest: dict[str, Any] = json.loads((backup / "manifest.json").read_text(encoding="utf-8"))
    bad = [rel for rel, sha in manifest["files"].items()
           if not (backup / rel).is_file() or _sha(backup / rel) != sha]
    extra = [p.relative_to(backup).as_posix() for p in backup.rglob("*")
             if p.is_file() and p.name != "manifest.json" and p.relative_to(backup).as_posix() not in manifest["files"]]
    if bad or extra:
        raise BackupError(f"backup divergente: alterados/ausentes={bad} extras={extra}")
    return manifest


def restore(backup: Path, settings: Settings) -> dict[str, int]:
    """Restaura em destino vazio, depois confere evidências referenciadas × arquivos (sem órfãos/ausentes)."""
    manifest = verify(backup)
    if manifest["database"]["kind"] != "sqlite":
        raise BackupError("formato de backup não suportado (somente SQLite, ADR-025)")
    _integrity(backup / "database.sqlite")
    db_path = _sqlite_path(settings.database_url)
    if db_path.exists() or (settings.evidence_dir.exists() and any(settings.evidence_dir.iterdir())):
        raise BackupError("destino de restauração não está vazio")
    db_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(backup / "database.sqlite", db_path)
    settings.evidence_dir.mkdir(parents=True, exist_ok=True)
    for rel in manifest["files"]:
        if rel.startswith("evidence/"):
            target = settings.evidence_dir / rel.removeprefix("evidence/")
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(backup / rel, target)
    return cross_check(settings)


def cross_check(settings: Settings) -> dict[str, int]:
    with Database(settings.database_url).unit_of_work() as session:
        keys = {f"{k[:2]}/{k}.mle" for k in session.execute(select(Evidence.storage_key)).scalars()}
    files = {p.relative_to(settings.evidence_dir).as_posix() for p in settings.evidence_dir.rglob("*") if p.is_file()}
    missing = [k for k in keys if k not in files]
    if missing:
        raise BackupError(f"evidências referenciadas sem arquivo: {len(missing)}")
    return {"evidences": len(keys), "orphanFiles": len(files - keys)}
