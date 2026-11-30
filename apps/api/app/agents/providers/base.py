from abc import ABC, abstractmethod

from pydantic import BaseModel

from app.agents.models import AgentResponse, AgentTaskInput


class LLMProvider(ABC):
    @abstractmethod
    async def generate(
        self,
        *,
        system_prompt: str,
        task: AgentTaskInput,
        response_schema: type[BaseModel],
    ) -> AgentResponse:
        raise NotImplementedError
