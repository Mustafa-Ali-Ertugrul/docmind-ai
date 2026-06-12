"""Test 4: Chat router — document_ids güncelleme + session_id str dönüşümü.

Orijinal bug: document_ids sadece ilk session oluşturulurken set ediliyordu.
Düzeltme: Her request'te document_ids None değilse güncelleniyor.
Ayrıca: session_id str olarak dönüyor, history listesi doğru parse ediliyor.
"""
import uuid
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


@patch("app.routers.chat.generate_title_sync")
@patch("app.routers.chat.RAGPipelineSync")
@patch("app.routers.chat.Session")
def test_chat_creates_new_session_and_returns_str_id(mock_session_cls, mock_rag_cls, mock_title, client):
    """Yeni session oluşturulduğunda session_id string olarak dönmeli."""
    session_id = str(uuid.uuid4())

    mock_db_session = MagicMock()
    mock_session_cls.return_value = mock_db_session

    mock_rag = MagicMock()
    mock_rag.query.return_value = {
        "message": "Test yanıt",
        "sources": [],
        "processing_time": 0.5,
        "retrieved_chunks": 0,
    }
    mock_rag_cls.return_value = mock_rag
    mock_title.return_value = "Test Sohbet"

    mock_chat_session = MagicMock()
    mock_chat_session.id = uuid.UUID(session_id)
    mock_chat_session.title = None
    mock_chat_session.document_ids = []
    mock_db_session.query.return_value.filter.return_value.first.return_value = None
    mock_db_session.query.return_value.filter.return_value.order_by.return_value.all.return_value = []

    def query_side_effect(*args):
        m = MagicMock()
        m.filter.return_value.first.return_value = None
        m.filter.return_value.order_by.return_value.all.return_value = []
        m.filter.return_value.count.return_value = 0
        return m

    mock_db_session.query.side_effect = query_side_effect

    response = client.post("/api/v1/chat", json={
        "message": "Merhaba",
        "document_ids": [],
    })

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data["session_id"], str)
    assert data["message"] == "Test yanıt"


@patch("app.routers.chat.generate_title_sync")
@patch("app.routers.chat.RAGPipelineSync")
@patch("app.routers.chat.Session")
def test_chat_updates_document_ids_when_provided(mock_session_cls, mock_rag_cls, mock_title, client):
    """Request'te document_ids varsa session.document_ids güncellenmeli."""
    session_uuid = uuid.uuid4()
    doc_id_1 = str(uuid.uuid4())
    doc_id_2 = str(uuid.uuid4())

    mock_db_session = MagicMock()
    mock_session_cls.return_value = mock_db_session

    mock_existing_session = MagicMock()
    mock_existing_session.id = session_uuid
    mock_existing_session.title = "Eski Başlık"
    mock_existing_session.document_ids = []

    mock_db_session.query.return_value.filter.return_value.first.return_value = mock_existing_session
    mock_db_session.query.return_value.filter.return_value.order_by.return_value.all.return_value = []

    mock_rag = MagicMock()
    mock_rag.query.return_value = {
        "message": "Yanıt",
        "sources": [],
        "processing_time": 0.1,
        "retrieved_chunks": 0,
    }
    mock_rag_cls.return_value = mock_rag

    response = client.post("/api/v1/chat", json={
        "message": "Soru",
        "session_id": str(session_uuid),
        "document_ids": [doc_id_1, doc_id_2],
    })

    assert response.status_code == 200
    assert mock_existing_session.document_ids == [doc_id_1, doc_id_2]


@patch("app.routers.chat.generate_title_sync")
@patch("app.routers.chat.RAGPipelineSync")
@patch("app.routers.chat.Session")
def test_chat_preserves_document_ids_when_not_provided(mock_session_cls, mock_rag_cls, mock_title, client):
    """Request'te document_ids yoksa (None) mevcut seçim korunmalı."""
    session_uuid = uuid.uuid4()
    existing_doc_id = str(uuid.uuid4())

    mock_db_session = MagicMock()
    mock_session_cls.return_value = mock_db_session

    mock_existing_session = MagicMock()
    mock_existing_session.id = session_uuid
    mock_existing_session.title = "Başlık"
    mock_existing_session.document_ids = [existing_doc_id]

    mock_db_session.query.return_value.filter.return_value.first.return_value = mock_existing_session
    mock_db_session.query.return_value.filter.return_value.order_by.return_value.all.return_value = []

    mock_rag = MagicMock()
    mock_rag.query.return_value = {
        "message": "Yanıt",
        "sources": [],
        "processing_time": 0.1,
        "retrieved_chunks": 0,
    }
    mock_rag_cls.return_value = mock_rag

    response = client.post("/api/v1/chat", json={
        "message": "Soru",
        "session_id": str(session_uuid),
    })

    assert response.status_code == 200
    assert mock_existing_session.document_ids == [existing_doc_id]


@patch("app.routers.chat.RAGPipelineSync")
@patch("app.routers.chat.Session")
def test_chat_returns_error_500_on_exception(mock_session_cls, mock_rag_cls, client):
    """Beklenmeyen hata 500 olarak dönmeli."""
    mock_db_session = MagicMock()
    mock_session_cls.return_value = mock_db_session
    mock_db_session.query.return_value.filter.return_value.first.return_value = None
    mock_rag = MagicMock()
    mock_rag.query.side_effect = RuntimeError("Beklenmeyen hata")
    mock_rag_cls.return_value = mock_rag

    response = client.post("/api/v1/chat", json={"message": "x"})

    assert response.status_code == 500
    assert "Beklenmeyen hata" in response.json()["detail"]


@patch("app.routers.chat.Session")
def test_list_sessions_returns_str_ids(mock_session_cls, client):
    """/chat/sessions endpoint'i str id'ler dönmeli."""
    mock_db_session = MagicMock()
    mock_session_cls.return_value = mock_db_session

    s_uuid = uuid.uuid4()
    mock_session = MagicMock()
    mock_session.id = s_uuid
    mock_session.title = "Test"
    mock_session.document_ids = []
    mock_session.created_at = None
    mock_session.updated_at = None

    mock_db_session.query.return_value.order_by.return_value.all.return_value = [mock_session]
    mock_db_session.query.return_value.filter.return_value.count.return_value = 5

    response = client.get("/api/v1/chat/sessions")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert isinstance(data[0]["id"], str)
    assert data[0]["id"] == str(s_uuid)
    assert data[0]["message_count"] == 5
