import httpx

from app.core.config import settings


class UnsafeContentError(Exception):
    pass


class ModerationUnavailableError(Exception):
    pass


class ModerationService:

    def __init__(self):

        self.base_url = settings.OLLAMA_HOST.rstrip("/")
        self.model = settings.MODERATION_MODEL

    def moderate(self, text: str) -> dict:

        if not text.strip():
            return {
                "safe": False,
                "categories": [],
                "reason": "Empty content"
            }

        try:

            response = httpx.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": text,
                    "stream": False,
                    "keep_alive": 0,
                    "options": {
                        "temperature": 0,
                        "num_ctx": 4096,
                        "num_predict": 64
                    }
                },
                timeout=settings.MODERATION_TIMEOUT
            )

            response.raise_for_status()

            output = response.json()["response"].strip()

        except (httpx.HTTPError, ValueError, KeyError) as exc:

            raise ModerationUnavailableError(
                "AI moderation service unavailable"
            ) from exc

        lines = output.splitlines()

        if not lines:
            raise ModerationUnavailableError(
                "Empty moderation response"
            )

        verdict = lines[0].strip().lower()

        if verdict not in {"safe", "unsafe"}:

            raise ModerationUnavailableError(
                "Invalid moderation response"
            )

        categories = []

        if verdict == "unsafe":

            categories = [
                category.strip()
                for category in ",".join(lines[1:]).split(",")
                if category.strip()
            ]

        return {
            "safe": verdict == "safe",
            "categories": categories,
            "reason": output
        }

    def ensure_safe(self, text: str) -> None:

        result = self.moderate(text)

        if not result["safe"]:

            raise UnsafeContentError(
                "Content rejected by AI safety moderation"
            )