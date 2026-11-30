from abc import ABC, abstractmethod

from pydantic import BaseModel

from app.agents.models import AgentResponse, AgentTaskInput
from app.agents.prompt_manager import PromptManager
from app.agents.providers.base import LLMProvider


class BaseAgent(ABC):
    def __init__(
        self,
        *,
        provider: LLMProvider,
        prompt_manager: PromptManager | None = None,
    ) -> None:
        self._provider = provider
        self._prompt_manager = prompt_manager or PromptManager()

    @property
    @abstractmethod
    def code(self) -> str:
        raise NotImplementedError

    @property
    @abstractmethod
    def name(self) -> str:
        raise NotImplementedError

    @property
    @abstractmethod
    def output_schema(self) -> type[BaseModel]:
        raise NotImplementedError

    async def run(self, task: AgentTaskInput) -> AgentResponse:
        if task.agent_code.casefold() != self.code.casefold():
            raise ValueError(
                f"Task agent_code '{task.agent_code}' does not match agent '{self.code}'."
            )

        prompt = self._prompt_manager.load(self.code, task.prompt_version)
        response = await self._provider.generate(
            system_prompt=prompt.content,
            task=task,
            response_schema=self.output_schema,
        )
        validated_output = self.output_schema.model_validate(response.output)
        return response.model_copy(
            update={
                "output": validated_output.model_dump(mode="json"),
                "prompt_hash": prompt.sha256,
            }
        )
