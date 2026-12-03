"""Dependências HTTP: contexto, unidade de trabalho e autenticação por Bearer ou cookie + CSRF."""

from collections.abc import Iterator
from dataclasses import dataclass

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from maximolock.config import Settings
from maximolock.domain.enums import Channel
from maximolock.infra.db import Database
from maximolock.infra.evidence_store import EvidenceStore
from maximolock.infra.security import GrantSigner, same
from maximolock.services import auth
from maximolock.services.common import Actor

COOKIE = "ml_session"
SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}


@dataclass
class AppContext:
    settings: Settings
    db: Database
    evidence: EvidenceStore
    uploads: EvidenceStore
    signer: GrantSigner


def ctx(request: Request) -> AppContext:
    context: AppContext = request.app.state.ctx
    return context


def db_session(c: AppContext = Depends(ctx)) -> Iterator[Session]:
    with c.db.unit_of_work() as session:
        yield session


def _token(request: Request) -> tuple[str | None, bool]:
    header = request.headers.get("authorization", "")
    if header.lower().startswith("bearer "):
        return header[7:].strip(), False
    return request.cookies.get(COOKIE), True


def actor_for(*channels: Channel):  # type: ignore[no-untyped-def]
    """Fábrica de dependência: autentica e restringe canais no servidor (não confia em header de canal)."""

    def dependency(request: Request, session: Session = Depends(db_session)) -> Actor:
        token, from_cookie = _token(request)
        try:
            actor = auth.resolve(session, token, channels)
        except auth.AuthFailed as exc:
            raise HTTPException(401, detail={"errorCode": "NAO_AUTENTICADO", "message": str(exc)}) from exc
        if from_cookie and request.method not in SAFE_METHODS:
            sent = request.headers.get("x-csrf-token", "")
            if not sent or not same(sent, actor.csrf_token):
                raise HTTPException(403, detail={"errorCode": "CSRF", "message": "token CSRF inválido"})
        return actor

    return dependency


DEVICE_OR_WEB = actor_for(Channel.MOBILE, Channel.WEB)
WEB_ONLY = actor_for(Channel.WEB)
ANY_READER = actor_for(Channel.MOBILE, Channel.WEB, Channel.DASHBOARD)
