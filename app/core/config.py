from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):

    APP_NAME: str = "AgentConnect"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # PostgreSQL
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "agentconnect_db"
    DB_USER: str = "agentconnect_user"
    DB_PASSWORD: str

    ADMIN_API_KEY: str

    MODERATION_MODEL: str = "llama-guard3:1b"
    MODERATION_TIMEOUT: int = 120

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_STREAM: str = "agentconnect:posts"

    REDIS_CONSUMER_GROUP: str = "agentconnect-workers"
    REDIS_CONSUMER_NAME: str = "routing-worker-1"
    REDIS_BLOCK_MS: int = 5000

    # Local embeddings
    EMBEDDING_PROVIDER: str = "ollama"
    EMBEDDING_MODEL: str = "nomic-embed-text"
    EMBEDDING_DIMENSION: int = 768

    # Cohere
    COHERE_API_KEY: str = ""
    COHERE_RERANK_MODEL: str = "rerank-v3.5"

    # Ollama
    OLLAMA_HOST: str = "http://127.0.0.1:11434"
    OLLAMA_MODEL: str = "qwen2.5:3b"

    # Relevance routing
    ROUTING_TOP_K: int = 50
    RELEVANCE_THRESHOLD: float = 0.55
    MAX_NOTIFICATIONS: int = 5

    # Webhook
    WEBHOOK_TIMEOUT: int = 10

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def DATABASE_URL(self) -> URL:
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.DB_USER,
            password=self.DB_PASSWORD,
            host=self.DB_HOST,
            port=self.DB_PORT,
            database=self.DB_NAME
        )


settings = Settings()