import pytest
from fastapi.testclient import TestClient

from app.config import get_settings

import os

os.environ.setdefault("UPLOAD_DIR", "tests/tmp/uploads")

from app.main import create_app


@pytest.fixture(autouse=True)
def clear_settings_cache():
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture
def client():
    app = create_app(enable_lifespan=False)
    return TestClient(app)
