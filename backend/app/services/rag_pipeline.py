from typing import List, Dict, Optional
from uuid import UUID
import time

from app.services.embedding import EmbeddingService
from app.services.vector_store import VectorStore
from app.services.llm_client import LLMClient
from app.config import get_settings

settings = get_settings()

class RAGPipeline:
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()
        self.llm_client = LLMClient()
    
    async def query(self, question: str, document_ids: Optional[List[UUID]] = None,
                    history: Optional[List[Dict]] = None) -> Dict:
        start_time = time.time()
        
        query_embedding = await self.embedding_service.embed(question)
        
        results = self.vector_store.search_similar(
            query_embedding=query_embedding,
            top_k=settings.TOP_K_RETRIEVAL,
            document_ids=document_ids
        )
        
        context_parts = []
        sources = []
        
        for i, result in enumerate(results):
            context_parts.append(
                f"[Kaynak {i+1}: {result['document_name']} - Bolum {result['chunk_index']}]\n"
                f"{result['content']}\n"
            )
            sources.append({
                "document_id": result["document_id"],
                "document_name": result["document_name"],
                "chunk_index": result["chunk_index"],
                "content_preview": result["content"][:200] + "..." if len(result["content"]) > 200 else result["content"],
                "similarity_score": result["similarity_score"]
            })
        
        context = "\n\n".join(context_parts) if context_parts else "Dokuman baglami mevcut degil."
        
        response = await self.llm_client.chat(
            message=question,
            context=context,
            history=history
        )
        
        processing_time = time.time() - start_time
        
        return {
            "message": response,
            "sources": sources,
            "processing_time": processing_time,
            "retrieved_chunks": len(results)
        }