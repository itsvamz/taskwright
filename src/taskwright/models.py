"""Typed artefacts passed between pipeline stages."""

from __future__ import annotations

from pydantic import BaseModel, Field


class FeatureIdea(BaseModel):
    """Output of the ideation stage (S2)."""

    slug: str = Field(description="kebab-case id, e.g. 'duration-type'")
    title: str
    axis: str = Field(description="variation axis id, e.g. 'A-param-type'")
    motivation: str
    public_api: str = Field(description="exact names/signatures the feature adds")
    behaviour_rules: list[str]
    edge_cases: list[str]
    files_likely_touched: list[str]
    difficulty_guess: str = Field(description="easy | medium | hard")
    new_names: list[str] = Field(default_factory=list, description="public names it adds")


class TaskDraft(BaseModel):
    """Everything needed to render one Harbor task package."""

    task_id: str  # e.g. "click-duration-type"
    title: str  # one sentence, goes to task.toml description
    keywords: list[str]
    axis: str
    difficulty: str = "unmeasured"
    origin: str = "generated"  # "generated" or "golden-fixture"
    instruction_md: str
    feature_patch: str  # unified diff touching only the repo's src dir
    feature_test_name: str  # e.g. "test_feature_duration_type.py"
    feature_test_code: str
    fail_to_pass: list[str] = Field(default_factory=list)
    pass_to_pass: list[str] = Field(default_factory=list)


class GateResult(BaseModel):
    gate: str
    passed: bool
    detail: dict = Field(default_factory=dict)
