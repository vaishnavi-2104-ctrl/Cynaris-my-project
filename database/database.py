"""
Database engine setup, session factory, and initialization.
"""

import logging
from pathlib import Path
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from config import settings
from .models import Base, UserSettings

logger = logging.getLogger(__name__)

# Resolve absolute path for SQLite
_db_path = Path(settings.database_path).resolve()
_db_path.parent.mkdir(parents=True, exist_ok=True)

DATABASE_URL = f"sqlite:///{_db_path}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
    echo=settings.debug,
)

# Enable WAL mode for better concurrent access
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_conn, connection_record):
    cursor = dbapi_conn.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """FastAPI dependency: yields a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


DEFAULT_SETTINGS = [
    ("system_prompt",
     "You are a helpful, intelligent, professional local AI assistant. "
     "Your responsibilities include answering technical questions, explaining programming concepts, "
     "helping with Python development, supporting AI and ML learning, assisting with project development, "
     "providing career guidance, and helping with problem-solving. "
     "Give clear and structured answers, explain complex concepts simply, "
     "remember relevant conversation information, avoid inventing facts, "
     "and clearly communicate any errors.",
     "Default system prompt for the AI assistant"),
    ("default_model", "llama3", "Default Ollama model to use"),
    ("max_history_messages", "20", "Maximum messages to include in context window"),
    ("temperature", "0.7", "Model temperature (0.0-1.0)"),
    ("theme", "dark", "UI theme: dark or light"),
]


def init_db() -> None:
    """Create all tables and seed default settings."""
    logger.info("Initializing database at %s", _db_path)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        for key, value, description in DEFAULT_SETTINGS:
            existing = db.query(UserSettings).filter_by(setting_key=key).first()
            if not existing:
                db.add(UserSettings(setting_key=key, setting_value=value, description=description))
        db.commit()
        logger.info("Database initialized successfully.")
    except Exception as exc:
        db.rollback()
        logger.error("Database initialization error: %s", exc)
        raise
    finally:
        db.close()
