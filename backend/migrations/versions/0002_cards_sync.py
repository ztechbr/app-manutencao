"""Cartões, evidências, eventos, inbox, conflitos, quarentena, auditoria e jobs OCR web.

Revision ID: 0002
Revises: 0001
"""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"

ID = sa.String(36)
NOW = sa.DateTime()


def upgrade() -> None:
    op.create_table(
        "cards", sa.Column("id", ID, primary_key=True),
        sa.Column("site_id", ID, sa.ForeignKey("sites.id"), nullable=False),
        sa.Column("card_type", sa.String(20), nullable=False), sa.Column("serial", sa.String(40), nullable=False),
        sa.Column("serie", sa.String(20), nullable=False), sa.Column("model", sa.String(40), nullable=False),
        sa.Column("prototype", sa.Boolean(), nullable=False), sa.Column("doc_state", sa.String(30), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False), sa.Column("opened_at", NOW, nullable=False),
        sa.Column("opened_at_raw", sa.String(40), nullable=False),
        sa.Column("tag_code", sa.String(60), nullable=False), sa.Column("tag_level", sa.String(20), nullable=True),
        sa.Column("tag_id", ID, nullable=True), sa.Column("department_label", sa.Unicode(160), nullable=True),
        sa.Column("snapshot", sa.Text(), nullable=False), sa.Column("pending_fields", sa.Text(), nullable=False),
        sa.Column("created_by", ID, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("source_channel", sa.String(20), nullable=False),
        sa.Column("clock_flag", sa.Boolean(), nullable=False),
        sa.Column("baixa_confirmada_em", NOW, nullable=True),
        sa.Column("seq", sa.BigInteger(), nullable=False, index=True),
        sa.UniqueConstraint("site_id", "card_type", "serie", "serial", name="uq_card_scope"))
    op.create_index("ix_cards_state", "cards", ["doc_state"])
    op.create_index("ix_cards_tag", "cards", ["site_id", "tag_code"])
    op.create_table(
        "unlocks", sa.Column("card_id", ID, sa.ForeignKey("cards.id"), primary_key=True),
        sa.Column("occurred_at", NOW, nullable=False, index=True),
        sa.Column("occurred_at_raw", sa.String(40), nullable=False), sa.Column("snapshot", sa.Text(), nullable=False),
        sa.Column("recorded_by", ID, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("received_at", NOW, nullable=False))
    op.create_table(
        "os_references", sa.Column("card_id", ID, sa.ForeignKey("cards.id"), primary_key=True),
        sa.Column("site_id", ID, sa.ForeignKey("sites.id"), nullable=False),
        sa.Column("numero", sa.String(40), nullable=False), sa.Column("mode", sa.String(30), nullable=False),
        sa.UniqueConstraint("site_id", "numero", name="uq_os_scope"))
    op.create_table(
        "evidences", sa.Column("id", ID, primary_key=True),
        sa.Column("card_id", ID, sa.ForeignKey("cards.id"), nullable=False),
        sa.Column("phase", sa.String(10), nullable=False), sa.Column("mime", sa.String(40), nullable=False),
        sa.Column("size", sa.Integer(), nullable=False), sa.Column("sha256", sa.String(64), nullable=False),
        sa.Column("storage_key", sa.String(80), nullable=False), sa.Column("key_version", sa.Integer(), nullable=False),
        sa.Column("origin", sa.String(20), nullable=False), sa.Column("state", sa.String(30), nullable=False),
        sa.Column("uploaded_by", ID, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("received_at", NOW, nullable=False))
    op.create_index("ix_evidence_card_phase", "evidences", ["card_id", "phase"])
    op.create_table(
        "card_events", sa.Column("id", ID, primary_key=True), sa.Column("card_id", ID, nullable=False),
        sa.Column("type", sa.String(30), nullable=False), sa.Column("base_version", sa.Integer(), nullable=False),
        sa.Column("result_version", sa.Integer(), nullable=False),
        sa.Column("occurred_at_raw", sa.String(40), nullable=False), sa.Column("received_at", NOW, nullable=False),
        sa.Column("actor_id", ID, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("device_id", ID, nullable=True), sa.Column("channel", sa.String(20), nullable=False),
        sa.Column("payload", sa.Text(), nullable=False), sa.Column("content_hash", sa.String(64), nullable=False),
        sa.Column("seq", sa.BigInteger(), nullable=False, index=True))
    op.create_index("ix_events_card_version", "card_events", ["card_id", "result_version"])
    op.create_table(
        "inbox", sa.Column("event_id", ID, primary_key=True), sa.Column("content_hash", sa.String(64), nullable=False),
        sa.Column("actor_id", ID, nullable=False), sa.Column("result", sa.Text(), nullable=False),
        sa.Column("received_at", NOW, nullable=False))
    op.create_table(
        "conflicts", sa.Column("id", ID, primary_key=True), sa.Column("card_id", ID, nullable=False, index=True),
        sa.Column("event_id", ID, nullable=False), sa.Column("reason", sa.String(40), nullable=False),
        sa.Column("server_version", sa.Integer(), nullable=True),
        sa.Column("client_base_version", sa.Integer(), nullable=False),
        sa.Column("client_envelope", sa.Text(), nullable=False), sa.Column("actor_id", ID, nullable=False),
        sa.Column("status", sa.String(20), nullable=False), sa.Column("decision", sa.String(30), nullable=True),
        sa.Column("decision_reason", sa.Unicode(500), nullable=True), sa.Column("decided_by", ID, nullable=True),
        sa.Column("created_at", NOW, nullable=False), sa.Column("decided_at", NOW, nullable=True))
    op.create_table(
        "quarantine", sa.Column("event_id", ID, primary_key=True), sa.Column("reason", sa.String(40), nullable=False),
        sa.Column("envelope", sa.Text(), nullable=False), sa.Column("actor_id", ID, nullable=False),
        sa.Column("device_id", ID, nullable=True), sa.Column("status", sa.String(20), nullable=False),
        sa.Column("received_at", NOW, nullable=False))
    op.create_table(
        "audit_events",
        sa.Column("id", sa.BigInteger().with_variant(sa.Integer(), "sqlite"), primary_key=True, autoincrement=True),
        sa.Column("resource_id", ID, nullable=False, index=True), sa.Column("actor_id", ID, nullable=True),
        sa.Column("device_id", ID, nullable=True), sa.Column("action", sa.String(40), nullable=False),
        sa.Column("before", sa.Text(), nullable=True), sa.Column("after", sa.Text(), nullable=True),
        sa.Column("reason", sa.Unicode(500), nullable=True), sa.Column("event_at", sa.String(40), nullable=True),
        sa.Column("received_at", NOW, nullable=False))
    op.create_table(
        "recognition_jobs", sa.Column("id", ID, primary_key=True),
        sa.Column("owner_id", ID, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("idempotency_key", sa.String(64), nullable=False),
        sa.Column("upload_key", sa.String(80), nullable=False), sa.Column("sha256", sa.String(64), nullable=False),
        sa.Column("mime", sa.String(40), nullable=False), sa.Column("status", sa.String(20), nullable=False),
        sa.Column("model_version", sa.String(80), nullable=True), sa.Column("result", sa.Text(), nullable=True),
        sa.Column("error", sa.String(80), nullable=True), sa.Column("created_at", NOW, nullable=False),
        sa.Column("started_at", NOW, nullable=True), sa.Column("finished_at", NOW, nullable=True),
        sa.Column("expires_at", NOW, nullable=False),
        sa.UniqueConstraint("owner_id", "idempotency_key", name="uq_job_owner_key"))
    op.create_index("ix_jobs_status", "recognition_jobs", ["status"])


def downgrade() -> None:
    raise RuntimeError("downgrade destrutivo proibido; usar roll-forward")
