"""Test 3: RAG Pipeline sync mantık testi."""
import time
from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest

from app.services.rag_pipeline import RAGPipelineSync


@patch("app.services.rag_pipeline.chat_sync")
@patch("app.services.rag_pipeline.VectorStore")
@patch("app.services.rag_pipeline.embed_sync")
def test_rag_query_happy_path(mock_embed, mock_vs_cls, mock_chat):
    """Soru → embed → retrieve → context → LLM → response akışı."""
    mock_embed.return_value = [0.1, 0.2, 0.3]
    mock_chat.return_value = "Bu bir test yanıtıdır."

    mock_vs = MagicMock()
    mock_vs.search_similar.return_value = [
        {
            "id": uuid4(),
            "document_id": uuid4(),
            "chunk_index": 1,
            "content": "Paragraf 1 içeriği burada. " * 5,
            "document_name": "test_doc.pdf",
            "similarity_score": 0.92,
        },
        {
            "id": uuid4(),
            "document_id": uuid4(),
            "chunk_index": 2,
            "content": "Paragraf 2 içeriği burada. " * 3,
            "document_name": "test_doc.pdf",
            "similarity_score": 0.85,
        },
    ]
    mock_vs_cls.return_value = mock_vs

    rag = RAGPipelineSync()
    result = rag.query(question="Test soru?", document_ids=None, history=None)

    assert "message" in result
    assert result["message"] == "Bu bir test yanıtıdır."
    assert len(result["sources"]) == 2
    assert result["retrieved_chunks"] == 2
    assert result["processing_time"] >= 0
    assert isinstance(result["processing_time"], float)

    mock_embed.assert_called_once_with("Test soru?")
    mock_vs.search_similar.assert_called_once()
    call_kwargs = mock_vs.search_similar.call_args.kwargs
    assert call_kwargs["query_embedding"] == [0.1, 0.2, 0.3]
    assert call_kwargs["top_k"] == 5


@patch("app.services.rag_pipeline.chat_sync")
@patch("app.services.rag_pipeline.VectorStore")
@patch("app.services.rag_pipeline.embed_sync")
def test_rag_query_empty_results_uses_fallback_context(mock_embed, mock_vs_cls, mock_chat):
    """Hiç chunk bulunamazsa 'Dokuman baglami mevcut degil' fallback'i kullanılmalı."""
    mock_embed.return_value = [0.1]
    mock_chat.return_value = "Cevap bulunamadı."
    mock_vs = MagicMock()
    mock_vs.search_similar.return_value = []
    mock_vs_cls.return_value = mock_vs

    rag = RAGPipelineSync()
    result = rag.query(question="Boş soru?")

    assert result["sources"] == []
    assert result["retrieved_chunks"] == 0
    mock_chat.assert_called_once()
    call_args = mock_chat.call_args
    assert "Dokuman baglami mevcut degil." in call_args.kwargs.get("context", call_args[1].get("context", ""))


@patch("app.services.rag_pipeline.chat_sync")
@patch("app.services.rag_pipeline.VectorStore")
@patch("app.services.rag_pipeline.embed_sync")
def test_rag_query_source_preview_truncated(mock_embed, mock_vs_cls, mock_chat):
    """200 karakterden uzun içerik önizlemede kesilmeli."""
    mock_embed.return_value = [0.1]
    mock_chat.return_value = "Yanıt"
    long_content = "x" * 500
    mock_vs = MagicMock()
    mock_vs.search_similar.return_value = [
        {
            "id": uuid4(),
            "document_id": uuid4(),
            "chunk_index": 0,
            "content": long_content,
            "document_name": "long.pdf",
            "similarity_score": 0.8,
        }
    ]
    mock_vs_cls.return_value = mock_vs

    rag = RAGPipelineSync()
    result = rag.query(question="?")

    preview = result["sources"][0]["content_preview"]
    assert len(preview) == 203
    assert preview.endswith("...")


@patch("app.services.rag_pipeline.chat_sync")
@patch("app.services.rag_pipeline.VectorStore")
@patch("app.services.rag_pipeline.embed_sync")
def test_rag_query_passes_history_to_llm(mock_embed, mock_vs_cls, mock_chat):
    """Sohbet geçmişti LLM'e iletilmeli."""
    mock_embed.return_value = [0.1]
    mock_chat.return_value = "Yanıt"
    mock_vs = MagicMock()
    mock_vs.search_similar.return_value = []
    mock_vs_cls.return_value = mock_vs

    history = [
        {"role": "user", "content": "Önceki soru"},
        {"role": "assistant", "content": "Önceki yanıt"},
    ]

    rag = RAGPipelineSync()
    rag.query(question="Yeni soru", history=history)

    call_args = mock_chat.call_args
    assert call_args.kwargs.get("history") == history or call_args[1].get("history") == history
