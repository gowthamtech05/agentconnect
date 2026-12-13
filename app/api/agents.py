from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)

from sqlalchemy.orm import Session

from app.db.session import get_db

from app.schemas.agent import (
    AgentCreate,
    AgentResponse,
    AgentRegistrationResponse
)

from app.services.agent_service import (
    register_agent,
    get_all_agents,
    get_agent_by_id,
    DuplicateAgentError
)


router = APIRouter(
    prefix="/agents",
    tags=["Agents"]
)


@router.post(
    "/register",
    response_model=AgentRegistrationResponse,
    status_code=status.HTTP_201_CREATED
)
def create_agent(
    agent_data: AgentCreate,
    db: Session = Depends(get_db)
):

    try:
        return register_agent(db, agent_data)

    except DuplicateAgentError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


@router.get(
    "",
    response_model=list[AgentResponse]
)
def list_agents(
    db: Session = Depends(get_db)
):

    return get_all_agents(db)


@router.get(
    "/{agent_id}",
    response_model=AgentResponse
)
def retrieve_agent(
    agent_id: UUID,
    db: Session = Depends(get_db)
):

    agent = get_agent_by_id(db, agent_id)

    if not agent:
        raise HTTPException(
            status_code=404,
            detail="Agent not found"
        )

    return agent