import hashlib

import pytest

from app.agents.prompt_manager import PromptManager


def test_prompt_manager_loads_versioned_prompt_and_hash(tmp_path) -> None:
    prompt = "Write a concise script."
    prompt_dir = tmp_path / "scriptwriter"
    prompt_dir.mkdir()
    (prompt_dir / "v1.md").write_text(prompt, encoding="utf-8")

    loaded = PromptManager(tmp_path).load("scriptwriter", "v1")

    assert loaded.content == prompt
    assert loaded.sha256 == hashlib.sha256(prompt.encode("utf-8")).hexdigest()


def test_prompt_manager_rejects_path_traversal_and_missing_prompts(tmp_path) -> None:
    manager = PromptManager(tmp_path)

    with pytest.raises(ValueError, match="agent_code"):
        manager.load("../outside")
    with pytest.raises(FileNotFoundError, match="Prompt file not found"):
        manager.load("scriptwriter")
