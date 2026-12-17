from alembic import context
from sqlalchemy import create_engine, pool

from app.core.config import settings
from app.database.base import Base
import app.models  # Register all ORM models.

config = context.config
target_metadata = Base.metadata


def run_migrations_online():
    supplied = config.attributes.get("connection")
    if supplied is not None:
        context.configure(connection=supplied, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()
        return
    url = config.get_main_option("sqlalchemy.url") or settings.database_url
    engine = create_engine(url, poolclass=pool.NullPool)
    try:
        with engine.connect() as connection:
            context.configure(connection=connection, target_metadata=target_metadata)
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


if context.is_offline_mode():
    raise RuntimeError("Эти миграции требуют подключения к существующей SQLite.")
else:
    run_migrations_online()
