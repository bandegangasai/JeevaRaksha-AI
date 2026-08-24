"""
Pytest Configuration & Fixtures for JeevaRaksha AI.
"""

import pytest
from fastapi.testclient import TestClient
from backend.app.database import engine, Base, SessionLocal
from backend.app.seed_data import seed_database
from backend.app.main import app


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    """Initializes schema and seed data for test session."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield
