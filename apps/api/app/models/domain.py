from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import (
    ARRAY,
    CHAR,
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.common import TimestampMixin, UUIDPrimaryKeyMixin


class Project(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "projects"
    __table_args__ = (
        CheckConstraint(
            "status IN ('Draft', 'Active', 'Archived')",
            name="ck_projects_status",
        ),
        UniqueConstraint("slug", name="uq_projects_slug"),
        Index("ix_projects_status", "status"),
    )

    slug: Mapped[str] = mapped_column(String(80), nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    language: Mapped[str] = mapped_column(String(40), nullable=False)
    visual_style: Mapped[str] = mapped_column(String(80), nullable=False)
    target_audience: Mapped[str] = mapped_column(String(80), nullable=False)
    content_format: Mapped[str] = mapped_column(String(80), nullable=False)
    content_type: Mapped[str] = mapped_column(String(40), nullable=False)
    world_concept: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="Draft")
    creative_config: Mapped[dict[str, object]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )


class Agent(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "agents"
    __table_args__ = (
        CheckConstraint(
            "status IN ('Active', 'Inactive')",
            name="ck_agents_status",
        ),
        UniqueConstraint("code", name="uq_agents_code"),
        Index("ix_agents_status", "status"),
    )

    code: Mapped[str] = mapped_column(String(64), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    role: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="Active")
    config: Mapped[dict[str, object]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )


class Character(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "characters"
    __table_args__ = (
        CheckConstraint(
            "canon_status IN ('Draft', 'Approved', 'Archived')",
            name="ck_characters_canon_status",
        ),
        CheckConstraint("version >= 1", name="ck_characters_version_positive"),
        UniqueConstraint(
            "project_id",
            "character_code",
            "version",
            name="uq_characters_project_code_version",
        ),
        Index("ix_characters_project_status", "project_id", "canon_status"),
    )

    project_id: Mapped[UUID] = mapped_column(
        ForeignKey("projects.id", ondelete="RESTRICT"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    character_code: Mapped[str] = mapped_column(String(64), nullable=False)
    version: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, default=1, server_default="1"
    )
    age_description: Mapped[str | None] = mapped_column(Text)
    physical_appearance: Mapped[str | None] = mapped_column(Text)
    personality: Mapped[str | None] = mapped_column(Text)
    background: Mapped[str | None] = mapped_column(Text)
    clothing: Mapped[str | None] = mapped_column(Text)
    main_colors: Mapped[list[str] | None] = mapped_column(ARRAY(String(32)))
    facial_features: Mapped[str | None] = mapped_column(Text)
    body_proportions: Mapped[str | None] = mapped_column(Text)
    voice_characteristics: Mapped[str | None] = mapped_column(Text)
    canon_status: Mapped[str] = mapped_column(String(20), nullable=False, default="Draft")


class World(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "worlds"
    __table_args__ = (
        CheckConstraint(
            "approval_status IN ('Draft', 'Approved', 'Archived')",
            name="ck_worlds_approval_status",
        ),
        CheckConstraint("version >= 1", name="ck_worlds_version_positive"),
        UniqueConstraint(
            "project_id",
            "world_code",
            "version",
            name="uq_worlds_project_code_version",
        ),
        Index("ix_worlds_project_status", "project_id", "approval_status"),
    )

    project_id: Mapped[UUID] = mapped_column(
        ForeignKey("projects.id", ondelete="RESTRICT"),
        nullable=False,
    )
    world_code: Mapped[str] = mapped_column(String(64), nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    world_concept: Mapped[str | None] = mapped_column(Text)
    geography: Mapped[str | None] = mapped_column(Text)
    locations: Mapped[list[str] | None] = mapped_column(ARRAY(String(160)))
    environment: Mapped[str | None] = mapped_column(Text)
    world_rules: Mapped[str | None] = mapped_column(Text)
    visual_style: Mapped[str | None] = mapped_column(String(80))
    version: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, default=1, server_default="1"
    )
    approval_status: Mapped[str] = mapped_column(String(20), nullable=False, default="Draft")


class Episode(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "episodes"
    __table_args__ = (
        CheckConstraint(
            "status IN ('Draft', 'Queued', 'In Production', 'Waiting for Review', "
            "'Needs Revision', 'QC Passed', 'Completed', 'Failed', 'Archived')",
            name="ck_episodes_status",
        ),
        CheckConstraint(
            "content_format IN ('Shorts', 'Long-form')",
            name="ck_episodes_content_format",
        ),
        CheckConstraint("episode_number > 0", name="ck_episodes_number_positive"),
        CheckConstraint(
            "target_duration_seconds IS NULL OR target_duration_seconds > 0",
            name="ck_episodes_duration_positive",
        ),
        UniqueConstraint("project_id", "episode_number", name="uq_episodes_project_number"),
        Index("ix_episodes_project_status", "project_id", "status"),
        Index("ix_episodes_created_at", "created_at"),
    )

    project_id: Mapped[UUID] = mapped_column(
        ForeignKey("projects.id", ondelete="RESTRICT"),
        nullable=False,
    )
    world_id: Mapped[UUID | None] = mapped_column(ForeignKey("worlds.id", ondelete="SET NULL"))
    episode_number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    synopsis: Mapped[str | None] = mapped_column(Text)
    production_brief: Mapped[str | None] = mapped_column(Text)
    content_format: Mapped[str] = mapped_column(String(20), nullable=False)
    target_duration_seconds: Mapped[int | None] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="Draft")
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Task(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "tasks"
    __table_args__ = (
        CheckConstraint(
            "status IN ('Pending', 'Queued', 'In Progress', 'Completed', 'Failed', "
            "'Needs Human Review', 'Cancelled')",
            name="ck_tasks_status",
        ),
        CheckConstraint("sequence_no >= 0", name="ck_tasks_sequence_nonnegative"),
        UniqueConstraint("episode_id", "sequence_no", name="uq_tasks_episode_sequence"),
        Index("ix_tasks_episode_status", "episode_id", "status"),
        Index("ix_tasks_agent_status", "agent_id", "status"),
        Index("ix_tasks_parent_task_id", "parent_task_id"),
    )

    episode_id: Mapped[UUID] = mapped_column(
        ForeignKey("episodes.id", ondelete="RESTRICT"),
        nullable=False,
    )
    agent_id: Mapped[UUID] = mapped_column(
        ForeignKey("agents.id", ondelete="RESTRICT"),
        nullable=False,
    )
    parent_task_id: Mapped[UUID | None] = mapped_column(ForeignKey("tasks.id", ondelete="SET NULL"))
    task_type: Mapped[str] = mapped_column(String(64), nullable=False)
    sequence_no: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="Pending")
    input_data: Mapped[dict[str, object]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class AgentRun(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "agent_runs"
    __table_args__ = (
        CheckConstraint(
            "status IN ('Queued', 'In Progress', 'Completed', 'Failed', 'Needs Human Review')",
            name="ck_agent_runs_status",
        ),
        CheckConstraint(
            "input_tokens >= 0 AND output_tokens >= 0",
            name="ck_agent_runs_tokens_nonnegative",
        ),
        CheckConstraint(
            "revision_cycle BETWEEN 0 AND 3",
            name="ck_agent_runs_revision_cycle",
        ),
        CheckConstraint(
            "retry_of_run_id IS NULL OR retry_of_run_id <> id",
            name="ck_agent_runs_not_own_retry",
        ),
        CheckConstraint(
            "estimated_cost IS NULL OR estimated_cost >= 0",
            name="ck_agent_runs_cost_nonnegative",
        ),
        CheckConstraint(
            "prompt_hash IS NULL OR length(prompt_hash) = 64",
            name="ck_agent_runs_prompt_hash_length",
        ),
        Index("ix_agent_runs_task_status", "task_id", "status"),
        Index("ix_agent_runs_agent_created", "agent_id", "created_at"),
    )

    task_id: Mapped[UUID] = mapped_column(
        ForeignKey("tasks.id", ondelete="RESTRICT"),
        nullable=False,
    )
    agent_id: Mapped[UUID] = mapped_column(
        ForeignKey("agents.id", ondelete="RESTRICT"),
        nullable=False,
    )
    retry_of_run_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("agent_runs.id", ondelete="SET NULL")
    )
    provider: Mapped[str | None] = mapped_column(String(64))
    model: Mapped[str | None] = mapped_column(String(128))
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="Queued")
    revision_cycle: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, default=0, server_default="0"
    )
    prompt_version: Mapped[str | None] = mapped_column(String(32))
    prompt_hash: Mapped[str | None] = mapped_column(String(64))
    input_tokens: Mapped[int] = mapped_column(
        BigInteger, nullable=False, default=0, server_default="0"
    )
    output_tokens: Mapped[int] = mapped_column(
        BigInteger, nullable=False, default=0, server_default="0"
    )
    estimated_cost: Mapped[Decimal | None] = mapped_column(Numeric(14, 8))
    cost_currency: Mapped[str | None] = mapped_column(CHAR(3))
    pricing_snapshot: Mapped[dict[str, object]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )
    error_message: Mapped[str | None] = mapped_column(Text)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class Artifact(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "artifacts"
    __table_args__ = (
        CheckConstraint(
            "artifact_type IN ('Production Brief', 'Creative Direction', 'Story Concept', "
            "'Episode Script', 'Character Design', 'Storyboard', 'Image Prompt', "
            "'Video Prompt', 'QC Report')",
            name="ck_artifacts_type",
        ),
        CheckConstraint(
            "approval_status IN ('Draft', 'Pending Review', 'Approved', "
            "'Needs Revision', 'Archived')",
            name="ck_artifacts_approval_status",
        ),
        CheckConstraint("version >= 1", name="ck_artifacts_version_positive"),
        UniqueConstraint(
            "episode_id",
            "artifact_type",
            "version",
            name="uq_artifacts_episode_type_version",
        ),
        Index("ix_artifacts_episode_status", "episode_id", "approval_status"),
        Index("ix_artifacts_agent_run_id", "agent_run_id"),
    )

    episode_id: Mapped[UUID] = mapped_column(
        ForeignKey("episodes.id", ondelete="RESTRICT"),
        nullable=False,
    )
    agent_run_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("agent_runs.id", ondelete="SET NULL")
    )
    agent_id: Mapped[UUID | None] = mapped_column(ForeignKey("agents.id", ondelete="SET NULL"))
    artifact_type: Mapped[str] = mapped_column(String(40), nullable=False)
    version: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, default=1, server_default="1"
    )
    content: Mapped[dict[str, object]] = mapped_column(JSONB, nullable=False)
    approval_status: Mapped[str] = mapped_column(String(24), nullable=False, default="Draft")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Asset(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "assets"
    __table_args__ = (
        CheckConstraint(
            "category IN ('Character Images', 'Environment Images', 'Storyboard Images', "
            "'Generated Images', 'Generated Videos', 'Audio', 'Voice References', "
            "'Other Production Assets')",
            name="ck_assets_category",
        ),
        CheckConstraint(
            "usage_rights_status IN ('Unknown', 'Pending Review', 'Approved', "
            "'Restricted', 'Expired')",
            name="ck_assets_usage_rights_status",
        ),
        CheckConstraint("byte_size > 0", name="ck_assets_byte_size_positive"),
        CheckConstraint(
            "sha256 IS NULL OR length(sha256) = 64",
            name="ck_assets_sha256_length",
        ),
        UniqueConstraint("file_path", name="uq_assets_file_path"),
        Index("ix_assets_project_category", "project_id", "category"),
        Index("ix_assets_episode_id", "episode_id"),
        Index("ix_assets_character_id", "character_id"),
    )

    project_id: Mapped[UUID] = mapped_column(
        ForeignKey("projects.id", ondelete="RESTRICT"),
        nullable=False,
    )
    episode_id: Mapped[UUID | None] = mapped_column(ForeignKey("episodes.id", ondelete="SET NULL"))
    character_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("characters.id", ondelete="SET NULL")
    )
    category: Mapped[str] = mapped_column(String(40), nullable=False)
    file_path: Mapped[str] = mapped_column(String(512), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(127), nullable=False)
    byte_size: Mapped[int] = mapped_column(BigInteger, nullable=False)
    sha256: Mapped[str | None] = mapped_column(String(64))
    usage_rights_status: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="Unknown",
        server_default="Unknown",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class QCReport(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "qc_reports"
    __table_args__ = (
        CheckConstraint("score BETWEEN 0 AND 100", name="ck_qc_reports_score_range"),
        Index("ix_qc_reports_episode_created", "episode_id", "created_at"),
        UniqueConstraint("agent_run_id", name="uq_qc_reports_agent_run"),
    )

    episode_id: Mapped[UUID] = mapped_column(
        ForeignKey("episodes.id", ondelete="RESTRICT"),
        nullable=False,
    )
    agent_run_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("agent_runs.id", ondelete="SET NULL")
    )
    score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    passed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    critical_failure: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    criteria_scores: Mapped[dict[str, object]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )
    issues: Mapped[list[object]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
    )
    recommendations: Mapped[list[object]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class WorkflowEvent(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "workflow_events"
    __table_args__ = (
        CheckConstraint("origin IN ('backend', 'n8n')", name="ck_workflow_events_origin"),
        Index("ix_workflow_events_episode_created", "episode_id", "created_at"),
        Index("ix_workflow_events_task_id", "task_id"),
    )

    episode_id: Mapped[UUID | None] = mapped_column(ForeignKey("episodes.id", ondelete="SET NULL"))
    task_id: Mapped[UUID | None] = mapped_column(ForeignKey("tasks.id", ondelete="SET NULL"))
    origin: Mapped[str] = mapped_column(String(16), nullable=False)
    event_type: Mapped[str] = mapped_column(String(80), nullable=False)
    payload: Mapped[dict[str, object]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class CostLog(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "cost_logs"
    __table_args__ = (
        CheckConstraint(
            "input_tokens >= 0 AND output_tokens >= 0",
            name="ck_cost_logs_tokens_nonnegative",
        ),
        CheckConstraint("amount >= 0", name="ck_cost_logs_amount_nonnegative"),
        Index("ix_cost_logs_episode_created", "episode_id", "created_at"),
        UniqueConstraint("agent_run_id", name="uq_cost_logs_agent_run"),
    )

    episode_id: Mapped[UUID | None] = mapped_column(ForeignKey("episodes.id", ondelete="SET NULL"))
    agent_run_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("agent_runs.id", ondelete="SET NULL")
    )
    agent_id: Mapped[UUID | None] = mapped_column(ForeignKey("agents.id", ondelete="SET NULL"))
    provider: Mapped[str] = mapped_column(String(64), nullable=False)
    model: Mapped[str] = mapped_column(String(128), nullable=False)
    input_tokens: Mapped[int] = mapped_column(
        BigInteger, nullable=False, default=0, server_default="0"
    )
    output_tokens: Mapped[int] = mapped_column(
        BigInteger, nullable=False, default=0, server_default="0"
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 8), nullable=False)
    currency: Mapped[str] = mapped_column(
        CHAR(3), nullable=False, default="USD", server_default="USD"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class AIPricing(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "ai_pricing"
    __table_args__ = (
        CheckConstraint("input_per_1k >= 0", name="ck_ai_pricing_input_nonnegative"),
        CheckConstraint("output_per_1k >= 0", name="ck_ai_pricing_output_nonnegative"),
        CheckConstraint("length(currency) = 3", name="ck_ai_pricing_currency_length"),
        UniqueConstraint(
            "provider",
            "model",
            "effective_from",
            name="uq_ai_pricing_provider_model_effective",
        ),
        Index("ix_ai_pricing_provider_model", "provider", "model"),
    )

    provider: Mapped[str] = mapped_column(String(64), nullable=False)
    model: Mapped[str] = mapped_column(String(128), nullable=False)
    input_per_1k: Mapped[Decimal] = mapped_column(Numeric(14, 8), nullable=False)
    output_per_1k: Mapped[Decimal] = mapped_column(Numeric(14, 8), nullable=False)
    currency: Mapped[str] = mapped_column(
        CHAR(3), nullable=False, default="USD", server_default="USD"
    )
    effective_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    pricing_data: Mapped[dict[str, object]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class IdempotencyKey(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "idempotency_keys"
    __table_args__ = (
        CheckConstraint("length(key) > 0", name="ck_idempotency_keys_key_not_empty"),
        CheckConstraint(
            "length(request_hash) = 64",
            name="ck_idempotency_keys_request_hash_length",
        ),
        UniqueConstraint("key", "endpoint", name="uq_idempotency_keys_key_endpoint"),
        Index("ix_idempotency_keys_expires_at", "expires_at"),
    )

    key: Mapped[str] = mapped_column(String(128), nullable=False)
    endpoint: Mapped[str] = mapped_column(String(255), nullable=False)
    request_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    response_snapshot: Mapped[dict[str, object] | None] = mapped_column(JSONB)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
