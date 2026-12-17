"""Add priority and favorite without removing existing data."""
from alembic import op
import sqlalchemy as sa

revision = "0002_preferences"
down_revision = "0001_baseline"
branch_labels = None
depends_on = None


def upgrade():
    columns = {col["name"] for col in sa.inspect(op.get_bind()).get_columns("applications")}
    if "priority" not in columns:
        op.add_column("applications", sa.Column("priority", sa.String(6),
                      nullable=False, server_default="medium"))
    if "is_favorite" not in columns:
        op.add_column("applications", sa.Column("is_favorite", sa.Boolean,
                      nullable=False, server_default=sa.false()))


def downgrade():
    # Downgrade intentionally removes only the newly added fields.
    with op.batch_alter_table("applications") as batch:
        batch.drop_column("is_favorite")
        batch.drop_column("priority")
