from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from sqlalchemy.orm import Session

from app.core.errors import APIException
from app.models import IdempotencyKey
from app.services.idempotency import (
    IDEMPOTENCY_TTL,
    request_hash,
    reserve_idempotency_key,
)


def test_request_hash_is_independent_of_dict_key_order() -> None:
    assert request_hash({"project_id": "abc", "brief": "hello"}) == request_hash(
        {"brief": "hello", "project_id": "abc"}
    )


def test_new_key_reserves_a_record() -> None:
    session = MagicMock(spec=Session)
    record_id = uuid4()
    session.execute.return_value.scalar_one_or_none.return_value = record_id

    decision = reserve_idempotency_key(
        session,
        key="request-key",
        endpoint="/api/v1/episodes/example/produce",
        payload={"brief": "hello"},
    )

    assert decision.record_id == record_id
    assert decision.is_replay is False
    session.scalar.assert_not_called()


def test_matching_unexpired_key_replays_saved_response() -> None:
    session = MagicMock(spec=Session)
    body = {"brief": "hello"}
    snapshot = {"status": "accepted", "resource_id": str(uuid4())}
    existing = IdempotencyKey(
        id=uuid4(),
        key="request-key",
        endpoint="/api/v1/episodes/example/produce",
        request_hash=request_hash(body),
        response_snapshot=snapshot,
        expires_at=datetime.now(UTC) + IDEMPOTENCY_TTL,
    )
    session.execute.return_value.scalar_one_or_none.return_value = None
    session.scalar.return_value = existing

    decision = reserve_idempotency_key(
        session,
        key=existing.key,
        endpoint=existing.endpoint,
        payload=body,
    )

    assert decision.is_replay is True
    assert decision.response_snapshot == snapshot


def test_key_reuse_with_different_body_returns_conflict() -> None:
    session = MagicMock(spec=Session)
    endpoint = "/api/v1/episodes/example/produce"
    existing = IdempotencyKey(
        id=uuid4(),
        key="request-key",
        endpoint=endpoint,
        request_hash=request_hash({"brief": "first"}),
        response_snapshot={"status": "accepted"},
        expires_at=datetime.now(UTC) + IDEMPOTENCY_TTL,
    )
    session.execute.return_value.scalar_one_or_none.return_value = None
    session.scalar.return_value = existing

    with pytest.raises(APIException) as error:
        reserve_idempotency_key(
            session,
            key=existing.key,
            endpoint=endpoint,
            payload={"brief": "different"},
        )

    assert error.value.status_code == 409
    assert error.value.code == "IDEMPOTENCY_KEY_REUSED"


def test_expired_key_is_reserved_again() -> None:
    session = MagicMock(spec=Session)
    body = {"brief": "new payload"}
    existing = IdempotencyKey(
        id=uuid4(),
        key="request-key",
        endpoint="/api/v1/episodes/example/produce",
        request_hash=request_hash({"brief": "old payload"}),
        response_snapshot={"status": "accepted"},
        expires_at=datetime.now(UTC) - timedelta(seconds=1),
    )
    session.execute.return_value.scalar_one_or_none.return_value = None
    session.scalar.return_value = existing

    decision = reserve_idempotency_key(
        session,
        key=existing.key,
        endpoint=existing.endpoint,
        payload=body,
    )

    assert decision.record_id == existing.id
    assert decision.is_replay is False
    assert existing.request_hash == request_hash(body)
    assert existing.response_snapshot is None
    session.flush.assert_called_once()
