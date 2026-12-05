"""S3: spec writer -> instruction.md (local LLM via Ollama).

Turns an accepted FeatureIdea into a structured FeatureSpec and renders instruction.md. Every
behaviour a test may assert must appear as a numbered rule; G6 (blind solve) and G7 (rubric
criterion `behavior_in_task_description`) check that afterwards.
"""

from __future__ import annotations

import json
from pathlib import Path

from ..config import RepoConfig
from ..llm import LLMError, OllamaClient
from ..llm.prompts import spec_prompt
from ..llm.schemas import FeatureSpec
from ..models import FeatureIdea, TaskDraft
from .knowledge import api_excerpt, axis_info


def render_instruction(title: str, s: FeatureSpec) -> str:
    lines = [f"# {title}", "", "## Background", "", s.background.strip(), "",
             "## Public API", "", s.public_api.strip(), "", "## Required behaviour", ""]
    lines += [f"{i}. {r.strip()}" for i, r in enumerate(s.behaviour_rules, 1)]
    lines += ["", "## Examples", ""] + [f"- {e.strip()}" for e in s.examples]
    lines += ["", "## Edge cases and errors", ""] + [f"- {e.strip()}" for e in
                                                      s.edge_cases_and_errors]
    lines += ["", "## Out of scope", "", s.out_of_scope.strip(), ""]
    return "\n".join(lines).rstrip() + "\n"


def spec(repo: RepoConfig, idea: FeatureIdea, bundle: Path, run_dir: Path,
         client: OllamaClient | None = None) -> TaskDraft:
    client = client or OllamaClient(stage="s3-spec", manifest=run_dir / "llm_calls.jsonl")
    _, _, module_file, _, how = axis_info(idea.axis)
    system, user = spec_prompt(idea.model_dump(exclude={"new_names"}), how,
                               api_excerpt(bundle, module_file))
    try:
        s = client.structured(system, user, FeatureSpec, stage="s3-spec", num_predict=3072)
    except LLMError as exc:
        raise RuntimeError(f"spec writing failed for {idea.slug}: {exc}") from exc

    task_id = f"{repo.slug}-{idea.slug}"
    draft = TaskDraft(
        task_id=task_id,
        title=idea.title.rstrip(".") + ".",
        keywords=[repo.slug, "python", "feature", idea.axis.split("-", 1)[1]],
        axis=idea.axis,
        origin="generated",
        instruction_md=render_instruction(idea.title.rstrip("."), s),
        feature_patch="",
        feature_test_name=f"test_feature_{idea.slug.replace('-', '_')}.py",
        feature_test_code="",
    )
    out = run_dir / "spec"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{task_id}.json").write_text(s.model_dump_json(indent=2))
    (out / f"{task_id}.md").write_text(draft.instruction_md)
    (out / f"{task_id}.draft.json").write_text(draft.model_dump_json(indent=2))
    (out / f"{task_id}.idea.json").write_text(json.dumps(idea.model_dump(), indent=2))
    return draft


def load_draft(run_dir: Path, task_id: str) -> TaskDraft:
    path = run_dir / "spec" / f"{task_id}.draft.json"
    if not path.exists():
        raise FileNotFoundError(f"no spec draft at {path}: run `taskwright spec` first")
    return TaskDraft.model_validate_json(path.read_text())
