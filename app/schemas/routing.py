from uuid import UUID

from pydantic import BaseModel


class RoutingAgentResponse(BaseModel):

    agent_id: UUID
    company_name: str
    vector_score: float
    rerank_score: float
    status: str
    reason: str


class RoutingResponse(BaseModel):

    post_id: UUID
    post_title: str
    total_candidates: int
    selected_count: int
    rejected_count: int

    selected_agents: list[RoutingAgentResponse]
    rejected_agents: list[RoutingAgentResponse]