from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import Engine

from app.core.database import PROJECT_ROOT


def upgrade_database(engine: Engine, skill_catalog_path: Path | None = None) -> None:
    config = Config(str(PROJECT_ROOT / "alembic.ini"))
    if skill_catalog_path is not None:
        config.attributes["skill_catalog_path"] = skill_catalog_path
    with engine.connect() as connection:
        # SQLite table recreation requires foreign keys off outside a transaction.
        connection.exec_driver_sql("PRAGMA foreign_keys=OFF")
        connection.commit()
        try:
            with connection.begin():
                config.attributes["connection"] = connection
                command.upgrade(config, "head")
                violations = connection.exec_driver_sql("PRAGMA foreign_key_check").all()
                if violations:
                    raise RuntimeError(f"Migration left invalid foreign keys: {violations}")
        finally:
            connection.exec_driver_sql("PRAGMA foreign_keys=ON")
            connection.commit()
