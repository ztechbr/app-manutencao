"""Gestão de usuários e senhas pela administração web (ADR-028).

Só o perfil ADMIN, pelo canal WEB, dentro das próprias unidades. Senha nunca é exibida nem auditada; só o
hash Argon2id é gravado. Não há exclusão: desativar preserva auditoria, cartões e dispositivos.
"""

import re
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from maximolock.domain.enums import Channel, Role
from maximolock.domain.errors import ConflictDetected, Forbidden, NotFound, ValidationFailed
from maximolock.infra.db import utcnow
from maximolock.infra.models_catalog import AuthSession, OfflineGrant, Site, User, UserSite
from maximolock.infra.security import hash_password
from maximolock.services.common import Actor, audit, new_id

LOGIN_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{2,59}$")
PASSWORD_MIN, PASSWORD_MAX = 10, 128


def _require_admin(admin: Actor) -> None:
    admin.require_role(Role.ADMIN)
    if admin.channel != Channel.WEB:
        raise Forbidden("CANAL_NAO_PERMITIDO", "gestão de usuários somente pela web")


def _sites_of(session: Session, user_id: str) -> set[str]:
    return set(session.execute(select(UserSite.site_id).where(UserSite.user_id == user_id)).scalars())


def check_password(password: str, login: str) -> None:
    """Política mínima: 10 a 128 caracteres, letras e números, sem conter o login."""
    if not PASSWORD_MIN <= len(password) <= PASSWORD_MAX:
        raise ValidationFailed("SENHA_FRACA", f"a senha deve ter de {PASSWORD_MIN} a {PASSWORD_MAX} caracteres",
                               ["password"])
    if not (re.search(r"[A-Za-z]", password) and re.search(r"\d", password)):
        raise ValidationFailed("SENHA_FRACA", "a senha deve conter letras e números", ["password"])
    if login and login.lower() in password.lower():
        raise ValidationFailed("SENHA_FRACA", "a senha não pode conter o login", ["password"])


def _check_sites(session: Session, admin: Actor, site_ids: list[str]) -> set[str]:
    chosen = {s for s in site_ids if s}
    if not chosen:
        raise ValidationFailed("UNIDADE_OBRIGATORIA", "selecione ao menos uma unidade", ["sites"])
    for site_id in chosen:
        admin.require_site(site_id)
        if session.get(Site, site_id) is None:
            raise ValidationFailed("UNIDADE_INVALIDA", "unidade inexistente", ["sites"])
    return chosen


def _role(value: str) -> Role:
    try:
        return Role(value)
    except ValueError:
        raise ValidationFailed("PERFIL_INVALIDO", "perfil inválido", ["role"]) from None


def _managed(session: Session, admin: Actor, user_id: str) -> User:
    """Usuário existente e totalmente dentro das unidades do administrador."""
    user = session.get(User, user_id)
    if user is None:
        raise NotFound("NAO_ENCONTRADO", "usuário não encontrado")
    if not _sites_of(session, user.id) <= admin.site_ids:
        raise Forbidden("FORA_DO_ESCOPO", "usuário com unidade fora do seu escopo")
    return user


def _active_admins(session: Session) -> int:
    return int(session.execute(select(func.count()).select_from(User)
                               .where(User.role == Role.ADMIN.value, User.active.is_(True))).scalar_one())


def _revoke_access(session: Session, user_id: str, keep_session: str | None) -> None:
    """Encerra sessões e concessões offline; o próprio administrador mantém a sessão atual."""
    now = utcnow()
    for rec in session.execute(select(AuthSession).where(AuthSession.user_id == user_id,
                                                         AuthSession.revoked_at.is_(None))).scalars():
        if rec.id != keep_session:
            rec.revoked_at = now
    for grant in session.execute(select(OfflineGrant).where(OfflineGrant.user_id == user_id)).scalars():
        grant.revoked = True


def _view(user: User, sites: set[str]) -> dict[str, Any]:
    return {"id": user.id, "login": user.login, "displayName": user.display_name, "role": user.role,
            "active": user.active, "sites": sorted(sites),
            "locked": bool(user.locked_until and user.locked_until > utcnow())}


