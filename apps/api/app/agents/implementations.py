from pydantic import BaseModel

from app.agents.base import BaseAgent
from app.agents.output_schemas import (
    CharacterDesignerOutput,
    CreativeDirectionOutput,
    ImageVideoGenerationOutput,
    QualityControlOutput,
    ScriptwriterOutput,
    StoryboardOutput,
    StudioDirectorOutput,
)
from app.agents.providers.base import LLMProvider
from app.agents.registry import AgentRegistry


class StudioDirectorAgent(BaseAgent):
    @property
    def code(self) -> str:
        return "studio_director"

    @property
    def name(self) -> str:
        return "Studio Director"

    @property
    def output_schema(self) -> type[BaseModel]:
        return StudioDirectorOutput


class CreativeDirectorAgent(BaseAgent):
    @property
    def code(self) -> str:
        return "creative_director"

    @property
    def name(self) -> str:
        return "Creative Director"

    @property
    def output_schema(self) -> type[BaseModel]:
        return CreativeDirectionOutput


class ScriptwriterAgent(BaseAgent):
    @property
    def code(self) -> str:
        return "scriptwriter"

    @property
    def name(self) -> str:
        return "Scriptwriter"

    @property
    def output_schema(self) -> type[BaseModel]:
        return ScriptwriterOutput


class CharacterDesignerAgent(BaseAgent):
    @property
    def code(self) -> str:
        return "character_designer"

    @property
    def name(self) -> str:
        return "Character Designer"

    @property
    def output_schema(self) -> type[BaseModel]:
        return CharacterDesignerOutput


class StoryboardAgent(BaseAgent):
    @property
    def code(self) -> str:
        return "storyboard_agent"

    @property
    def name(self) -> str:
        return "Storyboard Agent"

    @property
    def output_schema(self) -> type[BaseModel]:
        return StoryboardOutput


class ImageVideoGenerationAgent(BaseAgent):
    @property
    def code(self) -> str:
        return "image_video_generation"

    @property
    def name(self) -> str:
        return "Image & Video Generation Agent"

    @property
    def output_schema(self) -> type[BaseModel]:
        return ImageVideoGenerationOutput


class QualityControlAgent(BaseAgent):
    @property
    def code(self) -> str:
        return "quality_control"

    @property
    def name(self) -> str:
        return "Quality Control Agent"

    @property
    def output_schema(self) -> type[BaseModel]:
        return QualityControlOutput


AGENT_CLASSES: tuple[type[BaseAgent], ...] = (
    StudioDirectorAgent,
    CreativeDirectorAgent,
    ScriptwriterAgent,
    CharacterDesignerAgent,
    StoryboardAgent,
    ImageVideoGenerationAgent,
    QualityControlAgent,
)

ARTIFACT_TYPES_BY_AGENT: dict[str, tuple[str, ...]] = {
    "studio_director": ("Production Brief",),
    "creative_director": ("Creative Direction",),
    "scriptwriter": ("Episode Script",),
    "character_designer": ("Character Design",),
    "storyboard_agent": ("Storyboard",),
    "image_video_generation": ("Image Prompt", "Video Prompt"),
    "quality_control": ("QC Report",),
}


def build_agent_registry(provider: LLMProvider) -> AgentRegistry:
    registry = AgentRegistry()
    for agent_class in AGENT_CLASSES:
        registry.register(agent_class(provider=provider))
    return registry


def artifact_contents_for_agent(
    agent_code: str,
    output: BaseModel,
) -> list[tuple[str, dict[str, object]]]:
    serialized = output.model_dump(mode="json")
    if agent_code == "image_video_generation":
        return [
            (
                "Image Prompt",
                {
                    "prompts": serialized["image_prompts"],
                    "visual_references": serialized["visual_references"],
                    "metadata_notes": serialized["metadata_notes"],
                },
            ),
            (
                "Video Prompt",
                {
                    "prompts": serialized["video_prompts"],
                    "visual_references": serialized["visual_references"],
                    "metadata_notes": serialized["metadata_notes"],
                },
            ),
        ]

    artifact_type = ARTIFACT_TYPES_BY_AGENT.get(agent_code)
    if artifact_type is None or len(artifact_type) != 1:
        raise ValueError(f"No artifact mapping is defined for agent '{agent_code}'.")
    return [(artifact_type[0], serialized)]
