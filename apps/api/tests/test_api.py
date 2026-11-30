from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy.orm import Session

from app.api.dependencies import get_db_session
from app.main import app
from app.models import Agent, Artifact, Episode, Project, Task
from app.services.idempotency import IdempotencyDecision

NOW = datetime.now(UTC)


def project_record() -> Project:
    return Project(
        id=uuid4(),
        slug="test-project",
        name="Test Project",
        language="Bahasa Indonesia",
        visual_style="Realistic 3D",
        target_audience="All Ages",
        content_format="Shorts and Long-form",
        content_type="Mixed",
        status="Active",
        creative_config={},
        created_at=NOW,
        updated_at=NOW,
    )


def episode_record(project_id) -> Episode:
    return Episode(
        id=uuid4(),
        project_id=project_id,
        episode_number=1,
        title="Test Episode",
        content_format="Shorts",
        status="Draft",
        created_at=NOW,
        updated_at=NOW,
    )


@pytest.fixture
def api_session():
    return MagicMock(spec=Session)


@pytest.fixture
def client(api_session):
    app.dependency_overrides[get_db_session] = lambda: api_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_project_list_create_and_read(client, api_session) -> None:
    project = project_record()
    api_session.scalars.return_value.all.return_value = [project]
    api_session.get.return_value = project

    listed = client.get("/api/v1/projects")
    assert listed.status_code == 200
    assert listed.json()[0]["id"] == str(project.id)

    created_id = uuid4()

    def refresh(instance) -> None:
        instance.id = created_id
        instance.created_at = NOW
        instance.updated_at = NOW

    api_session.refresh.side_effect = refresh
    created = client.post(
        "/api/v1/projects",
        json={
            "slug": "new-project",
            "name": "New Project",
            "language": "Bahasa Indonesia",
            "visual_style": "Realistic 3D",
            "target_audience": "All Ages",
            "content_format": "Shorts and Long-form",
            "content_type": "Mixed",
        },
    )
    assert created.status_code == 201
    assert created.json()["id"] == str(created_id)
    api_session.add.assert_called_once()

    read = client.get(f"/api/v1/projects/{project.id}")
    assert read.status_code == 200
    assert read.json()["slug"] == project.slug


def test_agent_episode_artifact_and_task_read_routes(client, api_session) -> None:
    project = project_record()
    episode = episode_record(project.id)
    agent = Agent(
        id=uuid4(),
        code="scriptwriter",
        name="Scriptwriter",
        role="Writes scripts.",
        status="Active",
        config={},
        created_at=NOW,
        updated_at=NOW,
    )
    artifact = Artifact(
        id=uuid4(),
        episode_id=episode.id,
        artifact_type="Episode Script",
        version=1,
        content={"text": "Test"},
        approval_status="Draft",
        created_at=NOW,
    )
    task = Task(
        id=uuid4(),
        episode_id=episode.id,
        agent_id=agent.id,
        task_type="script",
        sequence_no=0,
        status="Pending",
        input_data={},
        created_at=NOW,
    )

    api_session.get.return_value = project
    created_episode_id = uuid4()

    def refresh_episode(instance) -> None:
        instance.id = created_episode_id
        instance.created_at = NOW
        instance.updated_at = NOW

    api_session.refresh.side_effect = refresh_episode
    created_episode = client.post(
        "/api/v1/episodes",
        json={
            "project_id": str(project.id),
            "episode_number": 2,
            "title": "New Episode",
            "content_format": "Shorts",
        },
    )
    assert created_episode.status_code == 201
    assert created_episode.json()["id"] == str(created_episode_id)

    api_session.scalar.return_value = agent
    api_session.scalars.return_value.all.return_value = [agent]
    assert client.get("/api/v1/agents").json()[0]["code"] == "scriptwriter"
    assert client.get("/api/v1/agents/scriptwriter").json()["name"] == "Scriptwriter"

    api_session.scalars.return_value.all.return_value = [episode]
    assert client.get("/api/v1/episodes").json()[0]["id"] == str(episode.id)
    api_session.get.return_value = episode
    assert client.get(f"/api/v1/episodes/{episode.id}").status_code == 200

    api_session.scalars.return_value.all.return_value = [artifact]
    artifacts = client.get(f"/api/v1/episodes/{episode.id}/artifacts")
    assert artifacts.status_code == 200
    assert artifacts.json()[0]["artifact_type"] == "Episode Script"

    api_session.get.return_value = task
    task_response = client.get(f"/api/v1/tasks/{task.id}")
    assert task_response.status_code == 200
    assert task_response.json()["status"] == "Pending"


