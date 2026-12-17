from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text


def configuration(tmp_path):
    backend = Path(__file__).resolve().parents[1]
    config = Config(str(backend / "alembic.ini"))
    url = f"sqlite:///{tmp_path / 'tracker.db'}"
    config.set_main_option("sqlalchemy.url", url)
    return config, create_engine(url)


def test_upgrade_existing_unversioned_database_preserves_records(tmp_path):
    config, engine = configuration(tmp_path)
    command.upgrade(config, "0001_baseline")
    with engine.begin() as conn:
        conn.execute(text("DROP TABLE alembic_version"))
        conn.execute(text("INSERT INTO companies(id, name) VALUES (9, 'Saved Company')"))
        conn.execute(text("INSERT INTO applications(id, company_id, title, currency, status) VALUES (7, 9, 'Intern', 'RUB', 'applied')"))
        conn.execute(text("INSERT INTO interviews(id, application_id, scheduled_at, stage, outcome) VALUES (3, 7, '2027-01-20', 'hr', 'planned')"))
        conn.execute(text("INSERT INTO status_history(id, application_id, old_status, new_status, comment) VALUES (5, 7, 'saved', 'applied', 'Original data')"))
    command.upgrade(config, "head")
    command.upgrade(config, "head")
    with engine.connect() as conn:
        assert conn.execute(text("SELECT id, company_id, title, status, priority, is_favorite FROM applications")).one() == (7, 9, "Intern", "applied", "medium", 0)
        assert conn.execute(text("SELECT name FROM companies")).scalar_one() == "Saved Company"
        assert conn.execute(text("SELECT application_id FROM interviews")).scalar_one() == 7
        assert conn.execute(text("SELECT comment FROM status_history")).scalar_one() == "Original data"
        assert conn.execute(text("SELECT version_num FROM alembic_version")).scalar_one() == "0002_preferences"
    engine.dispose()


def test_upgrade_fresh_database(tmp_path):
    config, engine = configuration(tmp_path)
    command.upgrade(config, "head")
    assert {"companies", "applications", "interviews", "status_history", "alembic_version"} <= set(inspect(engine).get_table_names())
    assert {"priority", "is_favorite"} <= {c["name"] for c in inspect(engine).get_columns("applications")}
    engine.dispose()
