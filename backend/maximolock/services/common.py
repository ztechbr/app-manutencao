"""Ator autenticado, sequência de delta e auditoria append-only."""

import uuid
from dataclasses import dataclass
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from maximolock.domain.enums import Channel, Role
from maximolock.domain.errors import Forbidden
from maximolock.infra.db import utcnow
from maximolock.infra.models_cards import AuditEvent
from maximolock.infra.models_catalog import Counter


@dataclass(frozen=True)
class Actor:
    user_id: str
    login: str
    display_name: str
    role: Role
    site_ids: frozenset[str]
    channel: Channel
    session_id: str
    device_id: str | None = None
    csrf_token: str = ""

    def require_site(self, site_id: str) -> None:
        if site_id not in self.site_ids:
            raise Forbidden("FORA_DO_ESCOPO", "unidade fora do escopo do usuário")

    def require_role(self, *roles: Role) -> None:
        if self.role not in roles:
            raise Forbidden("SEM_PERMISSAO", "perfil sem permissão para esta operação")

    def require_write_channel(self) -> None:
        if self.channel == Channel.DASHBOARD:
            raise Forbidden("CANAL_SOMENTE_LEITURA", "o painel não grava dados")


def new_id() -> str:
    return str(uuid.uuid4())


def next_seq(session: Session, name: str = "delta") -> int:
    row = session.execute(select(Counter).where(Counter.name == name).with_for_update()).scalar_one_or_none()
    if row is None:
        row = Counter(name=name, value=0)
        session.add(row)
    row.value += 1
    session.flush()
    return row.value


def audit(session: Session, resource_id: str, action: str, actor: Actor | None, *,
          before: Any = None, after: Any = None, reason: str | None = None,
          event_at: str | None = None) -> None:
    session.add(AuditEvent(
        resource_id=resource_id, actor_id=actor.user_id if actor else None,
        device_id=actor.device_id if actor else None, action=action, before=before, after=after,
        reason=reason, event_at=event_at, received_at=utcnow()))
