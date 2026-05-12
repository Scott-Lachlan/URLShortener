import os
import tempfile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import app.db.models  # noqa: F401 – register models before create_all
from app.db.session import Base, get_db
from app.main import app

AUTH_TOKEN = "test-token"


@pytest.fixture(autouse=True)
def patch_settings(monkeypatch):
    """Patch settings before any fixture/test code runs."""
    from app.core import config, rate_limit
    config.settings.AUTH_TOKEN = AUTH_TOKEN
    config.settings.RATE_LIMIT_REQUESTS = 1000
    rate_limit._limiter.max_requests = 1000
    rate_limit._limiter._store.clear()


@pytest.fixture(scope="function")
def client():
    # Use a named temp file so SQLite can open it across connections
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    db_url = f"sqlite:///{db_path}"

    engine = create_engine(db_url, connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app, raise_server_exceptions=True) as c:
        yield c
    app.dependency_overrides.clear()
    engine.dispose()
    try:
        os.unlink(db_path)
    except OSError:
        pass
