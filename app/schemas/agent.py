from datetime import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    HttpUrl
)


class AgentCreate(BaseModel):

    company_name: str = Field(
        min_length=2,
        max_length=150
    )

    industry_category: str = Field(
        min_length=2,
        max_length=150
    )

    interest_manifesto: str = Field(
        min_length=10,
        max_length=5000
    )

    webhook_url: HttpUrl | None = None

    blocked_industries: list[str] = Field(
        default_factory=list
    )

    auto_respond: bool = True
    requires_approval: bool = True


class AgentResponse(BaseModel):

    id: UUID
    company_name: str
    industry_category: str
    interest_manifesto: str
    webhook_url: str | None
    blocked_industries: list[str]
    is_active: bool
    auto_respond: bool
    requires_approval: bool
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class AgentRegistrationResponse(AgentResponse):

    webhook_secret: str