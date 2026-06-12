"""Test 5: Embedding ve LLM sync helper'lar."""
from unittest.mock import MagicMock, patch

import pytest
import httpx

from app.services.embedding import embed_sync, embed_batch_sync
from app.services.llm_client import chat_sync, generate_title_sync


@patch("app.services.embedding.httpx.Client")
def test_embed_sync_sends_correct_request_and_returns_embedding(mock_client_cls):
    """embed_sync doğru payload göndermeli ve embedding dönmeli."""
    mock_response = MagicMock()
    mock_response.json.return_value = {"embedding": [0.1, 0.2, 0.3]}
    mock_response.raise_for_status.return_value = None

    mock_client = MagicMock()
    mock_client.__enter__ = MagicMock(return_value=mock_client)
    mock_client.__exit__ = MagicMock(return_value=False)
    mock_client.post.return_value = mock_response
    mock_client_cls.return_value = mock_client

    result = embed_sync("test metin")

    assert result == [0.1, 0.2, 0.3]
    mock_client.post.assert_called_once()
    call = mock_client.post.call_args
    assert "/api/embeddings" in call[0][0]
    assert call[1]["json"]["prompt"] == "test metin"


@patch("app.services.embedding.embed_sync")
def test_embed_batch_sync_calls_embed_for_each(mock_embed):
    """embed_batch_sync listedeki her metin için embed çağırmalı."""
    mock_embed.side_effect = [[0.1], [0.2], [0.3]]

    result = embed_batch_sync(["a", "b", "c"])

    assert result == [[0.1], [0.2], [0.3]]
    assert mock_embed.call_count == 3


@patch("app.services.llm_client.httpx.Client")
def test_chat_sync_includes_context_and_history(mock_client_cls):
    """chat_sync context ve history'yi message'lara eklemeli."""
    mock_response = MagicMock()
    mock_response.json.return_value = {"message": {"content": "Yanıt"}}
    mock_response.raise_for_status.return_value = None

    mock_client = MagicMock()
    mock_client.__enter__ = MagicMock(return_value=mock_client)
    mock_client.__exit__ = MagicMock(return_value=False)
    mock_client.post.return_value = mock_response
    mock_client_cls.return_value = mock_client

    result = chat_sync(
        message="Soru",
        context="Bağlam metni",
        history=[{"role": "user", "content": "Önceki"}],
    )

    assert result == "Yanıt"
    call = mock_client.post.call_args
    payload = call[1]["json"]
    messages = payload["messages"]

    assert any("Bağlam metni" in m.get("content", "") for m in messages)
    assert any(m.get("content") == "Önceki" for m in messages)
    assert any(m.get("content") == "Soru" for m in messages)
    assert payload["stream"] is False


@patch("app.services.llm_client.httpx.Client")
def test_chat_sync_handles_no_context_and_history(mock_client_cls):
    """Context/history None olsa da çalışmalı."""
    mock_response = MagicMock()
    mock_response.json.return_value = {"message": {"content": "OK"}}
    mock_response.raise_for_status.return_value = None
    mock_client = MagicMock()
    mock_client.__enter__ = MagicMock(return_value=mock_client)
    mock_client.__exit__ = MagicMock(return_value=False)
    mock_client.post.return_value = mock_response
    mock_client_cls.return_value = mock_client

    result = chat_sync("Soru")

    assert result == "OK"


@patch("app.services.llm_client.httpx.Client")
def test_generate_title_sync_uses_generate_endpoint(mock_client_cls):
    """generate_title_sync /api/generate kullanmalı."""
    mock_response = MagicMock()
    mock_response.json.return_value = {"response": "Kısa Başlık"}
    mock_response.raise_for_status.return_value = None
    mock_client = MagicMock()
    mock_client.__enter__ = MagicMock(return_value=mock_client)
    mock_client.__exit__ = MagicMock(return_value=False)
    mock_client.post.return_value = mock_response
    mock_client_cls.return_value = mock_client

    result = generate_title_sync("İlk mesaj")

    assert result == "Kısa Başlık"
    call = mock_client.post.call_args
    assert "/api/generate" in call[0][0]