def test_internal_agent_run_requires_key_and_returns_explicit_stub(
    client,
    api_session,
    monkeypatch,
) -> None:
    monkeypatch.setattr(
        "app.api.dependencies.get_settings",
        lambda: SimpleNamespace(internal_api_key=SecretStr("test-internal-key")),
    )
    payload = {
        "task_id": str(uuid4()),
        "agent_id": str(uuid4()),
        "revision_cycle": 0,
    }

    unauthorized = client.post(
        "/api/v1/internal/agent-runs",
        json=payload,
        headers={"Idempotency-Key": "internal-test-key"},
    )
    assert unauthorized.status_code == 401
    assert unauthorized.json()["error"]["code"] == "INTERNAL_AUTH_FAILED"

    wrong_key = client.post(
        "/api/v1/internal/agent-runs",
        json=payload,
        headers={
            "X-Internal-Key": "wrong-key",
            "Idempotency-Key": "internal-test-key",
        },
    )
    assert wrong_key.status_code == 401

    monkeypatch.setattr(
        "app.api.v1.internal.reserve_idempotency_key",
        lambda *args, **kwargs: IdempotencyDecision(record_id=uuid4()),
    )
    saved_response = MagicMock()
    monkeypatch.setattr(
        "app.api.v1.internal.save_idempotency_response",
        saved_response,
    )
    accepted = client.post(
        "/api/v1/internal/agent-runs",
        json=payload,
        headers={
            "X-Internal-Key": "test-internal-key",
            "Idempotency-Key": "internal-test-key",
        },
    )
    assert accepted.status_code == 202
    assert accepted.json()["stub"] is True
    assert accepted.json()["dispatch_status"] == "not_started"
    saved_response.assert_called_once()

    task = Task(
        id=uuid4(),
        episode_id=uuid4(),
        agent_id=uuid4(),
        task_type="script",
        sequence_no=0,
        status="Pending",
        input_data={},
        created_at=NOW,
    )
    api_session.get.return_value = task
    callback = client.post(
        f"/api/v1/internal/tasks/{task.id}/complete",
        headers={"X-Internal-Key": "test-internal-key"},
        json={"result": {"ready": True}},
    )
    assert callback.status_code == 202
    assert callback.json()["dispatch_status"] == "not_started"


def test_produce_endpoint_is_idempotent_stub(client, api_session, monkeypatch) -> None:
    project = project_record()
    episode = episode_record(project.id)
    api_session.get.return_value = episode
    claim_id = uuid4()
    monkeypatch.setattr(
        "app.api.v1.episodes.reserve_idempotency_key",
        lambda *args, **kwargs: IdempotencyDecision(record_id=claim_id),
    )
    saved_response = MagicMock()
    monkeypatch.setattr(
        "app.api.v1.episodes.save_idempotency_response",
        saved_response,
    )
    headers = {"Idempotency-Key": "produce-test-key"}

    missing_key = client.post(f"/api/v1/episodes/{episode.id}/produce")
    assert missing_key.status_code == 422
    assert missing_key.json()["error"]["code"] == "VALIDATION_ERROR"

    accepted = client.post(f"/api/v1/episodes/{episode.id}/produce", headers=headers)
    assert accepted.status_code == 202
    assert accepted.json()["stub"] is True
    assert accepted.json()["dispatch_status"] == "not_started"
    saved_response.assert_called_once()

    replay_body = accepted.json()
    monkeypatch.setattr(
        "app.api.v1.episodes.reserve_idempotency_key",
        lambda *args, **kwargs: IdempotencyDecision(
            record_id=claim_id,
            response_snapshot=replay_body,
        ),
    )
    replay = client.post(f"/api/v1/episodes/{episode.id}/produce", headers=headers)
    assert replay.status_code == 202
    assert replay.json() == replay_body
    saved_response.assert_called_once()


def test_validation_and_not_found_errors_use_standard_envelope(client, api_session) -> None:
    invalid = client.post("/api/v1/projects", json={"slug": "missing-fields"})
    assert invalid.status_code == 422
    assert invalid.json()["error"]["code"] == "VALIDATION_ERROR"
    assert invalid.json()["error"]["request_id"] == invalid.headers["x-request-id"]

    api_session.get.return_value = None
    missing = client.get(f"/api/v1/projects/{uuid4()}")
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "PROJECT_NOT_FOUND"
    assert missing.json()["error"]["request_id"] == missing.headers["x-request-id"]


def test_openapi_lists_the_requested_core_routes(client) -> None:
    paths = client.get("/openapi.json").json()["paths"]

    expected_methods = {
        "/api/v1/projects": {"get", "post"},
        "/api/v1/projects/{project_id}": {"get"},
        "/api/v1/agents": {"get"},
        "/api/v1/agents/{code}": {"get"},
        "/api/v1/episodes": {"get", "post"},
        "/api/v1/episodes/{episode_id}": {"get"},
        "/api/v1/episodes/{episode_id}/artifacts": {"get"},
        "/api/v1/episodes/{episode_id}/produce": {"post"},
        "/api/v1/tasks/{task_id}": {"get"},
        "/api/v1/internal/agent-runs": {"post"},
        "/api/v1/internal/tasks/{task_id}/complete": {"post"},
        "/api/v1/internal/tasks/{task_id}/fail": {"post"},
    }

    assert {
        path: {method for method in paths[path] if method in {"get", "post"}}
        for path in expected_methods
    } == expected_methods
