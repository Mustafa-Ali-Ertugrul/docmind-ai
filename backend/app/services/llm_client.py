import httpx
from typing import List, Dict, Optional
from app.config import get_settings

settings = get_settings()


class LLMClient:
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_CHAT_MODEL

    async def chat(self, message: str, context: Optional[str] = None,
                   history: Optional[List[Dict]] = None) -> str:
        messages = []

        system_prompt = """Sen DocMind AI, bir dokuman analiz asistanisin.
Kullanicinin yukledigi dokumanlara dayanarak sorulari Turkce yanitliyorsun.
Yanitlarinda kaynak belirt, ancak sade ve anlasilir ol.
Eger dokumanda cevap yoksa, bunu durustce soyle."""

        messages.append({"role": "system", "content": system_prompt})

        if history:
            for msg in history:
                messages.append({
                    "role": msg.get("role", "user"),
                    "content": msg.get("content", "")
                })

        if context:
            messages.append({"role": "system", "content": f"Dokuman baglami:\n{context}"})

        messages.append({"role": "user", "content": message})

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": messages,
                    "stream": False,
                    "options": {"temperature": 0.7, "num_ctx": 4096}
                },
                timeout=120.0
            )
            response.raise_for_status()
            data = response.json()
            return data.get("message", {}).get("content", "")

    async def generate_title(self, first_message: str) -> str:
        prompt = f"Bu sohbet icin kisa bir baslik oner (max 5 kelime): '{first_message}'"

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.5}
                },
                timeout=30.0
            )
            response.raise_for_status()
            data = response.json()
            return data.get("response", "Yeni Sohbet").strip()


def chat_sync(message: str, context: Optional[str] = None,
              history: Optional[List[Dict]] = None) -> str:
    messages = []

    system_prompt = """Sen DocMind AI, bir dokuman analiz asistanisin.
Kullanicinin yukledigi dokumanlara dayanarak sorulari Turkce yanitliyorsun.
Yanitlarinda kaynak belirt, ancak sade ve anlasilir ol.
Eger dokumanda cevap yoksa, bunu durustce soyle."""

    messages.append({"role": "system", "content": system_prompt})

    if history:
        for msg in history:
            messages.append({
                "role": msg.get("role", "user"),
                "content": msg.get("content", "")
            })

    if context:
        messages.append({"role": "system", "content": f"Dokuman baglami:\n{context}"})

    messages.append({"role": "user", "content": message})

    with httpx.Client() as client:
        response = client.post(
            f"{settings.OLLAMA_BASE_URL}/api/chat",
            json={
                "model": settings.OLLAMA_CHAT_MODEL,
                "messages": messages,
                "stream": False,
                "options": {"temperature": 0.7, "num_ctx": 4096}
            },
            timeout=120.0
        )
        response.raise_for_status()
        data = response.json()
        return data.get("message", {}).get("content", "")


def generate_title_sync(first_message: str) -> str:
    prompt = f"Bu sohbet icin kisa bir baslik oner (max 5 kelime): '{first_message}'"

    with httpx.Client() as client:
        response = client.post(
            f"{settings.OLLAMA_BASE_URL}/api/generate",
            json={
                "model": settings.OLLAMA_CHAT_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.5}
            },
            timeout=30.0
        )
        response.raise_for_status()
        data = response.json()
        return data.get("response", "Yeni Sohbet").strip()