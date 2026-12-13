import httpx

from app.core.config import settings


class EmbeddingService:

    def __init__(self):

        self.base_url = settings.OLLAMA_HOST.rstrip("/")
        self.model = settings.EMBEDDING_MODEL

    def generate_embedding(
        self,
        text: str,
        input_type: str = "document"
    ) -> list[float]:

        if not text.strip():
            raise ValueError(
                "Embedding text cannot be empty"
            )

        prefixes = {
            "document": "search_document: ",
            "query": "search_query: "
        }

        if input_type not in prefixes:
            raise ValueError(
                "Invalid embedding input type"
            )

        formatted_text = prefixes[input_type] + text.strip()

        response = httpx.post(
            f"{self.base_url}/api/embed",
            json={
                "model": self.model,
                "input": formatted_text,
                "truncate": False,
                "keep_alive": 0
            },
            timeout=120.0
        )

        response.raise_for_status()

        data = response.json()

        embedding = data["embeddings"][0]

        if len(embedding) != settings.EMBEDDING_DIMENSION:
            raise ValueError(
                f"Expected {settings.EMBEDDING_DIMENSION} "
                f"dimensions, received {len(embedding)}"
            )

        return embedding