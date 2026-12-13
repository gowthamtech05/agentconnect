import secrets
from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.agent import Agent
from app.schemas.agent import AgentCreate
from app.services.embedding_service import EmbeddingService


class DuplicateAgentError(Exception):
    pass


def register_agent(
    db: Session,
    agent_data: AgentCreate
):

    company_name = agent_data.company_name.strip()

    existing_agent = db.scalar(
        select(Agent).where(
            func.lower(Agent.company_name)
            == company_name.lower()
        )
    )

    if existing_agent:
        raise DuplicateAgentError(
            "Company agent already registered"
        )

    embedding_text = (
        f"Company: {company_name}\n"
        f"Industry: {agent_data.industry_category}\n"
        f"Interests: {agent_data.interest_manifesto}"
    )
    embedding = EmbeddingService().generate_embedding(
        embedding_text,
        input_type="document"
    )

    agent = Agent(
        company_name=company_name,
        industry_category=(
            agent_data.industry_category.strip()
        ),
        interest_manifesto=(
            agent_data.interest_manifesto.strip()
        ),
        interest_embedding=embedding,
        webhook_url=(
            str(agent_data.webhook_url)
            if agent_data.webhook_url
            else None
        ),
        webhook_secret=secrets.token_hex(32),
        blocked_industries=[
            industry.strip().lower()
            for industry in agent_data.blocked_industries
        ],
        auto_respond=agent_data.auto_respond,
        requires_approval=agent_data.requires_approval,
        is_active=True
    )

    try:
        db.add(agent)
        db.commit()
        db.refresh(agent)

    except IntegrityError:
        db.rollback()
        raise DuplicateAgentError(
            "Company agent already registered"
        )

    return agent


def get_all_agents(db: Session):

    return db.scalars(
        select(Agent).order_by(
            Agent.created_at.desc()
        )
    ).all()


def get_agent_by_id(
    db: Session,
    agent_id: UUID
):

    return db.get(Agent, agent_id)