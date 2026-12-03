"""Dados sintéticos de demonstração. Nenhum nome, TAG ou matrícula real."""

import os

from sqlalchemy import select
from sqlalchemy.orm import Session

from maximolock.domain import ranking
from maximolock.domain import tags as tag_rules
from maximolock.infra.db import utcnow
from maximolock.infra.models_catalog import (
    CostCenter,
    Department,
    Device,
    Person,
    Site,
    TagTarget,
    User,
    UserSite,
)
from maximolock.infra.security import hash_password
from maximolock.services.common import next_seq

SITE_A = "5a000000-0000-4000-8000-000000000001"
SITE_B = "5b000000-0000-4000-8000-000000000002"
DEVICE_OP = "d0000000-0000-4000-8000-00000000d001"
USERS = [("u-op", "op.demo", "Operador Demonstração", "OPERADOR", [SITE_A]),
         ("u-op2", "op2.demo", "Segundo Operador", "OPERADOR", [SITE_A]),
         ("u-opb", "op.b", "Operador Unidade B", "OPERADOR", [SITE_B]),
         ("u-cons", "consulta.demo", "Consulta Demonstração", "CONSULTA", [SITE_A]),
         ("u-consb", "consulta.b", "Consulta Unidade B", "CONSULTA", [SITE_B]),
         ("u-admin", "admin.demo", "Administrador Demonstração", "ADMIN", [SITE_A, SITE_B])]
TAGS = [("t-w2", "W2", "Forno 2", None), ("t-w2f01", "W2F01", "Queimador 1", "t-w2"),
        ("t-n3", "N3", "Moagem", None), ("t-n3m03", "N3M03", "Moinho 3", "t-n3"),
        ("t-n3m08", "N3M08", "Moinho 8", "t-n3"), ("t-n3m09", "N3M09", "Moinho 9", "t-n3"),
        ("t-n3m03ls01", "N3M03LS01", "Chave de nível 1", "t-n3m03")]
DEPTS = [("d-mele", "MAN-ELE", "Manutenção Elétrica"), ("d-prod", "PROD", "Produção"),
         ("d-mmec", "MAN-MEC", "Manutenção Mecânica"), ("d-util", "UTIL", "Utilidades")]
PEOPLE = [("p-1", "João Silva", "0047", "d-mele"), ("p-2", "João Silva", "1203", "d-prod"),
          ("p-3", "Joana Silveira", "0048", "d-mmec"), ("p-4", "Carlos Souza", None, "d-util")]


def _uuid(short: str, site: str) -> str:
    """UUID determinístico legível para dados sintéticos."""
    import uuid

    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"maximolock-demo:{site}:{short}"))


def seed(session: Session, password: str | None = None) -> dict[str, str]:
    if session.execute(select(Site.id)).first() is not None:
        return {"status": "já populado"}
    password = password or os.environ.get("MAXIMOLOCK_SEED_PASSWORD")
    if not password or len(password) < 10:
        raise RuntimeError("defina MAXIMOLOCK_SEED_PASSWORD (>=10 caracteres) para o seed sintético")
    session.add_all([Site(id=SITE_A, code="SITE-DEMO", name="Unidade Demonstração"),
                     Site(id=SITE_B, code="SITE-B", name="Unidade B (sintética)")])
    session.flush()
    pw_hash = hash_password(password)
    for uid, login, name, role, sites in USERS:
        session.add(User(id=_uuid(uid, "user"), login=login, display_name=name, password_hash=pw_hash,
                         role=role, active=True, failed_attempts=0, created_at=utcnow()))
        session.flush()
        for site in sites:
            session.add(UserSite(user_id=_uuid(uid, "user"), site_id=site))
    session.add(Device(id=DEVICE_OP, user_id=_uuid("u-op", "user"), platform="ANDROID", revoked=False))
    for site in (SITE_A, SITE_B):
        cc = _uuid("cc-1", site)
        session.add(CostCenter(id=cc, site_id=site, code="CC-100", description="Centro de custo demonstração",
                               status="OFICIAL", seq=next_seq(session)))
        session.flush()
        for did, code, name in DEPTS:
            session.add(Department(id=_uuid(did, site), site_id=site, code=code, name=name, cost_center_id=cc,
                                   status="OFICIAL", seq=next_seq(session)))
        session.flush()
        for tid, code, desc, parent in TAGS:
            shape = tag_rules.classify(code)
            session.add(TagTarget(id=_uuid(tid, site), site_id=site, tag=code, tag_search=shape.key,
                                  level=shape.level.value if shape.level else None,
                                  parent_id=_uuid(parent, site) if parent else None, description=desc,
                                  status="OFICIAL", seq=next_seq(session)))
            session.flush()
        for pid, name, mat, dept in PEOPLE:
            session.add(Person(id=_uuid(pid, site), site_id=site, external_code=f"EXT-{pid}", matricula=mat,
                               name=name, name_search=ranking.norm_text(name), roles="",
                               department_id=_uuid(dept, site), status="OFICIAL", seq=next_seq(session)))
    session.flush()
    return {"status": "ok", "deviceOperador": DEVICE_OP, "siteA": SITE_A, "siteB": SITE_B}


def demo_id(short: str, site: str = SITE_A) -> str:
    return _uuid(short, site)


def user_id(short: str) -> str:
    return _uuid(short, "user")
