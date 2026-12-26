from google import genai
from google.genai import types

from app.config import settings


class GeminiService:
    def __init__(self) -> None:
        self._client: genai.Client | None = None

    @property
    def client(self) -> genai.Client:
        if not settings.gemini_api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is not configured. Add it to your .env file."
            )
        if self._client is None:
            self._client = genai.Client(api_key=settings.gemini_api_key)
        return self._client

    async def embed_texts(
        self,
        texts: list[str],
        task_type: str,
    ) -> list[list[float]]:
        if not texts:
            return []

        response = await self.client.aio.models.embed_content(
            model=settings.embedding_model,
            contents=texts,
            config=types.EmbedContentConfig(task_type=task_type),
        )
        embeddings = response.embeddings or []
        if len(embeddings) != len(texts):
            raise RuntimeError(
                "Gemini returned an unexpected number of embeddings."
            )

        values = [embedding.values for embedding in embeddings]
        if any(value is None for value in values):
            raise RuntimeError("Gemini returned an embedding without values.")
        return [value for value in values if value is not None]

    async def generate_chat_reply(
        self,
        system_instruction: str,
        contents: list[types.Content],
    ) -> str:
        response = await self.client.aio.models.generate_content(
            model=settings.gemini_model,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.3,
            ),
        )
        if not response.text:
            raise RuntimeError("Gemini returned an empty chat response.")
        return response.text


gemini_service = GeminiService()
