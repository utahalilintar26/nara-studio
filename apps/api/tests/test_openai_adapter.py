import asyncio
from types import SimpleNamespace
from typing import Any
from uuid import UUID

from pydantic import BaseModel, SecretStr

from app.agents.models import AgentTaskInput
from app.agents.providers import openai as openai_module
from app.agents.providers.openai import OpenAIAdapter
from app.core.config import Settings


class ExampleOutput(BaseModel):
    result: str


class FakeCompletions:
    def __init__(self, responses: list[Any]) -> None:
        self.responses = responses
        self.calls: list[dict[str, Any]] = []

    async def parse(self, **kwargs: Any) -> Any:
        self.calls.append(kwargs)
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


def _completion(result: str = "structured result") -> SimpleNamespace:
    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    parsed=ExampleOutput(result=result),
                    refusal=None,
                )
            )
        ],
        model="test-model",
        usage=SimpleNamespace(prompt_tokens=5, completion_tokens=7, total_tokens=12),
    )


def test_openai_adapter_reads_key_configures_timeout_and_records_usage(monkeypatch) -> None:
    completions = FakeCompletions([_completion()])
    client = SimpleNamespace(chat=SimpleNamespace(completions=completions))
    created_clients: list[dict[str, Any]] = []

    def create_client(**kwargs: Any) -> Any:
        created_clients.append(kwargs)
        return client

    monkeypatch.setattr(
        openai_module,
        "get_settings",
        lambda: Settings(
            database_url="postgresql://test",
            openai_api_key=SecretStr("environment-key"),
        ),
    )
    monkeypatch.setattr(openai_module, "AsyncOpenAI", create_client)

    adapter = OpenAIAdapter(model="test-model", timeout_seconds=4.5)
    response = asyncio.run(
        adapter.generate(
            system_prompt="Return a result.",
            task=AgentTaskInput(
                task_id=UUID("1bdf4b4d-9752-4c7a-b2c4-5c0d0cc38b79"),
                agent_code="example-agent",
                input_data={"value": 1},
            ),
            response_schema=ExampleOutput,
        )
    )

    assert created_clients == [{"api_key": "environment-key", "timeout": 4.5, "max_retries": 0}]
    assert response.output == {"result": "structured result"}
    assert response.usage.input_tokens == 5
    assert response.usage.output_tokens == 7
    assert response.usage.total_tokens == 12
    assert completions.calls[0]["response_format"] is ExampleOutput


def test_openai_adapter_performs_at_most_three_retries(monkeypatch) -> None:
    class TemporaryConnectionError(Exception):
        pass

    completions = FakeCompletions(
        [
            TemporaryConnectionError("temporary"),
            TemporaryConnectionError("temporary"),
            TemporaryConnectionError("temporary"),
            _completion(),
        ]
    )
    client = SimpleNamespace(chat=SimpleNamespace(completions=completions))
    monkeypatch.setattr(openai_module, "APIConnectionError", TemporaryConnectionError)

    adapter = OpenAIAdapter(
        model="test-model",
        client=client,
        retry_base_delay_seconds=0,
    )
    response = asyncio.run(
        adapter.generate(
            system_prompt="Return a result.",
            task=AgentTaskInput(
                task_id=UUID("1bdf4b4d-9752-4c7a-b2c4-5c0d0cc38b79"),
                agent_code="example-agent",
            ),
            response_schema=ExampleOutput,
        )
    )

    assert len(completions.calls) == 4
    assert response.output == {"result": "structured result"}


def test_openai_adapter_rejects_missing_api_key(monkeypatch) -> None:
    monkeypatch.setattr(
        openai_module,
        "get_settings",
        lambda: Settings(database_url="postgresql://test"),
    )

    adapter = OpenAIAdapter(model="test-model")

    try:
        asyncio.run(
            adapter.generate(
                system_prompt="Return a result.",
                task=AgentTaskInput(
                    task_id=UUID("1bdf4b4d-9752-4c7a-b2c4-5c0d0cc38b79"),
                    agent_code="example-agent",
                ),
                response_schema=ExampleOutput,
            )
        )
    except openai_module.ProviderConfigurationError as error:
        assert "OPENAI_API_KEY" in str(error)
    else:
        raise AssertionError("Missing OPENAI_API_KEY should be rejected.")
