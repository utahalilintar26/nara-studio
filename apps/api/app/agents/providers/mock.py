from collections.abc import Mapping
from typing import Any

from pydantic import BaseModel

from app.agents.models import AgentResponse, AgentTaskInput, TokenUsage
from app.agents.providers.base import LLMProvider


class MockLLMProvider(LLMProvider):
    def __init__(
        self,
        response: BaseModel | Mapping[str, Any] | None = None,
        *,
        model: str = "mock",
        usage: TokenUsage | None = None,
    ) -> None:
        self._response = response if response is not None else {"result": "Mock response"}
        self._model = model
        self._usage = usage or TokenUsage(input_tokens=0, output_tokens=0, total_tokens=0)

    async def generate(
        self,
        *,
        system_prompt: str,
        task: AgentTaskInput,
        response_schema: type[BaseModel],
    ) -> AgentResponse:
        del system_prompt, task
        payload = (
            self._response.model_dump(mode="python")
            if isinstance(self._response, BaseModel)
            else dict(self._response)
        )
        parsed_output = response_schema.model_validate(payload)
        return AgentResponse(
            output=parsed_output.model_dump(mode="json"),
            provider="mock",
            model=self._model,
            usage=self._usage.model_copy(),
        )
