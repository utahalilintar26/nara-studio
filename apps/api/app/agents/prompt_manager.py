import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

_AGENT_CODE_PATTERN = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
_PROMPT_VERSION_PATTERN = re.compile(r"^v[1-9][0-9]*$")


@dataclass(frozen=True)
class LoadedPrompt:
    agent_code: str
    version: str
    content: str
    sha256: str


class PromptManager:
    def __init__(self, prompt_root: Path | None = None) -> None:
        self._prompt_root = (
            prompt_root if prompt_root is not None else Path(__file__).parent / "prompts"
        )

    def load(self, agent_code: str, version: str = "v1") -> LoadedPrompt:
        if _AGENT_CODE_PATTERN.fullmatch(agent_code) is None:
            raise ValueError("agent_code must be a lowercase code with no path separators.")
        if _PROMPT_VERSION_PATTERN.fullmatch(version) is None:
            raise ValueError("Prompt version must use the format v1, v2, and so on.")

        prompt_path = self._prompt_root / agent_code / f"{version}.md"
        try:
            content = prompt_path.read_text(encoding="utf-8")
        except FileNotFoundError as error:
            raise FileNotFoundError(
                f"Prompt file not found for agent '{agent_code}' version '{version}'."
            ) from error

        if not content.strip():
            raise ValueError(f"Prompt file is empty: {prompt_path}")

        return LoadedPrompt(
            agent_code=agent_code,
            version=version,
            content=content,
            sha256=hashlib.sha256(content.encode("utf-8")).hexdigest(),
        )
