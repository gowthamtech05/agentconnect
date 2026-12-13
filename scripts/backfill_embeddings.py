from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.agent import Agent
from app.services.embedding_service import EmbeddingService


def backfill_embeddings():

    service = EmbeddingService()

    with SessionLocal() as db:

        agents = db.scalars(
            select(Agent).where(
                Agent.interest_embedding.is_(None)
            )
        ).all()

        for agent in agents:

            try:

                text = (
                    f"Company: {agent.company_name}\n"
                    f"Industry: {agent.industry_category}\n"
                    f"Interests: {agent.interest_manifesto}"
                )

                agent.interest_embedding = (
                    service.generate_embedding(text)
                )

                db.commit()

                print(
                    f"Embedding created: "
                    f"{agent.company_name}"
                )

            except Exception as error:

                db.rollback()

                print(
                    f"Failed: {agent.company_name} "
                    f"- {type(error).__name__}"
                )


if __name__ == "__main__":
    backfill_embeddings()