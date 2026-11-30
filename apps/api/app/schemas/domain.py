from datetime import datetime
from decimal import Decimal
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

ProjectStatus = Literal["Draft", "Active", "Archived"]
AgentStatus = Literal["Active", "Inactive"]
CanonStatus = Literal["Draft", "Approved", "Archived"]
EpisodeStatus = Literal[
    "Draft",
    "Queued",
    "In Production",
    "Waiting for Review",
    "Needs Revision",
    "QC Passed",
    "Completed",
    "Failed",
    "Archived",
]
EpisodeFormat = Literal["Shorts", "Long-form"]
TaskStatus = Literal[
    "Pending",
    "Queued",
    "In Progress",
    "Completed",
    "Failed",
    "Needs Human Review",
    "Cancelled",
]
AgentRunStatus = Literal["Queued", "In Progress", "Completed", "Failed", "Needs Human Review"]
ArtifactType = Literal[
    "Production Brief",
    "Creative Direction",
    "Story Concept",
    "Episode Script",
    "Character Design",
    "Storyboard",
    "Image Prompt",
    "Video Prompt",
    "QC Report",
]
ArtifactApprovalStatus = Literal[
    "Draft",
    "Pending Review",
    "Approved",
    "Needs Revision",
    "Archived",
]
AssetCategory = Literal[
    "Character Images",
    "Environment Images",
    "Storyboard Images",
    "Generated Images",
    "Generated Videos",
    "Audio",
    "Voice References",
    "Other Production Assets",
]
UsageRightsStatus = Literal["Unknown", "Pending Review", "Approved", "Restricted", "Expired"]
WorkflowOrigin = Literal["backend", "n8n"]
JsonObject = dict[str, Any]


