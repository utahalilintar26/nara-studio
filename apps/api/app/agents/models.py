from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

JsonObject = dict[str, Any]


class AgentTaskInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    task_id: UUID
    agent_code: str = Field(
        min_length=1,
        max_length=64,
        pattern=r"^[a-z0-9][a-z0-9_-]*$",
    )
    prompt_version: str = Field(default="v1", pattern=r"^v[1-9][0-9]*$")
    input_data: JsonObject = Field(default_factory=dict)
    context: JsonObject = Field(default_factory=dict)


class AgentOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    result: str = Field(min_length=1)


class TokenUsage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)
    total_tokens: int | None = Field(default=None, ge=0)


class AgentResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    output: JsonObject
    provider: str = Field(min_length=1)
    model: str = Field(min_length=1)
    usage: TokenUsage = Field(default_factory=TokenUsage)
    prompt_hash: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")
