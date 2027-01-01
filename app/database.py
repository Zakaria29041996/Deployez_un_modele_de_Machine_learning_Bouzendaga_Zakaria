from collections.abc import Generator
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings


class Base(DeclarativeBase):
    pass


engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def initialize_database() -> None:
    """Initialise le schéma depuis le SQL versionné dans sql/01_create_tables.sql."""
    sql_path = Path(__file__).resolve().parents[1] / "sql" / "01_create_tables.sql"
    sql_script = sql_path.read_text(encoding="utf-8")

    with engine.begin() as connection:
        for statement in sql_script.split(";"):
            statement = statement.strip()
            if statement:
                connection.execute(text(statement))


def get_db() -> Generator[Session, None, None]:
    with SessionLocal() as session:
        yield session
