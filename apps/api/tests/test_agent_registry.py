import asyncio
from uuid import UUID

import pytest
from pydantic import BaseModel

from app.agents.base import BaseAgent
from app.agents.models import AgentResponse, AgentTaskInput, TokenUsage
from app.agents.prompt_manager import PromptManager
from app.agents.providers.base import LLMProvider
from app.agents.registry import AgentRegistry


class ExampleOutput(BaseModel):
    result: str


class ExampleProvider(LLMProvider):
    async def generate(
        self,
        *,
        system_prompt: str,
        task: AgentTaskInput,
        response_schema: type[BaseModel],
    ) -> AgentResponse:
        del system_prompt, task
        output = response_schema.model_validate({"result": "agent ran"})
        return AgentResponse(
            output=output.model_dump(mode="json"),
            provider="test",
            model="test-model",
            usage=TokenUsage(input_tokens=2, output_tokens=3, total_tokens=5),
        )


class ExampleAgent(BaseAgent):
    @property
    def code(self) -> str:
        return "example-agent"

    @property
    def name(self) -> str:
        return "Example Agent"

    @property
    def output_schema(self) -> type[BaseModel]:
        return ExampleOutput


def test_registry_resolves_and_invokes_agent_by_code_or_name(tmp_path) -> None:
    prompt_dir = tmp_path / "example-agent"
    prompt_dir.mkdir()
    (prompt_dir / "v1.md").write_text("Produce a structured result.", encoding="utf-8")

    agent = ExampleAgent(
        provider=ExampleProvider(),
        prompt_manager=PromptManager(tmp_path),
    )
    registry = AgentRegistry()
    registry.register(agent)
    task = AgentTaskInput(
        task_id=UUID("1bdf4b4d-9752-4c7a-b2c4-5c0d0cc38b79"),
        agent_code="example-agent",
        input_data={"topic": "test"},
    )

    by_code = asyncio.run(registry.invoke("example-agent", task))
    by_name = asyncio.run(registry.invoke("EXAMPLE AGENT", task))

    assert by_code.output == {"result": "agent ran"}
    assert by_code.prompt_hash is not None
    assert by_name.output == by_code.output
    assert registry.get("Example Agent") is agent


def test_registry_rejects_duplicate_code_or_name() -> None:
    registry = AgentRegistry()
    registry.register(ExampleAgent(provider=ExampleProvider()))

    with pytest.raises(ValueError, match="already registered"):
        registry.register(ExampleAgent(provider=ExampleProvider()))


def test_agent_rejects_task_for_a_different_agent() -> None:
    agent = ExampleAgent(provider=ExampleProvider())
    task = AgentTaskInput(
        task_id=UUID("1bdf4b4d-9752-4c7a-b2c4-5c0d0cc38b79"),
        agent_code="another-agent",
    )

    with pytest.raises(ValueError, match="does not match"):
        asyncio.run(agent.run(task))
