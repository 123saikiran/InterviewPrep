import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
DEFAULT_DB_PATH = DATA_DIR / "subscriptions.db"


def _database_url() -> str:
    url = os.environ.get("SUBSCRIPTION_AUDIT_DB_URL")
    if url:
        return url
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{DEFAULT_DB_PATH}"


engine = create_engine(
    _database_url(),
    connect_args={"check_same_thread": False} if "sqlite" in _database_url() else {},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def init_db() -> None:
    from . import models  # noqa: F401 (ensure models are registered)

    Base.metadata.create_all(bind=engine)


def get_session() -> Session:
    return SessionLocal()
