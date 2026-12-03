"""Identidade, dispositivos, sessões e cadastros versionados.

Revision ID: 0001
Revises:
"""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None

ID = sa.String(36)


def _seq() -> sa.Column:  # type: ignore[type-arg]
    return sa.Column("seq", sa.BigInteger(), nullable=False, index=True)


def upgrade() -> None:
    op.create_table("sites", sa.Column("id", ID, primary_key=True),
                    sa.Column("code", sa.String(40), nullable=False, unique=True),
                    sa.Column("name", sa.Unicode(120), nullable=False))
    op.create_table("users", sa.Column("id", ID, primary_key=True),
                    sa.Column("login", sa.String(60), nullable=False, unique=True),
                    sa.Column("display_name", sa.Unicode(120), nullable=False),
                    sa.Column("password_hash", sa.String(200), nullable=False),
                    sa.Column("role", sa.String(20), nullable=False),
                    sa.Column("active", sa.Boolean(), nullable=False),
                    sa.Column("failed_attempts", sa.Integer(), nullable=False),
                    sa.Column("locked_until", sa.DateTime(), nullable=True),
                    sa.Column("created_at", sa.DateTime(), nullable=False))
    op.create_table("user_sites", sa.Column("user_id", ID, sa.ForeignKey("users.id"), primary_key=True),
                    sa.Column("site_id", ID, sa.ForeignKey("sites.id"), primary_key=True))
    op.create_table("devices", sa.Column("id", ID, primary_key=True),
                    sa.Column("user_id", ID, sa.ForeignKey("users.id"), nullable=False),
                    sa.Column("platform", sa.String(20), nullable=False),
                    sa.Column("app_version", sa.String(40), nullable=True),
                    sa.Column("revoked", sa.Boolean(), nullable=False),
                    sa.Column("last_contact_at", sa.DateTime(), nullable=True))
    op.create_table("auth_sessions", sa.Column("id", ID, primary_key=True),
                    sa.Column("token_hash", sa.String(64), nullable=False, unique=True),
                    sa.Column("user_id", ID, sa.ForeignKey("users.id"), nullable=False),
                    sa.Column("channel", sa.String(20), nullable=False),
                    sa.Column("device_id", ID, sa.ForeignKey("devices.id"), nullable=True),
                    sa.Column("csrf_token", sa.String(64), nullable=False),
                    sa.Column("created_at", sa.DateTime(), nullable=False),
                    sa.Column("expires_at", sa.DateTime(), nullable=False),
                    sa.Column("revoked_at", sa.DateTime(), nullable=True))
    op.create_table("offline_grants", sa.Column("id", ID, primary_key=True),
                    sa.Column("user_id", ID, sa.ForeignKey("users.id"), nullable=False),
                    sa.Column("device_id", ID, sa.ForeignKey("devices.id"), nullable=False),
                    sa.Column("issued_at", sa.DateTime(), nullable=False),
                    sa.Column("expires_at", sa.DateTime(), nullable=False),
                    sa.Column("revoked", sa.Boolean(), nullable=False))
    op.create_table("counters", sa.Column("name", sa.String(40), primary_key=True),
                    sa.Column("value", sa.BigInteger(), nullable=False))
    op.create_table("cost_centers", sa.Column("id", ID, primary_key=True),
                    sa.Column("site_id", ID, sa.ForeignKey("sites.id"), nullable=False),
                    sa.Column("code", sa.String(40), nullable=False),
                    sa.Column("description", sa.Unicode(160), nullable=False),
                    sa.Column("status", sa.String(20), nullable=False),
                    sa.Column("version", sa.Integer(), nullable=False), _seq(),
                    sa.UniqueConstraint("site_id", "code"))
    op.create_table("departments", sa.Column("id", ID, primary_key=True),
                    sa.Column("site_id", ID, sa.ForeignKey("sites.id"), nullable=False),
                    sa.Column("code", sa.String(40), nullable=False),
                    sa.Column("name", sa.Unicode(160), nullable=False),
                    sa.Column("cost_center_id", ID, sa.ForeignKey("cost_centers.id"), nullable=True),
                    sa.Column("status", sa.String(20), nullable=False),
                    sa.Column("version", sa.Integer(), nullable=False), _seq(),
                    sa.UniqueConstraint("site_id", "code"))
    op.create_table("people", sa.Column("id", ID, primary_key=True),
                    sa.Column("site_id", ID, sa.ForeignKey("sites.id"), nullable=False),
                    sa.Column("external_code", sa.String(40), nullable=True),
                    sa.Column("matricula", sa.String(4), nullable=True),
                    sa.Column("name", sa.Unicode(160), nullable=False),
                    sa.Column("name_search", sa.Unicode(160), nullable=False),
                    sa.Column("roles", sa.String(80), nullable=False),
                    sa.Column("department_id", ID, sa.ForeignKey("departments.id"), nullable=True),
                    sa.Column("status", sa.String(20), nullable=False),
                    sa.Column("version", sa.Integer(), nullable=False), _seq())
    op.create_index("ix_people_site_matricula", "people", ["site_id", "matricula"])
    op.create_index("ix_people_site_name", "people", ["site_id", "name_search"])
    op.create_table("tag_targets", sa.Column("id", ID, primary_key=True),
                    sa.Column("site_id", ID, sa.ForeignKey("sites.id"), nullable=False),
                    sa.Column("tag", sa.String(60), nullable=False),
                    sa.Column("tag_search", sa.String(60), nullable=False),
                    sa.Column("level", sa.String(20), nullable=True),
                    sa.Column("parent_id", ID, sa.ForeignKey("tag_targets.id"), nullable=True, index=True),
                    sa.Column("description", sa.Unicode(200), nullable=False),
                    sa.Column("status", sa.String(20), nullable=False),
                    sa.Column("version", sa.Integer(), nullable=False), _seq(),
                    sa.UniqueConstraint("site_id", "tag_search"))
    op.create_index("ix_tag_site_level", "tag_targets", ["site_id", "level"])
    op.create_table("proposals", sa.Column("id", ID, primary_key=True),
                    sa.Column("site_id", ID, sa.ForeignKey("sites.id"), nullable=False),
                    sa.Column("kind", sa.String(20), nullable=False),
                    sa.Column("value", sa.Unicode(200), nullable=False),
                    sa.Column("details", sa.Text(), nullable=True),
                    sa.Column("created_by", ID, sa.ForeignKey("users.id"), nullable=False),
                    sa.Column("created_at", sa.DateTime(), nullable=False),
                    sa.Column("status", sa.String(20), nullable=False),
                    sa.Column("official_id", ID, nullable=True),
                    sa.Column("decision_reason", sa.Unicode(500), nullable=True),
                    sa.Column("decided_by", ID, sa.ForeignKey("users.id"), nullable=True),
                    sa.Column("decided_at", sa.DateTime(), nullable=True), _seq())


def downgrade() -> None:
    raise RuntimeError("downgrade destrutivo proibido; usar roll-forward")
