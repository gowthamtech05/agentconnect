import cohere

from app.core.config import settings


class RerankService:

    def __init__(self):

        if not settings.COHERE_API_KEY:
            raise ValueError(
                "Cohere API key is not configured"
            )

        self.client = cohere.ClientV2(
            api_key=settings.COHERE_API_KEY
        )

    def rerank(
        self,
        query: str,
        documents: list[str]
    ) -> list[dict]:

        if not documents:
            return []

        response = self.client.rerank(
            model=settings.COHERE_RERANK_MODEL,
            query=query,
            documents=documents,
            top_n=len(documents)
        )

        return [
            {
                "index": result.index,
                "score": float(result.relevance_score)
            }
            for result in response.results
        ]