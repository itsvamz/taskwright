"""JSON schemas for structured LLM outputs. Ollama constrains decoding to these schemas."""

from __future__ import annotations

from typing import Annotated

from pydantic import BaseModel, Field

from ..edits import Edit


class IdeaDraft(BaseModel):
    """One feature candidate proposed by the ideation stage (S2). The harness adds the axis."""

    slug: str = Field(description="short kebab-case id, e.g. 'duration-type'")
    title: str = Field(description="one sentence: what the feature adds")
    motivation: str = Field(description="why Click users need this")
    public_api: str = Field(description="exact NEW names and signatures the feature adds, "
                                        "e.g. 'class Duration(ParamType)' or "
                                        "'Option(..., deprecated_alias: str | None = None)'")
    behaviour_rules: list[str] = Field(description="testable behaviour rules, one per item")
    edge_cases: list[str] = Field(description="invalid inputs, bounds, exact error messages")
    files_likely_touched: list[str] = Field(description="files under src/click/ it changes")
    difficulty_guess: str = Field(description="easy | medium | hard")


class FeatureSpec(BaseModel):
    """The full instruction.md content, broken into validated sections (S3)."""

    # Length caps go into the JSON schema, so constrained decoding stops a small model from
    # looping inside one string until it runs out of tokens.
    background: str = Field(max_length=900, description="why the feature exists, 2-4 sentences")
    public_api: str = Field(max_length=700, description="exact class/function names and signatures")
    behaviour_rules: list[Annotated[str, Field(max_length=320)]] = Field(
        min_length=3, max_length=10, description="numbered rules; every test asserts one of these")
    examples: list[Annotated[str, Field(max_length=320)]] = Field(
        max_length=6, description="CLI invocations with expected output")
    edge_cases_and_errors: list[Annotated[str, Field(max_length=320)]] = Field(
        max_length=8, description="invalid inputs and exact error text")
    out_of_scope: str = Field(max_length=500, description="what the feature deliberately does NOT do")


class BuildAttempt(BaseModel):
    """One implementation attempt by the build agent (S4) or blind solver (G6)."""

    plan: str = Field(description="two or three sentences: what you will change and why")
    edits: list[Edit] = Field(description="search/replace edits to files under src/click/")
    test_code: str = Field(default="", description="complete pytest module for the feature "
                                                   "(empty when tests are not requested)")


class WrongImplementation(BaseModel):
    """A plausible but wrong implementation (G5b)."""

    flaw: str = Field(description="the one deliberate mistake, in one sentence")
    edits: list[Edit] = Field(description="search/replace edits to files under src/click/")


class Difficulty(BaseModel):
    """Measured difficulty label from calibration (S7)."""

    task_id: str
    label: str = Field(description="easy | medium | hard")
    pass_rate: dict[str, float] = Field(description="solver -> mean reward")
    reason: str
