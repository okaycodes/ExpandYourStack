from alembic import command
from alembic.config import Config
from sqlalchemy import Engine

from app.core.database import PROJECT_ROOT


def upgrade_database(engine: Engine) -> None:
    config = Config(str(PROJECT_ROOT / "alembic.ini"))
    with engine.begin() as connection:
        config.attributes["connection"] = connection
        command.upgrade(config, "head")
