from datetime import UTC, datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy import ARRAY, create_engine, event, func, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from sqlalchemy.sql.elements import TextClause

from app.agents.models import TokenUsage
from app.agents.providers.mock import MockLLMProvider
from app.api.dependencies import get_db_session, get_provider_factory
from app.db.base import Base
from app.main import app
from app.models import (
    Agent,
    AgentRun,
    AIPricing,
    Artifact,
    CostLog,
    Episode,
    IdempotencyKey,
    Project,
    Task,
    World,
)
from app.services.idempotency import IdempotencyDecision


@compiles(JSONB, "sqlite")
def compile_jsonb_for_sqlite(_type, _compiler, **_kw):
    return "JSON"


@compiles(ARRAY, "sqlite")
def compile_array_for_sqlite(_type, _compiler, **_kw):
    return "JSON"


@compiles(TextClause, "sqlite")
def compile_text_for_sqlite(element, compiler, **kw):
    return compiler.visit_textclause(element, **kw).replace("::jsonb", "")


SCRIPTWRITER_OUTPUT = {
    "title": "Test episode",
    "logline": "A concise test logline.",
    "synopsis": "A concise test synopsis.",
    "conflict": "A test conflict.",
    "resolution": "A test resolution.",
    "scenes": [
        {
            "scene_number": 1,
            "setting": "Test setting",
            "action": "The scene demonstrates the pipeline.",
            "dialogue": [],
        }
    ],
    "estimated_duration_seconds": 60,
}

STUDIO_DIRECTOR_OUTPUT = {
    "episode_understanding": "The episode request is ready for staged production.",
    "workflow_steps": [
        {
            "sequence": 1,
            "agent_code": "creative_director",
            "objective": "Define the episode's creative direction.",
            "required_inputs": ["production_brief"],
        }
    ],
}

INPUT_TOKEN_COUNT = 125
OUTPUT_TOKEN_COUNT = 250
MOCK_USAGE = TokenUsage(
    input_tokens=INPUT_TOKEN_COUNT,
    output_tokens=OUTPUT_TOKEN_COUNT,
    total_tokens=INPUT_TOKEN_COUNT + OUTPUT_TOKEN_COUNT,
)


