from pathlib import Path

from fastapi import Request
from sqlalchemy import Engine, URL, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATABASE_PATH = PROJECT_ROOT / "instance" / "app.db"


def create_database_engine(database_path: Path = DEFAULT_DATABASE_PATH) -> Engine:
    resolved_path = database_path.resolve()
    resolved_path.parent.mkdir(parents=True, exist_ok=True)
    database_url = URL.create("sqlite", database=str(resolved_path))
    return create_engine(
        database_url,
        connect_args={"check_same_thread": False},
    )


def get_database_readiness(request: Request) -> bool:
    engine: Engine = request.app.state.database_engine
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except SQLAlchemyError:
        return False
