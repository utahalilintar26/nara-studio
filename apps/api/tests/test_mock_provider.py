import asyncio
from uuid import UUID

import pytest
from pydantic import BaseModel

from app.agents.models import AgentTaskInput
from app.agents.providers.mock import MockLLMProvider


class ExampleOutput(BaseModel):
    result: str


def test_mock_provider_returns_validated_structured_output() -> None:
    response = asyncio.run(
        MockLLMProvider().generate(
            system_prompt="test prompt",
            task=AgentTaskInput(
                task_id=UUID("1bdf4b4d-9752-4c7a-b2c4-5c0d0cc38b79"),
                agent_code="example-agent",
            ),
            response_schema=ExampleOutput,
        )
    )

    assert response.output == {"result": "Mock response"}
    assert response.provider == "mock"
    assert response.usage.input_tokens is None


def test_mock_provider_rejects_output_that_does_not_match_schema() -> None:
    provider = MockLLMProvider({"unexpected": "field"})

    with pytest.raises(ValueError):
        asyncio.run(
            provider.generate(
                system_prompt="test prompt",
                task=AgentTaskInput(
                    task_id=UUID("1bdf4b4d-9752-4c7a-b2c4-5c0d0cc38b79"),
                    agent_code="example-agent",
                ),
                response_schema=ExampleOutput,
            )
        )