def list_users(session: Session, admin: Actor) -> list[dict[str, Any]]:
    """Usuários cujas unidades estão todas no escopo do administrador (inclui os sem unidade)."""
    _require_admin(admin)
    out = []
    for user in session.execute(select(User).order_by(User.login)).scalars():
        sites = _sites_of(session, user.id)
        if sites <= admin.site_ids:
            out.append(_view(user, sites))
    return out


def list_sites(session: Session, admin: Actor) -> list[dict[str, str]]:
    _require_admin(admin)
    rows = session.execute(select(Site).where(Site.id.in_(sorted(admin.site_ids))).order_by(Site.code)).scalars()
    return [{"id": s.id, "code": s.code, "name": s.name} for s in rows]


def create_user(session: Session, admin: Actor, login: str, display_name: str, role: str,
                site_ids: list[str], password: str) -> dict[str, Any]:
    _require_admin(admin)
    login = login.strip().lower()
    if not LOGIN_RE.match(login):
        raise ValidationFailed("LOGIN_INVALIDO", "login com 3 a 60 caracteres: letras minúsculas, números, . _ -",
                               ["login"])
    name = display_name.strip()
    if not 2 <= len(name) <= 120:
        raise ValidationFailed("NOME_OBRIGATORIO", "nome com 2 a 120 caracteres", ["displayName"])
    user_role = _role(role)
    sites = _check_sites(session, admin, site_ids)
    check_password(password, login)
    if session.execute(select(User.id).where(func.lower(User.login) == login)).first() is not None:
        raise ConflictDetected("LOGIN_EXISTENTE", "login já cadastrado", ["login"])
    user = User(id=new_id(), login=login, display_name=name, password_hash=hash_password(password),
                role=user_role.value, active=True, failed_attempts=0, created_at=utcnow())
    session.add(user)
    session.flush()
    session.add_all([UserSite(user_id=user.id, site_id=s) for s in sorted(sites)])
    view = _view(user, sites)
    audit(session, user.id, "USUARIO_CRIADO", admin, after={k: v for k, v in view.items() if k != "locked"})
    session.flush()
    return view


def update_user(session: Session, admin: Actor, user_id: str, display_name: str, role: str, active: bool,
                site_ids: list[str]) -> dict[str, Any]:
    _require_admin(admin)
    user = _managed(session, admin, user_id)
    old_sites = _sites_of(session, user.id)
    before = _view(user, old_sites)
    name = display_name.strip()
    if not 2 <= len(name) <= 120:
        raise ValidationFailed("NOME_OBRIGATORIO", "nome com 2 a 120 caracteres", ["displayName"])
    new_role = _role(role)
    sites = _check_sites(session, admin, site_ids)
    if user.id == admin.user_id and (not active or new_role != Role.ADMIN):
        raise ValidationFailed("AUTO_BLOQUEIO", "você não pode desativar nem rebaixar o próprio usuário",
                               ["active", "role"])
    was_admin = user.role == Role.ADMIN.value and user.active
    if was_admin and (not active or new_role != Role.ADMIN) and _active_admins(session) <= 1:
        raise ValidationFailed("ULTIMO_ADMIN", "é preciso manter ao menos um administrador ativo", ["role"])
    access_changed = active != user.active or new_role.value != user.role or sites != old_sites
    user.display_name, user.role, user.active = name, new_role.value, active
    for site_id in old_sites - sites:
        row = session.get(UserSite, (user.id, site_id))
        if row is not None:
            session.delete(row)
    session.add_all([UserSite(user_id=user.id, site_id=s) for s in sorted(sites - old_sites)])
    if access_changed:
        _revoke_access(session, user.id, admin.session_id)
    after = _view(user, sites)
    if after != before:
        audit(session, user.id, "USUARIO_ATUALIZADO", admin,
              before={k: v for k, v in before.items() if before[k] != after[k]},
              after={k: v for k, v in after.items() if before[k] != after[k]})
    session.flush()
    return after


def reset_password(session: Session, admin: Actor, user_id: str, password: str) -> None:
    """Define nova senha, desbloqueia a conta e encerra as sessões do usuário (exceto a atual do admin)."""
    _require_admin(admin)
    user = _managed(session, admin, user_id)
    check_password(password, user.login)
    user.password_hash = hash_password(password)
    user.failed_attempts, user.locked_until = 0, None
    _revoke_access(session, user.id, admin.session_id)
    audit(session, user.id, "USUARIO_SENHA_REDEFINIDA", admin)
    session.flush()
