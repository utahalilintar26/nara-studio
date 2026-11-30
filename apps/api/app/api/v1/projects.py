from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_db_session
from app.api.v1.helpers import commit_or_raise_conflict
from app.core.errors import APIException
from app.models import Project
from app.schemas.domain import ProjectCreate, ProjectRead

router = APIRouter()


@router.get("", response_model=list[ProjectRead])
def list_projects(session: Annotated[Session, Depends(get_db_session)]) -> list[Project]:
    statement = select(Project).order_by(Project.created_at.desc())
    return list(session.scalars(statement).all())


@router.post("", response_model=ProjectRead, status_code=201)
def create_project(
    payload: ProjectCreate,
    session: Annotated[Session, Depends(get_db_session)],
) -> Project:
    project = Project(**payload.model_dump())
    session.add(project)
    commit_or_raise_conflict(session)
    session.refresh(project)
    return project


@router.get("/{project_id}", response_model=ProjectRead)
def get_project(
    project_id: UUID,
    session: Annotated[Session, Depends(get_db_session)],
) -> Project:
    project = session.get(Project, project_id)
    if project is None:
        raise APIException(404, "PROJECT_NOT_FOUND", "Project not found.")
    return project
