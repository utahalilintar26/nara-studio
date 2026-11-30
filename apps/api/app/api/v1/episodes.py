from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_db_session
from app.api.v1.helpers import commit_or_raise_conflict
from app.core.errors import APIException
from app.models import Artifact, Episode, Project
from app.schemas.domain import ArtifactRead, EpisodeCreate, EpisodeRead
from app.schemas.internal import AcceptedStubResponse, ProduceRequest
from app.services.idempotency import reserve_idempotency_key, save_idempotency_response

router = APIRouter()


@router.get("", response_model=list[EpisodeRead])
def list_episodes(session: Annotated[Session, Depends(get_db_session)]) -> list[Episode]:
    statement = select(Episode).order_by(Episode.created_at.desc())
    return list(session.scalars(statement).all())


@router.post("", response_model=EpisodeRead, status_code=201)
def create_episode(
    payload: EpisodeCreate,
    session: Annotated[Session, Depends(get_db_session)],
) -> Episode:
    if session.get(Project, payload.project_id) is None:
        raise APIException(404, "PROJECT_NOT_FOUND", "Project not found.")

    episode = Episode(**payload.model_dump())
    session.add(episode)
    commit_or_raise_conflict(session)
    session.refresh(episode)
    return episode


@router.get("/{episode_id}", response_model=EpisodeRead)
def get_episode(
    episode_id: UUID,
    session: Annotated[Session, Depends(get_db_session)],
) -> Episode:
    episode = session.get(Episode, episode_id)
    if episode is None:
        raise APIException(404, "EPISODE_NOT_FOUND", "Episode not found.")
    return episode


@router.get("/{episode_id}/artifacts", response_model=list[ArtifactRead])
def list_episode_artifacts(
    episode_id: UUID,
    session: Annotated[Session, Depends(get_db_session)],
) -> list[Artifact]:
    if session.get(Episode, episode_id) is None:
        raise APIException(404, "EPISODE_NOT_FOUND", "Episode not found.")

    artifacts = session.scalars(
        select(Artifact)
        .where(Artifact.episode_id == episode_id)
        .order_by(Artifact.created_at.desc())
    ).all()
    return list(artifacts)


@router.post(
    "/{episode_id}/produce",
    response_model=AcceptedStubResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def produce_episode(
    episode_id: UUID,
    request: Request,
    session: Annotated[Session, Depends(get_db_session)],
    idempotency_key: Annotated[
        str,
        Header(alias="Idempotency-Key", min_length=1, max_length=128),
    ],
    payload: ProduceRequest | None = None,
) -> AcceptedStubResponse:
    if session.get(Episode, episode_id) is None:
        raise APIException(404, "EPISODE_NOT_FOUND", "Episode not found.")

    decision = reserve_idempotency_key(
        session,
        key=idempotency_key,
        endpoint=request.url.path,
        payload=payload,
    )
    if decision.is_replay:
        return AcceptedStubResponse.model_validate(decision.response_snapshot)

    response = AcceptedStubResponse(
        resource_id=episode_id,
        message="Production workflow dispatch is not implemented yet.",
    )
    save_idempotency_response(
        session,
        record_id=decision.record_id,
        response_snapshot=response.model_dump(mode="json"),
    )
    return response
