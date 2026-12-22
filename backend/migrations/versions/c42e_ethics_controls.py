"""ethics, consent, anonymisation and deletion audit

Revision ID: c42e_ethics_controls
Revises: b31f_multiple_surveys
"""
from alembic import op
import sqlalchemy as sa

revision = "c42e_ethics_controls"
down_revision = "b31f_multiple_surveys"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("participant_identities",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("participant_code", sa.String(20), nullable=False, unique=True),
        sa.Column("created_at", sa.DateTime()))
    op.create_table("consent_records",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("consented_at", sa.DateTime(), nullable=False),
        sa.Column("information_version", sa.String(30), nullable=False))
    op.create_table("data_deletion_audits",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("participant_code", sa.String(20), nullable=False),
        sa.Column("deleted_by_admin_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("chats_deleted", sa.Integer(), nullable=False),
        sa.Column("responses_deleted", sa.Integer(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(), nullable=False))
    connection = op.get_bind()
    students = connection.execute(sa.text("SELECT id FROM users WHERE role='student' ORDER BY id")).fetchall()
    for index, row in enumerate(students, 1):
        connection.execute(sa.text("INSERT INTO participant_identities (user_id, participant_code, created_at) VALUES (:uid, :code, CURRENT_TIMESTAMP)"), {"uid": row[0], "code": f"P{index:02d}"})


def downgrade():
    op.drop_table("data_deletion_audits")
    op.drop_table("consent_records")
    op.drop_table("participant_identities")
