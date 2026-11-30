from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ProduceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    production_brief: str | None = None


class InternalAgentRunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    task_id: UUID
    agent_id: UUID
    retry_of_run_id: UUID | None = None
    revision_cycle: int = Field(default=0, ge=0, le=3)
    provider: str | None = Field(default=None, max_length=64)
    model: str | None = Field(default=None, max_length=128)
    prompt_version: str | None = Field(default=None, max_length=32)
    prompt_hash: str | None = Field(default=None, min_length=64, max_length=64)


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
