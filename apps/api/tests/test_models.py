from pgvector.sqlalchemy import Vector
from sqlalchemy import CheckConstraint

from app.db.base import Base
from app.models import Character, Memory


def test_domain_metadata_registers_all_domain_and_support_tables() -> None:
    expected_tables = {
        "projects",
        "agents",
        "characters",
        "worlds",
        "episodes",
        "tasks",
        "agent_runs",
        "artifacts",
        "assets",
        "memories",
        "qc_reports",
        "workflow_events",
        "cost_logs",
        "ai_pricing",
        "idempotency_keys",
    }

    assert set(Base.metadata.tables) == expected_tables


def test_memory_embedding_is_unbounded_and_memory_version_is_constrained() -> None:
    assert isinstance(Memory.__table__.c.embedding.type, Vector)
    assert Memory.__table__.c.embedding.type.dim is None
    assert any(
        isinstance(constraint, CheckConstraint)
        and constraint.name == "ck_memories_version_positive"
        for constraint in Memory.__table__.constraints
    )


def test_character_canon_fields_remain_optional() -> None:
    optional_canon_fields = (
        "age_description",
        "physical_appearance",
        "personality",
        "background",
        "clothing",
        "main_colors",
        "facial_features",
        "body_proportions",
        "voice_characteristics",
    )

    assert all(Character.__table__.c[field].nullable for field in optional_canon_fields)
