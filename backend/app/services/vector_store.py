import json
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from typing import List, Dict, Optional
from uuid import UUID

from app.config import get_settings

settings = get_settings()


class VectorStore:
    def __init__(self):
        self.engine = create_engine(settings.DATABASE_URL)
        self.Session = sessionmaker(bind=self.engine)

    def store_chunks(self, document_id: UUID, chunks: List[Dict], embeddings: List[List[float]]):
        session = self.Session()
        try:
            for chunk, embedding in zip(chunks, embeddings):
                from app.models.document import DocumentChunk
                chunk_obj = DocumentChunk(
                    document_id=document_id,
                    chunk_index=chunk["index"],
                    content=chunk["content"],
                    embedding=embedding,
                    metadata_json={"char_count": chunk.get("char_count", 0)}
                )
                session.add(chunk_obj)
            session.commit()
        finally:
            session.close()

    def search_similar(self, query_embedding: List[float], top_k: int = 5,
                       document_ids: Optional[List[UUID]] = None) -> List[Dict]:
        session = self.Session()
        try:
            embedding_str = json.dumps(query_embedding)

            if document_ids:
                doc_ids_str = [str(d) for d in document_ids]
                query = text("""
                    SELECT dc.id, dc.document_id, dc.chunk_index, dc.content,
                           d.original_name as document_name,
                           1 - (dc.embedding <=> CAST(:embedding AS vector)) as similarity_score
                    FROM document_chunks dc
                    JOIN documents d ON dc.document_id = d.id
                    WHERE d.status = 'ready'
                      AND dc.document_id = ANY(CAST(:doc_ids AS uuid[]))
                    ORDER BY dc.embedding <=> CAST(:embedding AS vector)
                    LIMIT :top_k
                """)
                result = session.execute(query, {
                    "embedding": embedding_str,
                    "doc_ids": doc_ids_str,
                    "top_k": top_k
                })
            else:
                query = text("""
                    SELECT dc.id, dc.document_id, dc.chunk_index, dc.content,
                           d.original_name as document_name,
                           1 - (dc.embedding <=> CAST(:embedding AS vector)) as similarity_score
                    FROM document_chunks dc
                    JOIN documents d ON dc.document_id = d.id
                    WHERE d.status = 'ready'
                    ORDER BY dc.embedding <=> CAST(:embedding AS vector)
                    LIMIT :top_k
                """)
                result = session.execute(query, {
                    "embedding": embedding_str,
                    "top_k": top_k
                })

            rows = []
            for row in result:
                rows.append({
                    "id": row.id,
                    "document_id": row.document_id,
                    "chunk_index": row.chunk_index,
                    "content": row.content,
                    "document_name": row.document_name,
                    "similarity_score": float(row.similarity_score)
                })

            return rows
        finally:
            session.close()

    def delete_document_chunks(self, document_id: UUID):
        session = self.Session()
        try:
            session.execute(
                text("DELETE FROM document_chunks WHERE document_id = :doc_id"),
                {"doc_id": str(document_id)}
            )
            session.commit()
        finally:
            session.close()

    def get_chunk_count(self, document_id: UUID) -> int:
        session = self.Session()
        try:
            result = session.execute(
                text("SELECT COUNT(*) FROM document_chunks WHERE document_id = :doc_id"),
                {"doc_id": str(document_id)}
            )
            return result.scalar() or 0
        finally:
            session.close()