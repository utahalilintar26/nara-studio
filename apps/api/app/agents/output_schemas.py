from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

AgentCode = Literal[
    "studio_director",
    "creative_director",
    "scriptwriter",
    "character_designer",
    "storyboard_agent",
    "image_video_generation",
    "quality_control",
]


class AgentOutputModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ProductionStep(AgentOutputModel):
    sequence: int = Field(ge=1)
    agent_code: AgentCode
    objective: str = Field(min_length=1)
    required_inputs: list[str]


class StudioDirectorOutput(AgentOutputModel):
    episode_understanding: str = Field(min_length=1)
    workflow_steps: list[ProductionStep] = Field(min_length=1)


class CreativeDirectionOutput(AgentOutputModel):
    concept_title: str = Field(min_length=1)
    concept_summary: str = Field(min_length=1)
    theme: str = Field(min_length=1)
    message: str = Field(min_length=1)
    tone: str = Field(min_length=1)
    mood: str = Field(min_length=1)
    visual_direction: str = Field(min_length=1)
    channel_consistency_notes: list[str]


class DialogueLine(AgentOutputModel):
    character: str = Field(min_length=1)
    line: str = Field(min_length=1)
    delivery: str | None = None


class ScriptScene(AgentOutputModel):
    scene_number: int = Field(ge=1)
    setting: str = Field(min_length=1)
    action: str = Field(min_length=1)
    dialogue: list[DialogueLine]


class ScriptwriterOutput(AgentOutputModel):
    title: str = Field(min_length=1)
    logline: str = Field(min_length=1)
    synopsis: str = Field(min_length=1)
    conflict: str = Field(min_length=1)
    resolution: str = Field(min_length=1)
    scenes: list[ScriptScene] = Field(min_length=1)
    estimated_duration_seconds: int = Field(gt=0)


class CharacterDesignProposal(AgentOutputModel):
    character_code: str | None = None
    name: str | None = None
    physical_appearance_proposal: str | None = None
    clothing_proposal: str | None = None
    color_proposal: list[str]
    expression_proposal: str | None = None
    reference_consistency_notes: str = Field(min_length=1)
    canon_status: Literal["Draft"] = "Draft"


class CharacterDesignerOutput(AgentOutputModel):
    proposals: list[CharacterDesignProposal] = Field(min_length=1)


class StoryboardShot(AgentOutputModel):
    shot_number: int = Field(ge=1)
    camera_angle: str = Field(min_length=1)
    framing: str = Field(min_length=1)
    camera_movement: str = Field(min_length=1)
    visual_description: str = Field(min_length=1)
    duration_seconds: int | None = Field(default=None, gt=0)


class StoryboardScene(AgentOutputModel):
    scene_number: int = Field(ge=1)
    scene_heading: str = Field(min_length=1)
    shots: list[StoryboardShot] = Field(min_length=1)


class StoryboardOutput(AgentOutputModel):
    scenes: list[StoryboardScene] = Field(min_length=1)


class ImagePrompt(AgentOutputModel):
    purpose: str = Field(min_length=1)
    prompt: str = Field(min_length=1)
    negative_prompt: str | None = None


class VideoPrompt(AgentOutputModel):
    purpose: str = Field(min_length=1)
    prompt: str = Field(min_length=1)
    camera_movement: str = Field(min_length=1)
    negative_prompt: str | None = None


class ImageVideoGenerationOutput(AgentOutputModel):
    image_prompts: list[ImagePrompt] = Field(min_length=1)
    video_prompts: list[VideoPrompt] = Field(min_length=1)
    visual_references: list[str]
    metadata_notes: list[str]


class QCCheck(AgentOutputModel):
    criterion: str = Field(min_length=1)
    status: Literal["Pass", "Fail", "Not Assessed"]
    score: int | None = Field(default=None, ge=0, le=100)
    findings: str = Field(min_length=1)


class QualityControlOutput(AgentOutputModel):
    overall_score: int = Field(ge=0, le=100)
    status: Literal["Passed", "Needs Revision", "Needs Human Review"]
    checks: list[QCCheck] = Field(min_length=1)
    critical_failures: list[str]
    recommendations: list[str]
