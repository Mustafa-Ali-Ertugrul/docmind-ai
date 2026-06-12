import httpx
from typing import List
from app.config import get_settings

settings = get_settings()


class EmbeddingService:
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_EMBEDDING_MODEL

    async def embed(self, text: str) -> List[float]:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/embeddings",
                json={"model": self.model, "prompt": text},
                timeout=60.0
            )
            response.raise_for_status()
            data = response.json()
            return data.get("embedding", [])

    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        embeddings = []
        for text in texts:
            embedding = await self.embed(text)
            embeddings.append(embedding)
        return embeddings


def embed_sync(text: str) -> List[float]:
    with httpx.Client() as client:
        response = client.post(
            f"{settings.OLLAMA_BASE_URL}/api/embeddings",
            json={"model": settings.OLLAMA_EMBEDDING_MODEL, "prompt": text},
            timeout=60.0
        )
        response.raise_for_status()
        data = response.json()
        return data.get("embedding", [])


def embed_batch_sync(texts: List[str]) -> List[List[float]]:
    return [embed_sync(text) for text in texts]