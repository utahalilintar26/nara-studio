from collections.abc import Callable
from datetime import UTC, datetime
from decimal import ROUND_HALF_UP, Decimal
from uuid import UUID

from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.agents.implementations import artifact_contents_for_agent, build_agent_registry
from app.agents.models import AgentTaskInput
from app.agents.providers.base import LLMProvider
from app.agents.providers.openai import LLMProviderError
from app.core.errors import APIException
from app.models import Agent, AgentRun, AIPricing, Artifact, CostLog, Episode, Project, Task
from app.schemas.internal import AgentRunResponse, InternalAgentRunRequest

ProviderFactory = Callable[[str, str], LLMProvider]


class AgentExecutionFailure(RuntimeError):
    def __init__(self, agent_run_id: UUID) -> None:
        super().__init__("The agent execution failed.")
        self.agent_run_id = agent_run_id


class MissingTokenUsageError(ValueError):
    pass


async def execute_agent_run(
    session: Session,
    payload: InternalAgentRunRequest,
    provider_factory: ProviderFactory,
) -> AgentRunResponse:
    task, episode, agent = _resolve_target(session, payload)
    if agent.status != "Active":
        raise APIException(409, "AGENT_INACTIVE", "The requested agent is not active.")

    _validate_task_run(session, task, agent, payload)
    provider_name, model_name = _resolve_provider_model(agent, payload)
    started_at = datetime.now(UTC)
    pricing = _find_pricing(session, provider_name, model_name, started_at)
    provider = provider_factory(provider_name, model_name)
    registry = build_agent_registry(provider)

    try:
        runtime_agent = registry.get(agent.code)
    except KeyError as error:
        raise APIException(
            422,
            "AGENT_RUNTIME_UNAVAILABLE",
            f"No runtime implementation is registered for agent '{agent.code}'.",
        ) from error

    pricing_snapshot = _pricing_snapshot(pricing)
    run = AgentRun(
        task_id=task.id,
        agent_id=agent.id,
        retry_of_run_id=payload.retry_of_run_id,
        provider=provider_name,
        model=model_name,
        status="In Progress",
        revision_cycle=payload.revision_cycle,
        prompt_version=payload.prompt_version,
        pricing_snapshot=pricing_snapshot,
        started_at=started_at,
    )
    task.status = "In Progress"
    task.started_at = started_at
    task.completed_at = None
    session.add(run)
    session.flush()

    project = session.get(Project, episode.project_id)
    if project is None:
        raise APIException(404, "PROJECT_NOT_FOUND", "Episode project not found.")

    task_input_data = dict(task.input_data or {})
    task_input_data.update(payload.input_data)
    task_input = AgentTaskInput(
        task_id=task.id,
        agent_code=agent.code,
        prompt_version=payload.prompt_version,
        input_data=task_input_data,
        context={
            "episode": {
                "id": str(episode.id),
                "title": episode.title,
                "synopsis": episode.synopsis,
                "production_brief": episode.production_brief,
                "content_format": episode.content_format,
                "target_duration_seconds": episode.target_duration_seconds,
            },
            "project": {
                "name": project.name,
                "language": project.language,
                "visual_style": project.visual_style,
                "target_audience": project.target_audience,
                "content_format": project.content_format,
            },
        },
    )

    try:
        agent_response = await registry.invoke(agent.code, task_input)
        input_tokens = agent_response.usage.input_tokens
        output_tokens = agent_response.usage.output_tokens
        if input_tokens is None or output_tokens is None:
            raise MissingTokenUsageError("Provider response did not include token usage.")

        output_model = runtime_agent.output_schema.model_validate(agent_response.output)
        artifact_specs = artifact_contents_for_agent(agent.code, output_model)
    except (
        LLMProviderError,
        MissingTokenUsageError,
        ValidationError,
        ValueError,
        FileNotFoundError,
    ) as error:
        failed_at = datetime.now(UTC)
        run.status = "Failed"
        run.error_message = type(error).__name__
        run.completed_at = failed_at
        task.status = "Failed"
        task.completed_at = failed_at
        session.flush()
        raise AgentExecutionFailure(run.id) from error

    estimated_cost = _calculate_cost(pricing, input_tokens, output_tokens)
    run.status = "Completed"
    run.prompt_hash = agent_response.prompt_hash
    run.input_tokens = input_tokens
    run.output_tokens = output_tokens
    run.estimated_cost = estimated_cost
    run.cost_currency = pricing.currency
    run.completed_at = datetime.now(UTC)

    artifact_ids: list[UUID] = []
    for artifact_type, content in artifact_specs:
        current_version = session.scalar(
            select(func.max(Artifact.version)).where(
                Artifact.episode_id == episode.id,
                Artifact.artifact_type == artifact_type,
            )
        )
        artifact = Artifact(
            episode_id=episode.id,
            agent_run_id=run.id,
            agent_id=agent.id,
            artifact_type=artifact_type,
            version=(current_version or 0) + 1,
            content=content,
            approval_status="Draft",
        )
        session.add(artifact)
        session.flush()
        artifact_ids.append(artifact.id)

    session.add(
        CostLog(
            episode_id=episode.id,
            agent_run_id=run.id,
            agent_id=agent.id,
            provider=provider_name,
            model=model_name,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            amount=estimated_cost,
            currency=pricing.currency,
        )
    )
    task.status = "Completed"
    task.completed_at = run.completed_at
    session.flush()

    return AgentRunResponse(
        task_id=task.id,
        episode_id=episode.id,
        agent_run_id=run.id,
        artifact_ids=artifact_ids,
        provider=provider_name,
        model=model_name,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        estimated_cost=estimated_cost,
        cost_currency=pricing.currency,
    )


