from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_db_session
from app.core.errors import APIException
from app.models import Agent
from app.schemas.domain import AgentRead

router = APIRouter()


@router.get("", response_model=list[AgentRead])
def list_agents(session: Annotated[Session, Depends(get_db_session)]) -> list[Agent]:
    statement = select(Agent).order_by(Agent.name)
    return list(session.scalars(statement).all())


@router.get("/{code}", response_model=AgentRead)
def get_agent(
    code: str,
    session: Annotated[Session, Depends(get_db_session)],
) -> Agent:
    statement = select(Agent).where(Agent.code == code)
    agent = session.scalar(statement)
    if agent is None:
        raise APIException(404, "AGENT_NOT_FOUND", "Agent not found.")
    return agent
