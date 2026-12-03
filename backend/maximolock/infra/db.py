"""Engine SQLite do servidor (ADR-009), sessão por unidade de trabalho e tipos de coluna."""

import json
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import DateTime, Engine, Text, TypeDecorator, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class UtcDateTime(TypeDecorator[datetime]):
    """Armazena UTC sem fuso (portável) e devolve datetime consciente em UTC."""

    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect: Any) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            raise ValueError("datetime sem fuso não é aceito")
        return value.astimezone(UTC).replace(tzinfo=None)

    def process_result_value(self, value: datetime | None, dialect: Any) -> datetime | None:
        return None if value is None else value.replace(tzinfo=UTC)


class JsonText(TypeDecorator[Any]):
    """JSON serializado em TEXT."""

    impl = Text
    cache_ok = True

    def process_bind_param(self, value: Any, dialect: Any) -> str | None:
        return None if value is None else json.dumps(value, ensure_ascii=False, sort_keys=True)

    def process_result_value(self, value: str | None, dialect: Any) -> Any:
        return None if value is None else json.loads(value)


class Base(DeclarativeBase):
    pass


def utcnow() -> datetime:
    return datetime.now(UTC)


BUSY_TIMEOUT_MS = 10_000


class UnsupportedDatabase(ValueError):
    """Somente SQLite é suportado no servidor (ADR-009)."""


def make_engine(url: str) -> Engine:
    """SQLite em arquivo local (nunca em compartilhamento de rede), WAL e gravação durável.

    Cada unidade de trabalho abre com BEGIN IMMEDIATE: o lock de escrita é reservado no início, então
    leitura-seguida-de-escrita concorrente espera (busy_timeout) em vez de falhar com SQLITE_BUSY.
    """
    if not url.startswith("sqlite"):
        raise UnsupportedDatabase("MAXIMOLOCK_DATABASE_URL deve ser sqlite:///<arquivo> (ADR-009)")
    engine = create_engine(url, connect_args={"check_same_thread": False, "timeout": BUSY_TIMEOUT_MS / 1000})

    @event.listens_for(engine, "connect")
    def _pragmas(conn: Any, _record: Any) -> None:
        conn.isolation_level = None  # transações controladas pelo evento "begin" abaixo
        cur = conn.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.execute("PRAGMA journal_mode=WAL")
        cur.execute("PRAGMA synchronous=FULL")  # evidência confirmada sobrevive a queda de energia
        cur.execute(f"PRAGMA busy_timeout={BUSY_TIMEOUT_MS}")
        cur.close()

    @event.listens_for(engine, "begin")
    def _begin(conn: Any) -> None:
        conn.exec_driver_sql("BEGIN IMMEDIATE")

    return engine


class Database:
    def __init__(self, url: str) -> None:
        self.engine = make_engine(url)
        self._factory = sessionmaker(self.engine, expire_on_commit=False)

    @contextmanager
    def unit_of_work(self) -> Iterator[Session]:
        """Sessão transacional: o caso de uso decide; commit ao final, rollback em erro."""
        session = self._factory()
        try:
            yield session
            session.commit()
        except BaseException:
            session.rollback()
            raise
        finally:
            session.close()
