import os
from pathlib import Path
from uuid import uuid4

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from alembic.script import ScriptDirectory
from sqlalchemy import create_engine, func, select, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.seed import seed_initial_data
from app.models import Agent, AgentRun, Character, Episode, Project, Task


@pytest.fixture
def database_engine():
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("Set TEST_DATABASE_URL to run PostgreSQL integration tests.")

    schema_name = f"test_{uuid4().hex}"
    admin_engine = create_engine(database_url)
    test_engine: Engine | None = None
    try:
        with admin_engine.begin() as connection:
            connection.execute(text(f'CREATE SCHEMA "{schema_name}"'))

        test_engine = create_engine(
            database_url,
            connect_args={"options": f"-csearch_path={schema_name},public"},
        )
        script_directory = ScriptDirectory(str(Path(__file__).resolve().parents[1] / "alembic"))
        with test_engine.begin() as connection:
            for revision_id in ("0001_initial_memories", "0002_domain_schema"):
                revision = script_directory.get_revision(revision_id)
                with Operations.context(MigrationContext.configure(connection)):
                    revision.module.upgrade()
        yield test_engine
    finally:
        if test_engine is not None:
            test_engine.dispose()
        with admin_engine.begin() as connection:
            connection.execute(text(f'DROP SCHEMA IF EXISTS "{schema_name}" CASCADE'))
        admin_engine.dispose()


def test_seed_is_idempotent_and_characters_remain_draft(database_engine: Engine) -> None:
    with database_engine.begin() as connection:
        seed_initial_data(connection)
        seed_initial_data(connection)

    with Session(database_engine) as session:
        assert session.scalar(select(func.count()).select_from(Project)) == 1
        assert session.scalar(select(func.count()).select_from(Agent)) == 7
        assert session.scalar(select(func.count()).select_from(Character)) == 4
        assert {agent.name for agent in session.scalars(select(Agent)).all()} == {
            "Studio Director",
            "Creative Director",
            "Scriptwriter",
            "Character Designer",
            "Storyboard Agent",
            "Image & Video Generation Agent",
            "Quality Control Agent",
        }
        characters = session.scalars(select(Character).order_by(Character.character_code)).all()
        assert {character.name for character in characters} == {"Nara", "Piko", "Momo", "Lumi"}
        assert all(character.canon_status == "Draft" for character in characters)
        character_details = (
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
        assert all(
            getattr(character, attribute) is None
            for character in characters
            for attribute in character_details
        )


def test_crud_and_database_constraints(database_engine: Engine) -> None:
    with Session(database_engine) as session:
        seed_initial_data(session.connection())
        session.commit()

        project = session.scalar(select(Project).where(Project.slug == "nara-kawan-semesta"))
        agent = session.scalar(select(Agent).where(Agent.code == "scriptwriter"))
        assert project is not None
        assert agent is not None

        episode = Episode(
            project_id=project.id,
            episode_number=1,
            title="Integration test episode",
            content_format="Shorts",
        )
        session.add(episode)
        session.flush()

        task = Task(
            episode_id=episode.id,
            agent_id=agent.id,
            task_type="script",
            sequence_no=0,
        )
        session.add(task)
        session.flush()

        run = AgentRun(
            task_id=task.id,
            agent_id=agent.id,
            revision_cycle=3,
        )
        session.add(run)
        session.commit()

        assert session.get(Episode, episode.id) is not None
        assert session.get(Task, task.id) is not None
        assert session.get(AgentRun, run.id) is not None

        session.add(
            Episode(
                project_id=project.id,
                episode_number=2,
                title="Invalid status",
                content_format="Shorts",
                status="Not a valid state",
            )
        )
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()

        session.delete(project)
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()
