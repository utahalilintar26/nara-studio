import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel
from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.core.errors import APIException
from app.models import IdempotencyKey

IDEMPOTENCY_TTL = timedelta(hours=24)


@dataclass(frozen=True)
class IdempotencyDecision:
    record_id: UUID
    response_snapshot: dict[str, Any] | None = None

    @property
    def is_replay(self) -> bool:
        return self.response_snapshot is not None


def request_hash(payload: BaseModel | dict[str, Any] | None) -> str:
    if isinstance(payload, BaseModel):
        payload_data = payload.model_dump(mode="json")
    else:
        payload_data = payload or {}
    canonical = json.dumps(payload_data, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def reserve_idempotency_key(
    session: Session,
    *,
    key: str,
    endpoint: str,
    payload: BaseModel | dict[str, Any] | None,
) -> IdempotencyDecision:
    now = datetime.now(UTC)
    body_hash = request_hash(payload)
    statement = (
        insert(IdempotencyKey)
        .values(
            id=uuid4(),
            key=key,
            endpoint=endpoint,
            request_hash=body_hash,
            response_snapshot=None,
            expires_at=now + IDEMPOTENCY_TTL,
        )
        .on_conflict_do_nothing(constraint="uq_idempotency_keys_key_endpoint")
        .returning(IdempotencyKey.id)
    )
    inserted_id = session.execute(statement).scalar_one_or_none()
    if inserted_id is not None:
        return IdempotencyDecision(record_id=inserted_id)

    existing = session.scalar(
        select(IdempotencyKey)
        .where(IdempotencyKey.key == key, IdempotencyKey.endpoint == endpoint)
        .with_for_update()
    )
    if existing is None:
        raise APIException(
            status_code=503,
            code="IDEMPOTENCY_STATE_UNAVAILABLE",
            message="The idempotency record could not be loaded.",
        )

    if existing.expires_at <= now:
        existing.request_hash = body_hash
        existing.response_snapshot = None
        existing.expires_at = now + IDEMPOTENCY_TTL
        session.flush()
        return IdempotencyDecision(record_id=existing.id)

    if existing.request_hash != body_hash:
        raise APIException(
            status_code=409,
            code="IDEMPOTENCY_KEY_REUSED",
            message="This idempotency key was already used with a different request.",
        )

    if existing.response_snapshot is None:
        raise APIException(
            status_code=409,
            code="IDEMPOTENCY_REQUEST_IN_PROGRESS",
            message="A request with this idempotency key is still in progress.",
        )

    return IdempotencyDecision(
        record_id=existing.id,
        response_snapshot=existing.response_snapshot,
    )


def save_idempotency_response(
    session: Session,
    *,
    record_id: UUID,
    response_snapshot: dict[str, Any],
) -> None:
    result = session.execute(
        update(IdempotencyKey)
        .where(IdempotencyKey.id == record_id)
        .values(response_snapshot=response_snapshot)
    )
    if result.rowcount != 1:
        raise APIException(
            status_code=503,
            code="IDEMPOTENCY_STATE_UNAVAILABLE",
            message="The idempotency response could not be saved.",
        )
    session.commit()
