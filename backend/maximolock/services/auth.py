"""Login próprio, sessões por canal, dispositivos e concessão offline (RF01, RNF11, ADR-006)."""

from dataclasses import dataclass
from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from maximolock.config import Settings
from maximolock.domain.enums import Channel, Role
from maximolock.domain.errors import Forbidden
from maximolock.infra.db import utcnow
from maximolock.infra.models_catalog import AuthSession, Device, OfflineGrant, User, UserSite
from maximolock.infra.security import GrantSigner, new_token, token_digest, verify_password
from maximolock.services.common import Actor, audit, new_id


class AuthFailed(Exception):
    """Credencial inválida, conta bloqueada ou sessão expirada (401)."""


@dataclass(frozen=True)
class LoginResult:
    token: str
    actor: Actor
    expires_at: str
    offline_grant: str | None = None
    grant_expires_at: str | None = None


def _hours(settings: Settings, channel: Channel) -> int:
    return {Channel.WEB: settings.web_session_hours, Channel.MOBILE: settings.mobile_session_hours,
            Channel.DASHBOARD: settings.dashboard_session_hours}[channel]


def _sites(session: Session, user_id: str) -> frozenset[str]:
    rows = session.execute(select(UserSite.site_id).where(UserSite.user_id == user_id)).scalars()
    return frozenset(rows)


def login(session: Session, settings: Settings, signer: GrantSigner, login_name: str, password: str,
          channel: Channel, device_id: str | None = None, app_version: str | None = None) -> LoginResult:
    now = utcnow()
    user = session.execute(select(User).where(User.login == login_name)).scalar_one_or_none()
    if user is not None and user.locked_until and user.locked_until > now:
        audit(session, user.id, "LOGIN_BLOQUEADO", None)
        session.commit()  # registra a tentativa mesmo com a falha
        raise AuthFailed("conta temporariamente bloqueada")
    if not verify_password(user.password_hash if user else None, password) or user is None or not user.active:
        if user is not None:
            user.failed_attempts += 1
            if user.failed_attempts >= settings.login_max_attempts:
                user.locked_until = now + timedelta(minutes=settings.login_lock_minutes)
                user.failed_attempts = 0
            audit(session, user.id, "LOGIN_FALHA", None)
            session.commit()  # contador de tentativas persiste apesar do erro
        raise AuthFailed("usuário ou senha inválidos")
    user.failed_attempts = 0
    role = Role(user.role)
    if channel == Channel.MOBILE:
        if not device_id:
            raise Forbidden("DISPOSITIVO_OBRIGATORIO", "login mobile exige dispositivo provisionado")
        device = session.get(Device, device_id)
        if device is None or device.user_id != user.id or device.revoked:
            audit(session, user.id, "DISPOSITIVO_NEGADO", None)
            session.commit()
            raise Forbidden("DISPOSITIVO_NAO_PROVISIONADO", "dispositivo não provisionado para o usuário")
        device.last_contact_at, device.app_version = now, app_version
    token = new_token()
    expires = now + timedelta(hours=_hours(settings, channel))
    record = AuthSession(id=new_id(), token_hash=token_digest(token), user_id=user.id, channel=channel.value,
                         device_id=device_id if channel == Channel.MOBILE else None,
                         csrf_token=new_token(), created_at=now, expires_at=expires)
    session.add(record)
    actor = Actor(user.id, user.login, user.display_name, role, _sites(session, user.id), channel,
                  record.id, record.device_id, record.csrf_token)
    audit(session, user.id, f"LOGIN_{channel.value}", actor)
    grant = grant_exp = None
    if channel == Channel.MOBILE and device_id:
        grant_exp_dt = now + timedelta(hours=settings.offline_grant_hours)
        row = OfflineGrant(id=new_id(), user_id=user.id, device_id=device_id, issued_at=now,
                           expires_at=grant_exp_dt)
        session.add(row)
        grant_exp = grant_exp_dt.isoformat()
        grant = signer.sign({"gid": row.id, "sub": user.id, "dev": device_id, "role": role.value,
                             "sites": sorted(actor.site_ids), "iat": now.isoformat(), "exp": grant_exp})
    return LoginResult(token, actor, expires.isoformat(), grant, grant_exp)


def resolve(session: Session, token: str | None, channels: tuple[Channel, ...]) -> Actor:
    if not token:
        raise AuthFailed("sessão ausente")
    record = session.execute(
        select(AuthSession).where(AuthSession.token_hash == token_digest(token))).scalar_one_or_none()
    now = utcnow()
    if record is None or record.revoked_at is not None or record.expires_at <= now:
        raise AuthFailed("sessão inválida ou expirada")
    if Channel(record.channel) not in channels:
        raise Forbidden("CANAL_NAO_PERMITIDO", "credencial não autorizada para este recurso")
    user = session.get(User, record.user_id)
    if user is None or not user.active:
        raise AuthFailed("usuário inativo")
    if record.device_id:
        device = session.get(Device, record.device_id)
        if device is None or device.revoked:
            raise AuthFailed("dispositivo revogado")
        device.last_contact_at = now
    return Actor(user.id, user.login, user.display_name, Role(user.role), _sites(session, user.id),
                 Channel(record.channel), record.id, record.device_id, record.csrf_token)


def logout(session: Session, actor: Actor) -> None:
    record = session.get(AuthSession, actor.session_id)
    if record is not None and record.revoked_at is None:
        record.revoked_at = utcnow()
        audit(session, actor.user_id, "LOGOUT", actor)


def revoke_device(session: Session, admin: Actor, device_id: str, reason: str) -> None:
    admin.require_role(Role.ADMIN)
    device = session.get(Device, device_id)
    if device is None:
        return
    device.revoked = True
    now = utcnow()
    for rec in session.execute(select(AuthSession).where(AuthSession.device_id == device_id)).scalars():
        rec.revoked_at = rec.revoked_at or now
    for grant in session.execute(select(OfflineGrant).where(OfflineGrant.device_id == device_id)).scalars():
        grant.revoked = True
    audit(session, device_id, "DISPOSITIVO_REVOGADO", admin, reason=reason)
