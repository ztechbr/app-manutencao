"""Ponto de entrada ASGI: `uvicorn maximolock.asgi:app` (segredos via ambiente ou MAXIMOLOCK_ENV_FILE)."""

import os
from pathlib import Path

from maximolock.cli import load_env
from maximolock.main import create_app

load_env(Path(os.environ.get("MAXIMOLOCK_ENV_FILE", "var/secrets.env")))
app = create_app()
