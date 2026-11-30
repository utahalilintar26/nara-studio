from typing import Annotated
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Header, Request, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db_session, require_internal_key
from app.core.errors import APIException
from app.models import Task
from app.schemas.internal import (
    AcceptedStubResponse,
    InternalAgentRunRequest,
    InternalTaskCompleteRequest,
    InternalTaskFailRequest,
)
from app.services.idempotency import reserve_idempotency_key, save_idempotency_response

router = APIRouter(dependencies=[Depends(require_internal_key)])


@router.post(
    "/agent-runs",
    response_model=AcceptedStubResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def start_agent_run(
    payload: InternalAgentRunRequest,
    request: Request,
    session: Annotated[Session, Depends(get_db_session)],
    idempotency_key: Annotated[
        str,
        Header(alias="Idempotency-Key", min_length=1, max_length=128),
    ],
) -> AcceptedStubResponse:
    decision = reserve_idempotency_key(
        session,
        key=idempotency_key,
        endpoint=request.url.path,
        payload=payload,
    )
    if decision.is_replay:
        return AcceptedStubResponse.model_validate(decision.response_snapshot)

    response = AcceptedStubResponse(
        resource_id=uuid4(),
        message="Agent runtime execution is not implemented yet.",
    )
    save_idempotency_response(
        session,
        record_id=decision.record_id,
        response_snapshot=response.model_dump(mode="json"),
    )
    return response


@router.post(
    "/tasks/{task_id}/complete",
    response_model=AcceptedStubResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def complete_task(
    task_id: UUID,
    payload: InternalTaskCompleteRequest,
    session: Annotated[Session, Depends(get_db_session)],
) -> AcceptedStubResponse:
    if session.get(Task, task_id) is None:
        raise APIException(404, "TASK_NOT_FOUND", "Task not found.")
    return AcceptedStubResponse(
        resource_id=task_id,
        message=(
            "Task completion callback is not implemented; supplied result was ignored."
            if payload.result is not None
            else "Task completion callback is not implemented; no state changes were made."
        ),
    )


@router.post(
    "/tasks/{task_id}/fail",
    response_model=AcceptedStubResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def fail_task(
    task_id: UUID,
    payload: InternalTaskFailRequest,
    session: Annotated[Session, Depends(get_db_session)],
) -> AcceptedStubResponse:
    if session.get(Task, task_id) is None:
        raise APIException(404, "TASK_NOT_FOUND", "Task not found.")
    return AcceptedStubResponse(
        resource_id=task_id,
        message=(
            "Task failure callback is not implemented; supplied error detail was ignored."
            if payload.error_message.strip()
            else "Task failure callback is not implemented; no state changes were made."
        ),
    )
