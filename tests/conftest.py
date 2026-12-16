"""
pytest configuration and shared fixtures.
All tests use an in-memory SQLite database and mocked Ollama.
No live Ollama or CIA credentials required.
"""

import sys
import os
import pytest
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.models import Base
from database.database import get_db

# ------------------------------------------------------------------ #
#  In-memory test database
# ------------------------------------------------------------------ #
TEST_DB_URL = "sqlite://"  # pure in-memory

test_engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="function")
def db_session():
    """Create fresh tables for each test, yield session, then drop."""
    Base.metadata.create_all(bind=test_engine)
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def test_client(db_session):
    """FastAPI TestClient with the in-memory database injected."""
    from backend.app import app

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture
def mock_ollama_online():
    """Patch OllamaClient to simulate an online server."""
    with patch("ai_engine.ollama_client.OllamaClient.is_running", return_value=True), \
         patch("ai_engine.ollama_client.OllamaClient.list_model_names",
               return_value=["llama3:latest", "mistral:latest"]), \
         patch("ai_engine.ollama_client.OllamaClient.chat", return_value={
             "content": "This is a mocked AI response.",
             "model": "llama3",
             "done": True,
             "error": None,
             "usage": {"prompt_tokens": 10, "completion_tokens": 20},
         }):
        yield


@pytest.fixture
def mock_ollama_offline():
    """Patch OllamaClient to simulate an offline server."""
    with patch("ai_engine.ollama_client.OllamaClient.is_running", return_value=False):
        yield
