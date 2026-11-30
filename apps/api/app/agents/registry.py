from app.agents.base import BaseAgent
from app.agents.models import AgentResponse, AgentTaskInput


class AgentRegistry:
    def __init__(self) -> None:
        self._by_code: dict[str, BaseAgent] = {}
        self._by_name: dict[str, BaseAgent] = {}

    def register(self, agent: BaseAgent) -> BaseAgent:
        code = self._normalize(agent.code)
        name = self._normalize(agent.name)
        if not code or not name:
            raise ValueError("Agent code and name must not be empty.")
        if (
            code in self._by_code
            or code in self._by_name
            or name in self._by_code
            or name in self._by_name
        ):
            raise ValueError(f"Agent code or name is already registered: {agent.code!r}.")

        self._by_code[code] = agent
        self._by_name[name] = agent
        return agent

    def get(self, identifier: str) -> BaseAgent:
        key = self._normalize(identifier)
        agent = self._by_code.get(key) or self._by_name.get(key)
        if agent is None:
            raise KeyError(f"No agent registered with code or name {identifier!r}.")
        return agent

    async def invoke(self, identifier: str, task: AgentTaskInput) -> AgentResponse:
        return await self.get(identifier).run(task)

    @staticmethod
    def _normalize(value: str) -> str:
        return value.strip().casefold()
