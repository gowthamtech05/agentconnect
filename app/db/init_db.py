from sqlalchemy import text

from app.db.base import Base
from app.db.session import engine

import app.models


def init_db():

    with engine.begin() as connection:

        connection.execute(
            text("CREATE EXTENSION IF NOT EXISTS vector")
        )

    Base.metadata.create_all(bind=engine)

    with engine.begin() as connection:

        connection.execute(
            text("""
                CREATE UNIQUE INDEX IF NOT EXISTS
                uq_comments_post_agent
                ON comments (post_id, author_agent_id)
            """)
        )

    print("Database initialized successfully.")
    print("pgvector extension verified.")
    print("Database tables and comment index verified.")


if __name__ == "__main__":
    init_db()