class ProjectFields(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    slug: str = Field(min_length=1, max_length=80)
    name: str = Field(min_length=1, max_length=160)
    description: str | None = None
    language: str = Field(min_length=1, max_length=40)
    visual_style: str = Field(min_length=1, max_length=80)
    target_audience: str = Field(min_length=1, max_length=80)
    content_format: str = Field(min_length=1, max_length=80)
    content_type: str = Field(min_length=1, max_length=40)
    world_concept: str | None = None
    status: ProjectStatus = "Draft"
    creative_config: JsonObject = Field(default_factory=dict)


class ProjectCreate(ProjectFields):
    pass


class ProjectUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    slug: str | None = Field(default=None, min_length=1, max_length=80)
    name: str | None = Field(default=None, min_length=1, max_length=160)
    description: str | None = None
    language: str | None = Field(default=None, min_length=1, max_length=40)
    visual_style: str | None = Field(default=None, min_length=1, max_length=80)
    target_audience: str | None = Field(default=None, min_length=1, max_length=80)
    content_format: str | None = Field(default=None, min_length=1, max_length=80)
    content_type: str | None = Field(default=None, min_length=1, max_length=40)
    world_concept: str | None = None
    status: ProjectStatus | None = None
    creative_config: JsonObject | None = None


class ProjectRead(ProjectFields):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
    updated_at: datetime


class AgentFields(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    code: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=120)
    description: str | None = None
    role: str = Field(min_length=1)
    status: AgentStatus = "Active"
    config: JsonObject = Field(default_factory=dict)


class AgentCreate(AgentFields):
    pass


class AgentUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = None
    role: str | None = Field(default=None, min_length=1)
    status: AgentStatus | None = None
    config: JsonObject | None = None


class AgentRead(AgentFields):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
    updated_at: datetime


class CharacterFields(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    project_id: UUID
    name: str = Field(min_length=1, max_length=120)
    character_code: str = Field(min_length=1, max_length=64)
    version: int = Field(default=1, ge=1)
    age_description: str | None = None
    physical_appearance: str | None = None
    personality: str | None = None
    background: str | None = None
    clothing: str | None = None
    main_colors: list[str] | None = None
    facial_features: str | None = None
    body_proportions: str | None = None
    voice_characteristics: str | None = None
    canon_status: CanonStatus = "Draft"


class CharacterCreate(CharacterFields):
    pass


class CharacterUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=120)
    version: int | None = Field(default=None, ge=1)
    age_description: str | None = None
    physical_appearance: str | None = None
    personality: str | None = None
    background: str | None = None
    clothing: str | None = None
    main_colors: list[str] | None = None
    facial_features: str | None = None
    body_proportions: str | None = None
    voice_characteristics: str | None = None
    canon_status: CanonStatus | None = None


class CharacterRead(CharacterFields):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
    updated_at: datetime


class WorldFields(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    project_id: UUID
    world_code: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=160)
    description: str | None = None
    world_concept: str | None = None
    geography: str | None = None
    locations: list[str] | None = None
    environment: str | None = None
    world_rules: str | None = None
    visual_style: str | None = Field(default=None, max_length=80)
    version: int = Field(default=1, ge=1)
    approval_status: CanonStatus = "Draft"


class WorldCreate(WorldFields):
    pass


class WorldUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    world_code: str | None = Field(default=None, min_length=1, max_length=64)
    name: str | None = Field(default=None, min_length=1, max_length=160)
    description: str | None = None
    world_concept: str | None = None
    geography: str | None = None
    locations: list[str] | None = None
    environment: str | None = None
    world_rules: str | None = None
    visual_style: str | None = Field(default=None, max_length=80)
    version: int | None = Field(default=None, ge=1)
    approval_status: CanonStatus | None = None


class WorldRead(WorldFields):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
    updated_at: datetime


class EpisodeFields(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    project_id: UUID
    world_id: UUID | None = None
    episode_number: int = Field(gt=0)
    title: str = Field(min_length=1, max_length=200)
    synopsis: str | None = None
    production_brief: str | None = None
    content_format: EpisodeFormat
    target_duration_seconds: int | None = Field(default=None, gt=0)
    status: EpisodeStatus = "Draft"
    completed_at: datetime | None = None


class EpisodeCreate(EpisodeFields):
    pass


class EpisodeUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    world_id: UUID | None = None
    episode_number: int | None = Field(default=None, gt=0)
    title: str | None = Field(default=None, min_length=1, max_length=200)
    synopsis: str | None = None
    production_brief: str | None = None
    content_format: EpisodeFormat | None = None
    target_duration_seconds: int | None = Field(default=None, gt=0)
    status: EpisodeStatus | None = None
    completed_at: datetime | None = None


class EpisodeRead(EpisodeFields):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
    updated_at: datetime


class TaskFields(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    episode_id: UUID
    agent_id: UUID
    parent_task_id: UUID | None = None
    task_type: str = Field(min_length=1, max_length=64)
    sequence_no: int = Field(ge=0)
    status: TaskStatus = "Pending"
    input_data: JsonObject = Field(default_factory=dict)
    started_at: datetime | None = None
    completed_at: datetime | None = None


class TaskCreate(TaskFields):
    pass


class TaskUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    parent_task_id: UUID | None = None
    task_type: str | None = Field(default=None, min_length=1, max_length=64)
    sequence_no: int | None = Field(default=None, ge=0)
    status: TaskStatus | None = None
    input_data: JsonObject | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None


class TaskRead(TaskFields):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime


class AgentRunFields(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    task_id: UUID
    agent_id: UUID
    retry_of_run_id: UUID | None = None
    provider: str | None = Field(default=None, max_length=64)
    model: str | None = Field(default=None, max_length=128)
    status: AgentRunStatus = "Queued"
    revision_cycle: int = Field(default=0, ge=0, le=3)
    prompt_version: str | None = Field(default=None, max_length=32)
    prompt_hash: str | None = Field(default=None, min_length=64, max_length=64)
    input_tokens: int = Field(default=0, ge=0)
    output_tokens: int = Field(default=0, ge=0)
    estimated_cost: Decimal | None = Field(default=None, ge=0)
    cost_currency: str | None = Field(default=None, min_length=3, max_length=3)
    pricing_snapshot: JsonObject = Field(default_factory=dict)
    error_message: str | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None


class AgentRunCreate(AgentRunFields):
    pass


class AgentRunUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    status: AgentRunStatus | None = None
    revision_cycle: int | None = Field(default=None, ge=0, le=3)
    prompt_version: str | None = Field(default=None, max_length=32)
    prompt_hash: str | None = Field(default=None, min_length=64, max_length=64)
    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)
    estimated_cost: Decimal | None = Field(default=None, ge=0)
    cost_currency: str | None = Field(default=None, min_length=3, max_length=3)
    pricing_snapshot: JsonObject | None = None
    error_message: str | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None


class AgentRunRead(AgentRunFields):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime


class ArtifactFields(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    episode_id: UUID
    agent_run_id: UUID | None = None
    agent_id: UUID | None = None
    artifact_type: ArtifactType
    version: int = Field(default=1, ge=1)
    content: JsonObject
    approval_status: ArtifactApprovalStatus = "Draft"
    approved_at: datetime | None = None


class ArtifactCreate(ArtifactFields):
    pass


class ArtifactUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    agent_run_id: UUID | None = None
    agent_id: UUID | None = None
    version: int | None = Field(default=None, ge=1)
    content: JsonObject | None = None
    approval_status: ArtifactApprovalStatus | None = None
    approved_at: datetime | None = None


class ArtifactRead(ArtifactFields):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime


class AssetFields(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    project_id: UUID
    episode_id: UUID | None = None
    character_id: UUID | None = None
    category: AssetCategory
    file_path: str = Field(min_length=1, max_length=512)
    original_filename: str = Field(min_length=1, max_length=255)
    mime_type: str = Field(min_length=1, max_length=127)
    byte_size: int = Field(gt=0)
    sha256: str | None = Field(default=None, min_length=64, max_length=64)
    usage_rights_status: UsageRightsStatus = "Unknown"


class AssetCreate(AssetFields):
    pass


class AssetUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    episode_id: UUID | None = None
    character_id: UUID | None = None
    category: AssetCategory | None = None
    file_path: str | None = Field(default=None, min_length=1, max_length=512)
    original_filename: str | None = Field(default=None, min_length=1, max_length=255)
    mime_type: str | None = Field(default=None, min_length=1, max_length=127)
    byte_size: int | None = Field(default=None, gt=0)
    sha256: str | None = Field(default=None, min_length=64, max_length=64)
    usage_rights_status: UsageRightsStatus | None = None


class AssetRead(AssetFields):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime


class MemoryFields(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    category: str = Field(min_length=1, max_length=50)
    content: str
    status: str = Field(default="Draft", max_length=20)
    embedding: list[float] | None = None
    project_id: UUID | None = None
    source: str | None = None
    version: int = Field(default=1, ge=1)
    approved_at: datetime | None = None


class MemoryCreate(MemoryFields):
    pass


class MemoryUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    category: str | None = Field(default=None, min_length=1, max_length=50)
    content: str | None = None
    status: str | None = Field(default=None, max_length=20)
    embedding: list[float] | None = None
    project_id: UUID | None = None
    source: str | None = None
    version: int | None = Field(default=None, ge=1)
    approved_at: datetime | None = None


class MemoryRead(MemoryFields):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
    updated_at: datetime


class QCReportFields(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    episode_id: UUID
    agent_run_id: UUID | None = None
    score: Decimal = Field(ge=0, le=100)
    passed: bool
    critical_failure: bool = False
    criteria_scores: JsonObject = Field(default_factory=dict)
    issues: list[Any] = Field(default_factory=list)
    recommendations: list[Any] = Field(default_factory=list)


class QCReportCreate(QCReportFields):
    pass


class QCReportUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    score: Decimal | None = Field(default=None, ge=0, le=100)
    passed: bool | None = None
    critical_failure: bool | None = None
    criteria_scores: JsonObject | None = None
    issues: list[Any] | None = None
    recommendations: list[Any] | None = None


class QCReportRead(QCReportFields):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime


class WorkflowEventFields(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    episode_id: UUID | None = None
    task_id: UUID | None = None
    origin: WorkflowOrigin
    event_type: str = Field(min_length=1, max_length=80)
    payload: JsonObject = Field(default_factory=dict)


class WorkflowEventCreate(WorkflowEventFields):
    pass


class WorkflowEventUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    episode_id: UUID | None = None
    task_id: UUID | None = None
    origin: WorkflowOrigin | None = None
    event_type: str | None = Field(default=None, min_length=1, max_length=80)
    payload: JsonObject | None = None


class WorkflowEventRead(WorkflowEventFields):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime


class CostLogFields(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    episode_id: UUID | None = None
    agent_run_id: UUID | None = None
    agent_id: UUID | None = None
    provider: str = Field(min_length=1, max_length=64)
    model: str = Field(min_length=1, max_length=128)
    input_tokens: int = Field(default=0, ge=0)
    output_tokens: int = Field(default=0, ge=0)
    amount: Decimal = Field(ge=0)
    currency: str = Field(default="USD", min_length=3, max_length=3)


class CostLogCreate(CostLogFields):
    pass


class CostLogUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    provider: str | None = Field(default=None, min_length=1, max_length=64)
    model: str | None = Field(default=None, min_length=1, max_length=128)
    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)
    amount: Decimal | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, min_length=3, max_length=3)


class CostLogRead(CostLogFields):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
