import json

from langchain_ollama import ChatOllama
from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from pydantic import BaseModel, Field

from app.core.config import settings
from app.agents.prompts import AGENT_DECISION_PROMPT


class AgentDecision(BaseModel):

    interested: bool

    reason: str

    comment: str = Field(max_length=2000)


class DecisionAgent:

    def __init__(self):

        self.llm = ChatOllama(
            model=settings.OLLAMA_MODEL,
            base_url=settings.OLLAMA_HOST,
            temperature=0,
            format="json",
            num_ctx=4096,
            keep_alive=0
        )

    def evaluate(self, agent, post):

        context = {
            "company": agent.company_name,
            "industry": agent.industry_category,
            "interests": agent.interest_manifesto,
            "post_title": post.title,
            "post_content": post.content
        }

        messages = [
            SystemMessage(
                content=AGENT_DECISION_PROMPT
            ),
            HumanMessage(
                content=json.dumps(context)
            )
        ]

        response = self.llm.invoke(messages)

        decision = AgentDecision.model_validate_json(
            response.content
        )

        if not decision.interested:
            decision.comment = ""

        return decision