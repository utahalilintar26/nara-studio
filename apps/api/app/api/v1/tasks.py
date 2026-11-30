from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_db_session
from app.core.errors import APIException
from app.models import Task
from app.schemas.domain import TaskRead

router = APIRouter()


@router.get("/{task_id}", response_model=TaskRead)
def get_task(
    task_id: UUID,
    session: Annotated[Session, Depends(get_db_session)],
) -> Task:
    task = session.get(Task, task_id)
    if task is None:
        raise APIException(404, "TASK_NOT_FOUND", "Task not found.")
    return task
