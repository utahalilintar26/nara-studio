from decimal import Decimal
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ProduceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    production_brief: str | None = None


class InternalAgentRunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    task_id: UUID | None = None
    episode_id: UUID | None = None
    agent_id: UUID | None = None
    agent_code: str | None = Field(
        default=None,
        min_length=1,
        max_length=64,
        pattern=r"^[a-z0-9][a-z0-9_-]*$",
    )
    input_data: dict[str, Any] = Field(default_factory=dict)
    retry_of_run_id: UUID | None = None
    revision_cycle: int = Field(default=0, ge=0, le=3)
    provider: str | None = Field(default=None, max_length=64)
    model: str | None = Field(default=None, max_length=128)
    prompt_version: str = Field(default="v1", max_length=32, pattern=r"^v[1-9][0-9]*$")

    @model_validator(mode="after")
    def validate_execution_target(self) -> "InternalAgentRunRequest":
        if (self.task_id is None) == (self.episode_id is None):
            raise ValueError("Provide exactly one of task_id or episode_id.")
        if self.episode_id is not None and self.agent_id is None and self.agent_code is None:
            raise ValueError("agent_id or agent_code is required when using episode_id.")
        if (self.provider is None) != (self.model is None):
            raise ValueError("provider and model must be supplied together.")
        if self.retry_of_run_id is not None and self.revision_cycle > 0:
            raise ValueError("A technical retry cannot also be a QC revision.")
        return self


class AgentRunResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["Completed"] = "Completed"
    task_id: UUID
    episode_id: UUID
    agent_run_id: UUID
    artifact_ids: list[UUID]
    provider: str
    model: str
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    estimated_cost: Decimal = Field(ge=0)
    cost_currency: str = Field(min_length=3, max_length=3)


class InternalTaskCompleteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    result: dict[str, Any] | None = None


class InternalTaskFailRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    error_message: str = Field(min_length=1, max_length=4000)


class AcceptedStubResponse(BaseModel):
    status: Literal["accepted"] = "accepted"
    stub: Literal[True] = True
    resource_id: UUID
    dispatch_status: Literal["not_started"] = "not_started"
    message: str
