"""Test 6: Config & CORS ayarları."""
import pytest
from pydantic import ValidationError

from app.config import Settings


def test_cors_origins_default():
    """CORS_ORIGINS default olarak localhost içermeli."""
    s = Settings()
    assert "http://localhost:3000" in s.CORS_ORIGINS
    assert "http://localhost" in s.CORS_ORIGINS


def test_config_has_all_required_fields():
    """Tüm beklenen alanlar mevcut olmalı."""
    s = Settings()
    assert s.APP_NAME == "DocMind AI"
    assert s.APP_VERSION == "0.1.0"
    assert s.DATABASE_URL.startswith("postgresql://")
    assert s.OLLAMA_BASE_URL.startswith("http")
    assert s.OLLAMA_EMBEDDING_MODEL == "nomic-embed-text"
    assert s.OLLAMA_CHAT_MODEL == "llama3.2"
    assert s.MAX_UPLOAD_SIZE == 50 * 1024 * 1024
    assert s.CHUNK_SIZE == 1000
    assert s.CHUNK_OVERLAP == 200
    assert s.TOP_K_RETRIEVAL == 5


def test_cors_origins_is_list():
    """CORS_ORIGINS list tipinde olmalı (FastAPI CORSMiddleware için)."""
    s = Settings()
    assert isinstance(s.CORS_ORIGINS, list)
    assert all(isinstance(o, str) for o in s.CORS_ORIGINS)