def _resolve_target(
    session: Session,
    payload: InternalAgentRunRequest,
) -> tuple[Task, Episode, Agent]:
    if payload.task_id is not None:
        task = session.get(Task, payload.task_id)
        if task is None:
            raise APIException(404, "TASK_NOT_FOUND", "Task not found.")
        episode = session.get(Episode, task.episode_id)
        agent = session.get(Agent, task.agent_id)
        if episode is None:
            raise APIException(404, "EPISODE_NOT_FOUND", "Task episode not found.")
        if agent is None:
            raise APIException(404, "AGENT_NOT_FOUND", "Task agent not found.")
        if payload.agent_id is not None and payload.agent_id != agent.id:
            raise APIException(409, "TASK_AGENT_MISMATCH", "Task does not belong to this agent.")
        if payload.agent_code is not None and payload.agent_code != agent.code:
            raise APIException(409, "TASK_AGENT_MISMATCH", "Task does not belong to this agent.")
        return task, episode, agent

    episode = session.get(Episode, payload.episode_id)
    if episode is None:
        raise APIException(404, "EPISODE_NOT_FOUND", "Episode not found.")

    agent_by_id = session.get(Agent, payload.agent_id) if payload.agent_id is not None else None
    agent_by_code = (
        session.scalar(select(Agent).where(Agent.code == payload.agent_code))
        if payload.agent_code is not None
        else None
    )
    agent = agent_by_id or agent_by_code
    if agent is None:
        raise APIException(404, "AGENT_NOT_FOUND", "Agent not found.")
    if agent_by_id is not None and agent_by_code is not None and agent_by_id.id != agent_by_code.id:
        raise APIException(409, "AGENT_ID_CODE_MISMATCH", "agent_id and agent_code do not match.")

    max_sequence = session.scalar(
        select(func.max(Task.sequence_no)).where(Task.episode_id == episode.id)
    )
    task = Task(
        episode_id=episode.id,
        agent_id=agent.id,
        task_type=agent.code,
        sequence_no=(max_sequence if max_sequence is not None else -1) + 1,
        status="Pending",
        input_data=payload.input_data,
    )
    session.add(task)
    session.flush()
    return task, episode, agent


