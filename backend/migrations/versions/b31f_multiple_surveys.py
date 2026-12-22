"""support multiple surveys

Revision ID: b31f_multiple_surveys
Revises: 872e8992d4a2
"""
from alembic import op
import sqlalchemy as sa

revision = "b31f_multiple_surveys"
down_revision = "872e8992d4a2"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("surveys",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime()), sa.Column("updated_at", sa.DateTime()))
    connection = op.get_bind()
    settings = connection.execute(sa.text("SELECT title, description FROM survey_settings ORDER BY id LIMIT 1")).first()
    title, description = settings if settings else ("Post-Use Survey", "")
    survey_id = connection.execute(sa.text(
        "INSERT INTO surveys (title, description, created_at, updated_at) "
        "VALUES (:title, :description, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP) RETURNING id"),
        {"title": title, "description": description}).scalar()
    with op.batch_alter_table("survey_questions") as batch:
        batch.add_column(sa.Column("survey_id", sa.Integer(), nullable=True))
    connection.execute(sa.text("UPDATE survey_questions SET survey_id = :id"), {"id": survey_id})
    with op.batch_alter_table("survey_questions") as batch:
        batch.alter_column("survey_id", nullable=False)
        batch.create_foreign_key("fk_question_survey", "surveys", ["survey_id"], ["id"], ondelete="CASCADE")
        batch.create_index("ix_survey_questions_survey_id", ["survey_id"])
    with op.batch_alter_table("survey_responses") as batch:
        batch.create_unique_constraint("uq_response_user_question", ["user_id", "question_id"])
    op.drop_table("survey_settings")


def downgrade():
    op.create_table("survey_settings", sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("title", sa.String(200), nullable=False), sa.Column("description", sa.Text(), nullable=False),
        sa.Column("updated_at", sa.DateTime()))
    with op.batch_alter_table("survey_responses") as batch:
        batch.drop_constraint("uq_response_user_question", type_="unique")
    with op.batch_alter_table("survey_questions") as batch:
        batch.drop_index("ix_survey_questions_survey_id")
        batch.drop_constraint("fk_question_survey", type_="foreignkey")
        batch.drop_column("survey_id")
    op.drop_table("surveys")