@pytest.fixture
def agent_run_context(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    event.listen(
        engine,
        "connect",
        lambda connection, _record: connection.execute("PRAGMA foreign_keys=ON"),
    )
    tables = [
        Project.__table__,
        Agent.__table__,
        World.__table__,
        Episode.__table__,
        Task.__table__,
        AgentRun.__table__,
        Artifact.__table__,
        CostLog.__table__,
        AIPricing.__table__,
        IdempotencyKey.__table__,
    ]
    Base.metadata.create_all(engine, tables=tables)

    project_id = uuid4()
    episode_id = uuid4()
    task_id = uuid4()
    scriptwriter_id = uuid4()
    studio_director_id = uuid4()
    now = datetime.now(UTC)
    with Session(engine) as session:
        session.add_all(
            [
                Project(
                    id=project_id,
                    slug="agent-run-test",
                    name="Agent Run Test",
                    language="Bahasa Indonesia",
                    visual_style="Reference only",
                    target_audience="General",
                    content_format="Shorts",
                    content_type="Animation",
                    status="Active",
                    creative_config={},
                ),
                Agent(
                    id=scriptwriter_id,
                    code="scriptwriter",
                    name="Scriptwriter",
                    role="Writes scripts.",
                    status="Active",
                    config={},
                ),
                Agent(
                    id=studio_director_id,
                    code="studio_director",
                    name="Studio Director",
                    role="Plans production steps.",
                    status="Active",
                    config={},
                ),
                AIPricing(
                    provider="mock",
                    model="test-model",
                    input_per_1k=Decimal("0.01000000"),
                    output_per_1k=Decimal("0.02000000"),
                    currency="USD",
                    effective_from=now - timedelta(days=1),
                    pricing_data={},
                ),
            ]
        )
        session.flush()
        session.add(
            Episode(
                id=episode_id,
                project_id=project_id,
                episode_number=1,
                title="Agent Run Test Episode",
                synopsis="An integration test episode.",
                production_brief="Verify the agent execution persistence path.",
                content_format="Shorts",
                status="Draft",
            )
        )
        session.flush()
        session.add(
            Task(
                id=task_id,
                episode_id=episode_id,
                agent_id=scriptwriter_id,
                task_type="scriptwriter",
                sequence_no=0,
                status="Pending",
                input_data={"idea": "An integration-test idea."},
            )
        )
        session.commit()

    app.dependency_overrides.clear()

    def override_db_session():
        with Session(engine, expire_on_commit=False) as session:
            yield session

    app.dependency_overrides[get_db_session] = override_db_session
    monkeypatch.setattr(
        "app.api.dependencies.get_settings",
        lambda: SimpleNamespace(internal_api_key=SecretStr("integration-key")),
    )

    response_cache: dict[str, dict[str, object]] = {}
    idempotency_record_ids: dict[str, UUID] = {}

    def reserve_key(_session, *, key, endpoint, payload):
        del endpoint, payload
        record_id = idempotency_record_ids.setdefault(key, uuid4())
        return IdempotencyDecision(
            record_id=record_id,
            response_snapshot=response_cache.get(key),
        )

    def save_response(session, *, record_id, response_snapshot):
        key = next(key for key, value in idempotency_record_ids.items() if value == record_id)
        session.commit()
        response_cache[key] = response_snapshot

    monkeypatch.setattr("app.api.v1.internal.reserve_idempotency_key", reserve_key)
    monkeypatch.setattr("app.api.v1.internal.save_idempotency_response", save_response)

    with TestClient(app) as client:
        yield {
            "client": client,
            "engine": engine,
            "episode_id": episode_id,
            "task_id": task_id,
            "scriptwriter_id": scriptwriter_id,
            "studio_director_id": studio_director_id,
            "response_cache": response_cache,
        }

    app.dependency_overrides.clear()
    engine.dispose()


def _set_mock_provider(response, usage=MOCK_USAGE):
    def provider_factory():
        return lambda _provider, model: MockLLMProvider(
            response=response,
            model=model,
            usage=usage,
        )

    app.dependency_overrides[get_provider_factory] = provider_factory


def _request_headers(idempotency_key: str) -> dict[str, str]:
    return {
        "X-Internal-Key": "integration-key",
        "Idempotency-Key": idempotency_key,
    }


def test_internal_agent_run_persists_run_artifact_cost_and_replays_idempotently(
    agent_run_context,
) -> None:
    _set_mock_provider(SCRIPTWRITER_OUTPUT)
    payload = {
        "task_id": str(agent_run_context["task_id"]),
        "agent_id": str(agent_run_context["scriptwriter_id"]),
        "provider": "mock",
        "model": "test-model",
    }
    headers = _request_headers("script-run-once")

    response = agent_run_context["client"].post(
        "/api/v1/internal/agent-runs",
        json=payload,
        headers=headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "Completed"
    assert body["task_id"] == str(agent_run_context["task_id"])
    assert len(body["artifact_ids"]) == 1
    run_id = UUID(body["agent_run_id"])
    artifact_id = UUID(body["artifact_ids"][0])

    with Session(agent_run_context["engine"]) as session:
        run = session.get(AgentRun, run_id)
        artifact = session.get(Artifact, artifact_id)
        cost_log = session.scalar(select(CostLog).where(CostLog.agent_run_id == run_id))
        task = session.get(Task, agent_run_context["task_id"])

        assert run is not None
        assert run.status == "Completed"
        assert run.prompt_version == "v1"
        assert len(run.prompt_hash) == 64
        assert run.input_tokens == INPUT_TOKEN_COUNT
        assert run.output_tokens == OUTPUT_TOKEN_COUNT
        assert run.pricing_snapshot["model"] == "test-model"
        assert run.estimated_cost == Decimal("0.00625000")
        assert artifact is not None
        assert artifact.episode_id == agent_run_context["episode_id"]
        assert artifact.agent_id == agent_run_context["scriptwriter_id"]
        assert artifact.artifact_type == "Episode Script"
        assert artifact.content["logline"] == SCRIPTWRITER_OUTPUT["logline"]
        assert cost_log is not None
        assert cost_log.input_tokens == INPUT_TOKEN_COUNT
        assert cost_log.output_tokens == OUTPUT_TOKEN_COUNT
        assert cost_log.amount == Decimal("0.00625000")
        assert cost_log.currency == "USD"
        assert task is not None
        assert task.status == "Completed"

        assert session.scalar(select(func.count()).select_from(AgentRun)) == 1
        assert session.scalar(select(func.count()).select_from(Artifact)) == 1
        assert session.scalar(select(func.count()).select_from(CostLog)) == 1

    replay = agent_run_context["client"].post(
        "/api/v1/internal/agent-runs",
        json=payload,
        headers=headers,
    )
    assert replay.status_code == 200
    assert replay.json() == body


def test_internal_agent_run_can_create_a_task_from_episode_id(agent_run_context) -> None:
    _set_mock_provider(STUDIO_DIRECTOR_OUTPUT)
    response = agent_run_context["client"].post(
        "/api/v1/internal/agent-runs",
        json={
            "episode_id": str(agent_run_context["episode_id"]),
            "agent_code": "studio_director",
            "provider": "mock",
            "model": "test-model",
            "input_data": {"request": "plan the episode"},
        },
        headers=_request_headers("director-run-once"),
    )

    assert response.status_code == 200
    body = response.json()
    assert len(body["artifact_ids"]) == 1
    assert body["task_id"] != str(agent_run_context["task_id"])

    with Session(agent_run_context["engine"]) as session:
        task = session.get(Task, UUID(body["task_id"]))
        artifact = session.get(Artifact, UUID(body["artifact_ids"][0]))
        assert task is not None
        assert task.episode_id == agent_run_context["episode_id"]
        assert task.agent_id == agent_run_context["studio_director_id"]
        assert task.task_type == "studio_director"
        assert task.status == "Completed"
        assert artifact is not None
        assert artifact.artifact_type == "Production Brief"
        assert artifact.content["workflow_steps"][0]["agent_code"] == "creative_director"


def test_internal_agent_run_requires_a_pricing_row_before_calling_provider(
    agent_run_context,
) -> None:
    provider_calls = 0

    def provider_factory():
        def create_provider(_provider, _model):
            nonlocal provider_calls
            provider_calls += 1
            return MockLLMProvider(response=SCRIPTWRITER_OUTPUT, model="test-model")

        return create_provider

    app.dependency_overrides[get_provider_factory] = provider_factory
    with Session(agent_run_context["engine"]) as session:
        pricing = session.scalar(
            select(AIPricing).where(
                AIPricing.provider == "mock",
                AIPricing.model == "test-model",
            )
        )
        assert pricing is not None
        session.delete(pricing)
        session.commit()

    response = agent_run_context["client"].post(
        "/api/v1/internal/agent-runs",
        json={
            "task_id": str(agent_run_context["task_id"]),
            "agent_id": str(agent_run_context["scriptwriter_id"]),
            "provider": "mock",
            "model": "test-model",
        },
        headers=_request_headers("no-pricing"),
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "AI_PRICING_NOT_CONFIGURED"
    assert provider_calls == 0
    with Session(agent_run_context["engine"]) as session:
        assert session.scalar(select(func.count()).select_from(AgentRun)) == 0