def _validate_task_run(
    session: Session,
    task: Task,
    agent: Agent,
    payload: InternalAgentRunRequest,
) -> None:
    if task.status in {"In Progress", "Cancelled", "Needs Human Review"}:
        raise APIException(
            409, "TASK_NOT_RUNNABLE", f"Task status '{task.status}' is not runnable."
        )

    if payload.retry_of_run_id is not None:
        previous_run = session.get(AgentRun, payload.retry_of_run_id)
        if (
            previous_run is None
            or previous_run.task_id != task.id
            or previous_run.agent_id != agent.id
            or previous_run.status != "Failed"
        ):
            raise APIException(
                409,
                "INVALID_RETRY_RUN",
                "A technical retry must reference a failed run for the same task and agent.",
            )
    elif task.status == "Failed":
        raise APIException(
            409,
            "RETRY_RUN_REQUIRED",
            "A failed task requires retry_of_run_id for another technical attempt.",
        )

    if payload.revision_cycle > 0:
        latest_cycle = session.scalar(
            select(func.max(AgentRun.revision_cycle)).where(
                AgentRun.task_id == task.id,
                AgentRun.agent_id == agent.id,
            )
        )
        if latest_cycle is None or payload.revision_cycle != latest_cycle + 1:
            raise APIException(
                409,
                "INVALID_REVISION_CYCLE",
                "A revision must follow the latest run and use the next cycle, up to three.",
            )
    elif task.status == "Completed":
        raise APIException(
            409,
            "TASK_ALREADY_COMPLETED",
            "A completed task requires an explicit QC revision cycle to run again.",
        )


def _resolve_provider_model(agent: Agent, payload: InternalAgentRunRequest) -> tuple[str, str]:
    config = agent.config or {}
    configured_provider = config.get("provider")
    configured_model = config.get("model")
    provider = payload.provider or configured_provider
    model = payload.model or configured_model
    if not isinstance(provider, str) or not provider.strip():
        raise APIException(
            422,
            "AGENT_PROVIDER_NOT_CONFIGURED",
            "Configure a provider on the agent or include provider in the request.",
        )
    if not isinstance(model, str) or not model.strip():
        raise APIException(
            422,
            "AGENT_MODEL_NOT_CONFIGURED",
            "Configure a model on the agent or include model in the request.",
        )
    return provider.strip().casefold(), model.strip()


def _find_pricing(
    session: Session,
    provider: str,
    model: str,
    effective_at: datetime,
) -> AIPricing:
    pricing = session.scalar(
        select(AIPricing)
        .where(
            AIPricing.provider == provider,
            AIPricing.model == model,
            AIPricing.effective_from <= effective_at,
        )
        .order_by(AIPricing.effective_from.desc())
        .limit(1)
    )
    if pricing is None:
        raise APIException(
            422,
            "AI_PRICING_NOT_CONFIGURED",
            f"No effective ai_pricing row exists for provider '{provider}' and model '{model}'.",
        )
    return pricing


def _pricing_snapshot(pricing: AIPricing) -> dict[str, object]:
    return {
        "pricing_id": str(pricing.id),
        "provider": pricing.provider,
        "model": pricing.model,
        "input_per_1k": str(pricing.input_per_1k),
        "output_per_1k": str(pricing.output_per_1k),
        "currency": pricing.currency,
        "effective_from": pricing.effective_from.isoformat(),
    }


def _calculate_cost(pricing: AIPricing, input_tokens: int, output_tokens: int) -> Decimal:
    raw_amount = (
        Decimal(input_tokens) * pricing.input_per_1k
        + Decimal(output_tokens) * pricing.output_per_1k
    ) / Decimal(1000)
    return raw_amount.quantize(Decimal("0.00000001"), rounding=ROUND_HALF_UP)
