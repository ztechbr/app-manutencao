"""Configuração por ambiente. Segredos nunca ficam no código (princípio II/IX)."""

import base64
import os
from dataclasses import dataclass, field
from pathlib import Path
from zoneinfo import ZoneInfo


def _env(name: str, default: str | None = None) -> str:
    value = os.environ.get(f"MAXIMOLOCK_{name}", default)
    if value is None:
        raise RuntimeError(f"variável MAXIMOLOCK_{name} não configurada")
    return value


@dataclass(frozen=True)
class Settings:
    database_url: str
    evidence_dir: Path
    upload_dir: Path
    evidence_key: bytes
    upload_key: bytes
    grant_key_seed: bytes
    timezone: ZoneInfo
    cookie_secure: bool
    web_session_hours: int = 8
    mobile_session_hours: int = 12
    offline_grant_hours: int = 12
    dashboard_session_hours: int = 8
    max_upload_bytes: int = 12 * 1024 * 1024
    max_image_pixels: int = 40_000_000
    ocr_job_ttl_minutes: int = 30
    ocr_queue_limit: int = 20
    device_stale_hours: int = 24
    clock_tolerance_minutes: int = 5
    login_max_attempts: int = 5
    login_lock_minutes: int = 15
    demo_banner: bool = True
    extra: dict[str, str] = field(default_factory=dict)

    @property
    def tz_name(self) -> str:
        return str(self.timezone.key)


def _key(name: str) -> bytes:
    raw = base64.b64decode(_env(name))
    if len(raw) != 32:
        raise RuntimeError(f"MAXIMOLOCK_{name} deve conter 32 bytes em base64")
    return raw


def load_settings() -> Settings:
    root = Path(_env("DATA_DIR", "var"))
    return Settings(
        database_url=_env("DATABASE_URL", f"sqlite:///{(root / 'dev.db').as_posix()}"),
        evidence_dir=Path(_env("EVIDENCE_DIR", str(root / "evidence"))),
        upload_dir=Path(_env("UPLOAD_DIR", str(root / "uploads"))),
        evidence_key=_key("EVIDENCE_KEY"),
        upload_key=_key("UPLOAD_KEY"),
        grant_key_seed=_key("GRANT_KEY"),
        timezone=ZoneInfo(_env("TZ", "America/Sao_Paulo")),
        cookie_secure=_env("COOKIE_SECURE", "true").lower() == "true",
    )
