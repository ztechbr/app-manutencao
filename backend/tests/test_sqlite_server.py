"""ADR-009: SQLite como banco do servidor — somente SQLite, pragmas de durabilidade e escrita concorrente."""

import threading
from pathlib import Path

import pytest
from sqlalchemy import text

from maximolock.infra.db import BUSY_TIMEOUT_MS, Database, UnsupportedDatabase, make_engine


def test_rejects_non_sqlite_urls() -> None:
    for url in ("mssql+pyodbc://u:p@host/db?driver=ODBC+Driver+18+for+SQL+Server", "postgresql://u@h/db"):
        with pytest.raises(UnsupportedDatabase):
            make_engine(url)


def test_pragmas_on_every_connection(tmp_path: Path) -> None:
    db = Database(f"sqlite:///{(tmp_path / 'p.db').as_posix()}")
    with db.unit_of_work() as session:
        values = {name: session.execute(text(f"PRAGMA {name}")).scalar()
                  for name in ("journal_mode", "foreign_keys", "synchronous", "busy_timeout")}
    assert values == {"journal_mode": "wal", "foreign_keys": 1, "synchronous": 2, "busy_timeout": BUSY_TIMEOUT_MS}


def test_concurrent_read_then_write_is_serialized(tmp_path: Path) -> None:
    """Sem BEGIN IMMEDIATE, a promoção leitura→escrita concorrente falha com SQLITE_BUSY ("database is locked")."""
    db = Database(f"sqlite:///{(tmp_path / 'c.db').as_posix()}")
    with db.unit_of_work() as session:
        session.execute(text("CREATE TABLE counter (id INTEGER PRIMARY KEY, n INTEGER NOT NULL)"))
        session.execute(text("INSERT INTO counter (id, n) VALUES (1, 0)"))
    threads, rounds = 8, 25
    errors: list[BaseException] = []

    def worker() -> None:
        try:
            for _ in range(rounds):
                with db.unit_of_work() as s:
                    n = s.execute(text("SELECT n FROM counter WHERE id = 1")).scalar_one()
                    s.execute(text("UPDATE counter SET n = :n WHERE id = 1"), {"n": n + 1})
        except BaseException as exc:
            errors.append(exc)

    pool = [threading.Thread(target=worker) for _ in range(threads)]
    for t in pool:
        t.start()
    for t in pool:
        t.join()
    assert errors == []
    with db.unit_of_work() as session:
        assert session.execute(text("SELECT n FROM counter WHERE id = 1")).scalar_one() == threads * rounds
