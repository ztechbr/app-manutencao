"""Migrations sem deriva, idempotentes, preservando dados; cofre de evidências cifrado (AT75, AT95-AT96)."""

import hashlib
import secrets
from pathlib import Path

import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import create_engine, func, select

from maximolock.config import Settings
from maximolock.infra.db import Base, Database
from maximolock.infra.evidence_store import EvidenceIntegrityError, EvidenceStore
from maximolock.infra.migrate import upgrade
from maximolock.infra.models_catalog import Person
from maximolock.seed import seed
from tests.conftest import PASSWORD


def test_migrations_match_models_and_rerun_preserves_data(settings: Settings) -> None:
    upgrade(settings.database_url)
    with Database(settings.database_url).unit_of_work() as session:
        seed(session, PASSWORD)
    engine = create_engine(settings.database_url)
    with engine.connect() as conn:
        diff = compare_metadata(MigrationContext.configure(conn, opts={"compare_type": False}), Base.metadata)
    assert diff == [], diff
    upgrade(settings.database_url)  # repetir não altera nem apaga
    with Database(settings.database_url).unit_of_work() as session:
        assert session.execute(select(func.count()).select_from(Person)).scalar_one() == 8
        zero = session.execute(select(Person.matricula).where(Person.matricula == "0047")).scalars().all()
        assert zero == ["0047", "0047"]  # texto com zeros preservado em ambos os sites


def test_evidence_store_encrypts_and_detects_tampering(tmp_path: Path) -> None:
    store = EvidenceStore(tmp_path, secrets.token_bytes(32))
    data = b"\x89PNG-sintetico" * 20
    sha = hashlib.sha256(data).hexdigest()
    key = store.put("e-1", sha, data)
    raw = next(tmp_path.glob("*/*.mle")).read_bytes()
    assert data not in raw  # sem texto em claro no volume
    assert store.get(key, "e-1", sha) == data
    with pytest.raises(EvidenceIntegrityError):
        store.get(key, "e-2", sha)  # arquivo não pode ser associado a outro registro
    path = next(tmp_path.glob("*/*.mle"))
    path.write_bytes(raw[:-1] + bytes([raw[-1] ^ 1]))
    with pytest.raises(EvidenceIntegrityError):
        store.get(key, "e-1", sha)
    assert store.orphans(set()) == [key]
    with pytest.raises(EvidenceIntegrityError):
        store.put("e-3", "0" * 64, data)
