"""Ambiente Alembic. Migrations escritas à mão, transacionais e não destrutivas (expand-contract)."""

import os

from alembic import context
from sqlalchemy import create_engine

url = context.config.get_main_option("sqlalchemy.url") or os.environ.get(
    "MAXIMOLOCK_DATABASE_URL", "sqlite:///var/dev.db")


def run() -> None:
    engine = create_engine(url)
    with engine.connect() as connection:
        context.configure(connection=connection, transactional_ddl=True, render_as_batch=url.startswith("sqlite"))
        with context.begin_transaction():
            context.run_migrations()


run()
