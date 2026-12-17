"""Baseline for the original v1.1 database (created with create_all)."""
from alembic import op
import sqlalchemy as sa

revision = "0001_baseline"
down_revision = None
branch_labels = None
depends_on = None

EXPECTED = {
    "companies": {"id", "name", "website", "industry", "description", "created_at"},
    "applications": {"id", "company_id", "title", "description", "location", "job_url",
                     "employment_type", "salary_min", "salary_max", "currency",
                     "status", "applied_at", "deadline", "created_at"},
    "interviews": {"id", "application_id", "scheduled_at", "stage", "outcome",
                   "meeting_link", "notes", "created_at"},
    "status_history": {"id", "application_id", "old_status", "new_status", "changed_at", "comment"},
}


def upgrade():
    inspector = sa.inspect(op.get_bind())
    existing = set(inspector.get_table_names()) & set(EXPECTED)
    if existing:
        if existing != set(EXPECTED):
            raise RuntimeError("Неполная схема исходной базы; восстановите резервную копию.")
        for table, expected in EXPECTED.items():
            present = {col["name"] for col in inspector.get_columns(table)}
            if not expected <= present:
                raise RuntimeError(f"Неожиданная схема таблицы {table}.")
        return

    op.create_table(
        "companies",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String(150), nullable=False, unique=True),
        sa.Column("website", sa.String(255)), sa.Column("industry", sa.String(100)),
        sa.Column("description", sa.Text),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_companies_id", "companies", ["id"])
    op.create_table(
        "applications",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("company_id", sa.Integer, sa.ForeignKey("companies.id"), nullable=False),
        sa.Column("title", sa.String(150), nullable=False),
        sa.Column("description", sa.Text), sa.Column("location", sa.String(150)),
        sa.Column("job_url", sa.String(500)), sa.Column("employment_type", sa.String(50)),
        sa.Column("salary_min", sa.Integer), sa.Column("salary_max", sa.Integer),
        sa.Column("currency", sa.String(3), nullable=False),
        sa.Column("status", sa.String(12), nullable=False),
        sa.Column("applied_at", sa.DateTime(timezone=True)),
        sa.Column("deadline", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_applications_id", "applications", ["id"])
    op.create_table(
        "interviews",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("application_id", sa.Integer, sa.ForeignKey("applications.id"), nullable=False),
        sa.Column("scheduled_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("stage", sa.String(9), nullable=False),
        sa.Column("outcome", sa.String(9), nullable=False),
        sa.Column("meeting_link", sa.String(500)), sa.Column("notes", sa.Text),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_interviews_id", "interviews", ["id"])
    op.create_table(
        "status_history",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("application_id", sa.Integer, sa.ForeignKey("applications.id"), nullable=False),
        sa.Column("old_status", sa.String(12)),
        sa.Column("new_status", sa.String(12), nullable=False),
        sa.Column("changed_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("comment", sa.Text),
    )
    op.create_index("ix_status_history_id", "status_history", ["id"])


def downgrade():
    raise RuntimeError("Baseline содержит пользовательские данные. Используйте резервную копию.")
