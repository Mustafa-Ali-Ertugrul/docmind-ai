"""Test 2: vector_store search_similar SQL filtre doğrulaması.

Orijinal bug: document_ids parametresi SQL WHERE'de yoktu, tüm chunk'lar geliyordu.
Düzeltme: document_ids varsa ANY(uuid[]) filtresi uygulanıyor.
"""
import json
from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest

from app.services.vector_store import VectorStore


def test_search_similar_with_document_ids_includes_filter():
    """document_ids verildiğinde SQL'e ANY filtresi eklenmeli."""
    vs = VectorStore()
    vs.Session = MagicMock()
    mock_session = MagicMock()
    vs.Session.return_value = mock_session

    mock_session.execute.return_value = []
    doc_ids = [uuid4(), uuid4()]

    vs.search_similar(query_embedding=[0.1, 0.2, 0.3], top_k=5, document_ids=doc_ids)

    call_args = mock_session.execute.call_args
    sql_text = call_args[0][0].text
    params = call_args[0][1]

    assert "ANY(CAST(:doc_ids AS uuid[]))" in sql_text
    assert params["doc_ids"] == [str(d) for d in doc_ids]
    assert params["top_k"] == 5
    assert json.loads(params["embedding"]) == [0.1, 0.2, 0.3]
    assert "CAST(:embedding AS vector)" in sql_text

    mock_session.close.assert_called_once()


def test_search_similar_without_document_ids_omits_filter():
    """document_ids None olduğunda filtre olmamalı, tüm dokümanlar sorgulanmalı."""
    vs = VectorStore()
    vs.Session = MagicMock()
    mock_session = MagicMock()
    vs.Session.return_value = mock_session
    mock_session.execute.return_value = []

    vs.search_similar(query_embedding=[0.1, 0.2, 0.3], top_k=5, document_ids=None)

    call_args = mock_session.execute.call_args
    sql_text = call_args[0][0].text
    params = call_args[0][1]

    assert "ANY" not in sql_text
    assert "doc_ids" not in params
    assert params["top_k"] == 5


def test_search_similar_returns_parsed_results():
    """Sonuçlar dict listesine düzgün parse edilmeli."""
    vs = VectorStore()
    vs.Session = MagicMock()
    mock_session = MagicMock()
    vs.Session.return_value = mock_session

    mock_row = MagicMock()
    mock_row.id = uuid4()
    mock_row.document_id = uuid4()
    mock_row.chunk_index = 3
    mock_row.content = "Test içerik"
    mock_row.document_name = "test.pdf"
    mock_row.similarity_score = 0.95

    mock_result = MagicMock()
    mock_result.__iter__ = lambda self: iter([mock_row])
    mock_session.execute.return_value = mock_result

    results = vs.search_similar(query_embedding=[0.1], top_k=1)

    assert len(results) == 1
    assert results[0]["chunk_index"] == 3
    assert results[0]["content"] == "Test içerik"
    assert results[0]["document_name"] == "test.pdf"
    assert results[0]["similarity_score"] == 0.95
    assert isinstance(results[0]["similarity_score"], float)


def test_search_similar_casts_embedding_to_vector():
    """embedding parametresi CAST AS vector ile sarılmalı, raw string değil."""
    vs = VectorStore()
    vs.Session = MagicMock()
    mock_session = MagicMock()
    vs.Session.return_value = mock_session
    mock_session.execute.return_value = []

    vs.search_similar(query_embedding=[0.5, -0.3, 0.8], top_k=3)

    call_args = mock_session.execute.call_args
    sql_text = call_args[0][0].text
    params = call_args[0][1]

    assert sql_text.count("CAST(:embedding AS vector)") == 2
    embedding_str = params["embedding"]
    parsed = json.loads(embedding_str)
    assert parsed == [0.5, -0.3, 0.8]
