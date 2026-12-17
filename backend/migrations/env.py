from alembic import context
from sqlalchemy import engine_from_config, pool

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
    engine = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.", poolclass=pool.NullPool
    )
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()


if context.is_offline_mode():
    raise RuntimeError("Эти миграции требуют подключения к существующей SQLite.")
else:
    run_migrations_online()
