"""Create domain tables and seed initial studio data.

Revision ID: 0002_domain_schema
Revises: 0001_initial_memories
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op
from app.db.seed import seed_initial_data

revision: str = "0002_domain_schema"
down_revision: str | None = "0001_initial_memories"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("memories", sa.Column("project_id", sa.Uuid(), nullable=True))
    op.add_column("memories", sa.Column("source", sa.Text(), nullable=True))
    op.add_column(
        "memories",
        sa.Column("version", sa.Integer(), server_default="1", nullable=False),
    )
    op.add_column(
        "memories",
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.add_column(
        "memories",
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_check_constraint(
        "ck_memories_version_positive",
        "memories",
        "version >= 1",
    )
    op.create_index(
        "ix_memories_project_category",
        "memories",
        ["project_id", "category"],
    )
    op.create_index("ix_memories_status", "memories", ["status"])

    op.create_table(
        "agents",
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("role", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column(
            "config",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('Active', 'Inactive')",
            name="ck_agents_status",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code", name="uq_agents_code"),
    )
    op.create_index("ix_agents_status", "agents", ["status"], unique=False)

    op.create_table(
        "ai_pricing",
        sa.Column("provider", sa.String(length=64), nullable=False),
        sa.Column("model", sa.String(length=128), nullable=False),
        sa.Column("input_per_1k", sa.Numeric(precision=14, scale=8), nullable=False),
        sa.Column("output_per_1k", sa.Numeric(precision=14, scale=8), nullable=False),
        sa.Column(
            "currency",
            sa.CHAR(length=3),
            server_default="USD",
            nullable=False,
        ),
        sa.Column("effective_from", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "pricing_data",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.CheckConstraint(
            "input_per_1k >= 0",
            name="ck_ai_pricing_input_nonnegative",
        ),
        sa.CheckConstraint(
            "length(currency) = 3",
            name="ck_ai_pricing_currency_length",
        ),
        sa.CheckConstraint(
            "output_per_1k >= 0",
            name="ck_ai_pricing_output_nonnegative",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "provider",
            "model",
            "effective_from",
            name="uq_ai_pricing_provider_model_effective",
        ),
    )
    op.create_index(
        "ix_ai_pricing_provider_model",
        "ai_pricing",
        ["provider", "model"],
        unique=False,
    )

    op.create_table(
        "idempotency_keys",
        sa.Column("key", sa.String(length=128), nullable=False),
        sa.Column("endpoint", sa.String(length=255), nullable=False),
        sa.Column("request_hash", sa.String(length=64), nullable=False),
        sa.Column(
            "response_snapshot",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=True,
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.CheckConstraint(
            "length(key) > 0",
            name="ck_idempotency_keys_key_not_empty",
        ),
        sa.CheckConstraint(
            "length(request_hash) = 64",
            name="ck_idempotency_keys_request_hash_length",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "key",
            "endpoint",
            name="uq_idempotency_keys_key_endpoint",
        ),
    )
    op.create_index(
        "ix_idempotency_keys_expires_at",
        "idempotency_keys",
        ["expires_at"],
        unique=False,
    )

    op.create_table(
        "projects",
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("language", sa.String(length=40), nullable=False),
        sa.Column("visual_style", sa.String(length=80), nullable=False),
        sa.Column("target_audience", sa.String(length=80), nullable=False),
        sa.Column("content_format", sa.String(length=80), nullable=False),
        sa.Column("content_type", sa.String(length=40), nullable=False),
        sa.Column("world_concept", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column(
            "creative_config",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('Draft', 'Active', 'Archived')",
            name="ck_projects_status",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug", name="uq_projects_slug"),
    )
    op.create_index("ix_projects_status", "projects", ["status"], unique=False)
    op.create_foreign_key(
        "fk_memories_project_id_projects",
        "memories",
        "projects",
        ["project_id"],
        ["id"],
        ondelete="SET NULL",
    )

    op.create_table(
        "characters",
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("character_code", sa.String(length=64), nullable=False),
        sa.Column("version", sa.SmallInteger(), server_default="1", nullable=False),
        sa.Column("age_description", sa.Text(), nullable=True),
        sa.Column("physical_appearance", sa.Text(), nullable=True),
        sa.Column("personality", sa.Text(), nullable=True),
        sa.Column("background", sa.Text(), nullable=True),
        sa.Column("clothing", sa.Text(), nullable=True),
        sa.Column("main_colors", sa.ARRAY(sa.String(length=32)), nullable=True),
        sa.Column("facial_features", sa.Text(), nullable=True),
        sa.Column("body_proportions", sa.Text(), nullable=True),
        sa.Column("voice_characteristics", sa.Text(), nullable=True),
        sa.Column("canon_status", sa.String(length=20), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "canon_status IN ('Draft', 'Approved', 'Archived')",
            name="ck_characters_canon_status",
        ),
        sa.CheckConstraint("version >= 1", name="ck_characters_version_positive"),
        sa.ForeignKeyConstraint(
            ["project_id"],
            ["projects.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "project_id",
            "character_code",
            "version",
            name="uq_characters_project_code_version",
        ),
    )
    op.create_index(
        "ix_characters_project_status",
        "characters",
        ["project_id", "canon_status"],
        unique=False,
    )

    op.create_table(
        "worlds",
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("world_code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("world_concept", sa.Text(), nullable=True),
        sa.Column("geography", sa.Text(), nullable=True),
        sa.Column("locations", sa.ARRAY(sa.String(length=160)), nullable=True),
        sa.Column("environment", sa.Text(), nullable=True),
        sa.Column("world_rules", sa.Text(), nullable=True),
        sa.Column("visual_style", sa.String(length=80), nullable=True),
        sa.Column("version", sa.SmallInteger(), server_default="1", nullable=False),
        sa.Column("approval_status", sa.String(length=20), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "approval_status IN ('Draft', 'Approved', 'Archived')",
            name="ck_worlds_approval_status",
        ),
        sa.CheckConstraint("version >= 1", name="ck_worlds_version_positive"),
        sa.ForeignKeyConstraint(
            ["project_id"],
            ["projects.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "project_id",
            "world_code",
            "version",
            name="uq_worlds_project_code_version",
        ),
    )
    op.create_index(
        "ix_worlds_project_status",
        "worlds",
        ["project_id", "approval_status"],
        unique=False,
    )

    op.create_table(
        "episodes",
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("world_id", sa.Uuid(), nullable=True),
        sa.Column("episode_number", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("synopsis", sa.Text(), nullable=True),
        sa.Column("production_brief", sa.Text(), nullable=True),
        sa.Column("content_format", sa.String(length=20), nullable=False),
        sa.Column("target_duration_seconds", sa.Integer(), nullable=True),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "content_format IN ('Shorts', 'Long-form')",
            name="ck_episodes_content_format",
        ),
        sa.CheckConstraint(
            "status IN ('Draft', 'Queued', 'In Production', 'Waiting for Review', "
            "'Needs Revision', 'QC Passed', 'Completed', 'Failed', 'Archived')",
            name="ck_episodes_status",
        ),
        sa.CheckConstraint(
            "episode_number > 0",
            name="ck_episodes_number_positive",
        ),
        sa.CheckConstraint(
            "target_duration_seconds IS NULL OR target_duration_seconds > 0",
            name="ck_episodes_duration_positive",
        ),
        sa.ForeignKeyConstraint(
            ["project_id"],
            ["projects.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["world_id"],
            ["worlds.id"],
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "project_id",
            "episode_number",
            name="uq_episodes_project_number",
        ),
    )
    op.create_index(
        "ix_episodes_project_status",
        "episodes",
        ["project_id", "status"],
        unique=False,
    )
    op.create_index(
        "ix_episodes_created_at",
        "episodes",
        ["created_at"],
        unique=False,
    )

    op.create_table(
        "assets",
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("episode_id", sa.Uuid(), nullable=True),
        sa.Column("character_id", sa.Uuid(), nullable=True),
        sa.Column("category", sa.String(length=40), nullable=False),
        sa.Column("file_path", sa.String(length=512), nullable=False),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("mime_type", sa.String(length=127), nullable=False),
        sa.Column("byte_size", sa.BigInteger(), nullable=False),
        sa.Column("sha256", sa.String(length=64), nullable=True),
        sa.Column(
            "usage_rights_status",
            sa.String(length=24),
            server_default="Unknown",
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.CheckConstraint(
            "category IN ('Character Images', 'Environment Images', "
            "'Storyboard Images', 'Generated Images', 'Generated Videos', "
            "'Audio', 'Voice References', 'Other Production Assets')",
            name="ck_assets_category",
        ),
        sa.CheckConstraint(
            "usage_rights_status IN ('Unknown', 'Pending Review', 'Approved', "
            "'Restricted', 'Expired')",
            name="ck_assets_usage_rights_status",
        ),
        sa.CheckConstraint("byte_size > 0", name="ck_assets_byte_size_positive"),
        sa.CheckConstraint(
            "sha256 IS NULL OR length(sha256) = 64",
            name="ck_assets_sha256_length",
        ),
        sa.ForeignKeyConstraint(
            ["character_id"],
            ["characters.id"],
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["episode_id"],
            ["episodes.id"],
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["project_id"],
            ["projects.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("file_path", name="uq_assets_file_path"),
    )
    op.create_index("ix_assets_character_id", "assets", ["character_id"], unique=False)
    op.create_index(
        "ix_assets_project_category",
        "assets",
        ["project_id", "category"],
        unique=False,
    )
    op.create_index("ix_assets_episode_id", "assets", ["episode_id"], unique=False)

    op.create_table(
        "tasks",
        sa.Column("episode_id", sa.Uuid(), nullable=False),
        sa.Column("agent_id", sa.Uuid(), nullable=False),
        sa.Column("parent_task_id", sa.Uuid(), nullable=True),
        sa.Column("task_type", sa.String(length=64), nullable=False),
        sa.Column("sequence_no", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column(
            "input_data",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.CheckConstraint(
            "status IN ('Pending', 'Queued', 'In Progress', 'Completed', "
            "'Failed', 'Needs Human Review', 'Cancelled')",
            name="ck_tasks_status",
        ),
        sa.CheckConstraint(
            "sequence_no >= 0",
            name="ck_tasks_sequence_nonnegative",
        ),
        sa.ForeignKeyConstraint(
            ["agent_id"],
            ["agents.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["episode_id"],
            ["episodes.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["parent_task_id"],
            ["tasks.id"],
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "episode_id",
            "sequence_no",
            name="uq_tasks_episode_sequence",
        ),
    )
    op.create_index(
        "ix_tasks_episode_status",
        "tasks",
        ["episode_id", "status"],
        unique=False,
    )
    op.create_index(
        "ix_tasks_agent_status",
        "tasks",
        ["agent_id", "status"],
        unique=False,
    )
    op.create_index("ix_tasks_parent_task_id", "tasks", ["parent_task_id"], unique=False)

    op.create_table(
        "agent_runs",
        sa.Column("task_id", sa.Uuid(), nullable=False),
        sa.Column("agent_id", sa.Uuid(), nullable=False),
        sa.Column("retry_of_run_id", sa.Uuid(), nullable=True),
        sa.Column("provider", sa.String(length=64), nullable=True),
        sa.Column("model", sa.String(length=128), nullable=True),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("revision_cycle", sa.SmallInteger(), server_default="0", nullable=False),
        sa.Column("prompt_version", sa.String(length=32), nullable=True),
        sa.Column("prompt_hash", sa.String(length=64), nullable=True),
        sa.Column("input_tokens", sa.BigInteger(), server_default="0", nullable=False),
        sa.Column("output_tokens", sa.BigInteger(), server_default="0", nullable=False),
        sa.Column("estimated_cost", sa.Numeric(precision=14, scale=8), nullable=True),
        sa.Column("cost_currency", sa.CHAR(length=3), nullable=True),
        sa.Column(
            "pricing_snapshot",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.CheckConstraint(
            "status IN ('Queued', 'In Progress', 'Completed', 'Failed', 'Needs Human Review')",
            name="ck_agent_runs_status",
        ),
        sa.CheckConstraint(
            "estimated_cost IS NULL OR estimated_cost >= 0",
            name="ck_agent_runs_cost_nonnegative",
        ),
        sa.CheckConstraint(
            "input_tokens >= 0 AND output_tokens >= 0",
            name="ck_agent_runs_tokens_nonnegative",
        ),
        sa.CheckConstraint(
            "prompt_hash IS NULL OR length(prompt_hash) = 64",
            name="ck_agent_runs_prompt_hash_length",
        ),
        sa.CheckConstraint(
            "retry_of_run_id IS NULL OR retry_of_run_id <> id",
            name="ck_agent_runs_not_own_retry",
        ),
        sa.CheckConstraint(
            "revision_cycle BETWEEN 0 AND 3",
            name="ck_agent_runs_revision_cycle",
        ),
        sa.ForeignKeyConstraint(
            ["agent_id"],
            ["agents.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["retry_of_run_id"],
            ["agent_runs.id"],
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["task_id"],
            ["tasks.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_agent_runs_agent_created",
        "agent_runs",
        ["agent_id", "created_at"],
        unique=False,
    )
    op.create_index(
        "ix_agent_runs_task_status",
        "agent_runs",
        ["task_id", "status"],
        unique=False,
    )

    op.create_table(
        "workflow_events",
        sa.Column("episode_id", sa.Uuid(), nullable=True),
        sa.Column("task_id", sa.Uuid(), nullable=True),
        sa.Column("origin", sa.String(length=16), nullable=False),
        sa.Column("event_type", sa.String(length=80), nullable=False),
        sa.Column(
            "payload",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.CheckConstraint(
            "origin IN ('backend', 'n8n')",
            name="ck_workflow_events_origin",
        ),
        sa.ForeignKeyConstraint(
            ["episode_id"],
            ["episodes.id"],
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["task_id"],
            ["tasks.id"],
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_workflow_events_episode_created",
        "workflow_events",
        ["episode_id", "created_at"],
        unique=False,
    )
    op.create_index(
        "ix_workflow_events_task_id",
        "workflow_events",
        ["task_id"],
        unique=False,
    )

    op.create_table(
        "artifacts",
        sa.Column("episode_id", sa.Uuid(), nullable=False),
        sa.Column("agent_run_id", sa.Uuid(), nullable=True),
        sa.Column("agent_id", sa.Uuid(), nullable=True),
        sa.Column("artifact_type", sa.String(length=40), nullable=False),
        sa.Column("version", sa.SmallInteger(), server_default="1", nullable=False),
        sa.Column(
            "content",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column("approval_status", sa.String(length=24), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.CheckConstraint(
            "approval_status IN ('Draft', 'Pending Review', 'Approved', "
            "'Needs Revision', 'Archived')",
            name="ck_artifacts_approval_status",
        ),
        sa.CheckConstraint(
            "artifact_type IN ('Production Brief', 'Creative Direction', "
            "'Story Concept', 'Episode Script', 'Character Design', "
            "'Storyboard', 'Image Prompt', 'Video Prompt', 'QC Report')",
            name="ck_artifacts_type",
        ),
        sa.CheckConstraint("version >= 1", name="ck_artifacts_version_positive"),
        sa.ForeignKeyConstraint(
            ["agent_id"],
            ["agents.id"],
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["agent_run_id"],
            ["agent_runs.id"],
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["episode_id"],
            ["episodes.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "episode_id",
            "artifact_type",
            "version",
            name="uq_artifacts_episode_type_version",
        ),
    )
    op.create_index(
        "ix_artifacts_agent_run_id",
        "artifacts",
        ["agent_run_id"],
        unique=False,
    )
    op.create_index(
        "ix_artifacts_episode_status",
        "artifacts",
        ["episode_id", "approval_status"],
        unique=False,
    )

    op.create_table(
        "cost_logs",
        sa.Column("episode_id", sa.Uuid(), nullable=True),
        sa.Column("agent_run_id", sa.Uuid(), nullable=True),
        sa.Column("agent_id", sa.Uuid(), nullable=True),
        sa.Column("provider", sa.String(length=64), nullable=False),
        sa.Column("model", sa.String(length=128), nullable=False),
        sa.Column("input_tokens", sa.BigInteger(), server_default="0", nullable=False),
        sa.Column("output_tokens", sa.BigInteger(), server_default="0", nullable=False),
        sa.Column("amount", sa.Numeric(precision=14, scale=8), nullable=False),
        sa.Column(
            "currency",
            sa.CHAR(length=3),
            server_default="USD",
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.CheckConstraint("amount >= 0", name="ck_cost_logs_amount_nonnegative"),
        sa.CheckConstraint(
            "input_tokens >= 0 AND output_tokens >= 0",
            name="ck_cost_logs_tokens_nonnegative",
        ),
        sa.ForeignKeyConstraint(
            ["agent_id"],
            ["agents.id"],
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["agent_run_id"],
            ["agent_runs.id"],
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["episode_id"],
            ["episodes.id"],
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("agent_run_id", name="uq_cost_logs_agent_run"),
    )
    op.create_index(
        "ix_cost_logs_episode_created",
        "cost_logs",
        ["episode_id", "created_at"],
        unique=False,
    )

    op.create_table(
        "qc_reports",
        sa.Column("episode_id", sa.Uuid(), nullable=False),
        sa.Column("agent_run_id", sa.Uuid(), nullable=True),
        sa.Column("score", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("passed", sa.Boolean(), nullable=False),
        sa.Column(
            "critical_failure",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column(
            "criteria_scores",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "issues",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "recommendations",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.CheckConstraint(
            "score BETWEEN 0 AND 100",
            name="ck_qc_reports_score_range",
        ),
        sa.ForeignKeyConstraint(
            ["agent_run_id"],
            ["agent_runs.id"],
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["episode_id"],
            ["episodes.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "agent_run_id",
            name="uq_qc_reports_agent_run",
        ),
    )
    op.create_index(
        "ix_qc_reports_episode_created",
        "qc_reports",
        ["episode_id", "created_at"],
        unique=False,
    )

    if not op.get_context().as_sql:
        seed_initial_data(op.get_bind())


def downgrade() -> None:
    op.drop_index("ix_memories_status", table_name="memories")
    op.drop_index("ix_memories_project_category", table_name="memories")
    op.drop_constraint(
        "ck_memories_version_positive",
        "memories",
        type_="check",
    )
    op.drop_constraint(
        "fk_memories_project_id_projects",
        "memories",
        type_="foreignkey",
    )
    op.drop_column("memories", "approved_at")
    op.drop_column("memories", "updated_at")
    op.drop_column("memories", "version")
    op.drop_column("memories", "source")
    op.drop_column("memories", "project_id")

    op.drop_table("qc_reports")
    op.drop_table("cost_logs")
    op.drop_table("artifacts")
    op.drop_table("workflow_events")
    op.drop_table("agent_runs")
    op.drop_table("tasks")
    op.drop_table("assets")
    op.drop_table("episodes")
    op.drop_table("worlds")
    op.drop_table("characters")
    op.drop_table("projects")
    op.drop_table("idempotency_keys")
    op.drop_table("ai_pricing")
    op.drop_table("agents")
