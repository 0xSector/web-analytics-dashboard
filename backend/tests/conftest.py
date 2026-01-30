import sys
import os
import pytest
import sqlite3
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Override DB path for tests
import config
config.DB_PATH = Path(__file__).parent / "test_analytics.db"


@pytest.fixture(autouse=True)
def clean_db():
    """Create a fresh test database for each test."""
    db_path = config.DB_PATH
    if db_path.exists():
        db_path.unlink()
    from database.db import init_db
    init_db()
    yield
    if db_path.exists():
        db_path.unlink()


@pytest.fixture
def app():
    from app import app
    return app
