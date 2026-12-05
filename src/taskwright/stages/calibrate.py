"""S7: difficulty calibration from measured solve rates, not guesses.

Each solver (a local Ollama model) makes k blind attempts with different seeds. An attempt sees
only instruction.md and the repository source, and is graded with the hidden tests using the
brief's reward formula (see gates/blind.py). The label comes from the best solver's mean reward:

  >= 0.8 easy    >= 0.4 medium    otherwise hard

The label and per-solver rewards are written into task.toml [metadata] and runs/<run>/calibrate/.
"""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path

from ..config import LLM, RepoConfig
from ..gates.blind import blind_attempt
from ..llm import OllamaClient
from ..llm.schemas import Difficulty
from ..models import TaskDraft


def label_for(mean_reward: float) -> str:
    return "easy" if mean_reward >= 0.8 else "medium" if mean_reward >= 0.4 else "hard"


def calibrate(repo: RepoConfig, task_dir: Path, run_dir: Path, solvers: list[str] | None = None,
              k: int = 2) -> Difficulty:
    draft = draft_from_task(task_dir)
    rates: dict[str, float] = {}
    attempts: dict[str, list[dict]] = {}
    for model in solvers or [LLM.model]:
        client = OllamaClient(model=model, stage="s7-calibrate",
                              manifest=run_dir / "llm_calls.jsonl")
        client.ping()
        rows = []
        for i in range(k):
            g = blind_attempt(repo, draft, client, seed=LLM.seed + 1000 + i)
            rows.append({k2: v for k2, v in g.items() if k2 != "patch"})
        attempts[model] = rows
        rates[model] = round(sum(r.get("reward", 0.0) for r in rows) / k, 3)
    best = max(rates.values()) if rates else 0.0
    diff = Difficulty(task_id=task_dir.name, label=label_for(best), pass_rate=rates,
                      reason=f"best mean reward {best} over {k} blind attempts per solver")
    out = run_dir / "calibrate"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{task_dir.name}.json").write_text(json.dumps(
        {**diff.model_dump(), "attempts": attempts}, indent=2))
    toml_path = task_dir / "task.toml"
    text = toml_path.read_text()
    text = re.sub(r'^difficulty = ".*"$', f'difficulty = "{diff.label}"', text, count=1,
                  flags=re.M)
    toml_path.write_text(text)
    return diff


def draft_from_task(task_dir: Path) -> TaskDraft:
    """Rebuild a TaskDraft from a packaged task directory."""
    cfg = tomllib.loads((task_dir / "task.toml").read_text())
    test_file = next((task_dir / "tests").glob("test_feature_*.py"))
    return TaskDraft(
        task_id=task_dir.name, title=cfg["task"]["description"],
        keywords=cfg["task"]["keywords"], axis=cfg["metadata"]["variation_axis"],
        difficulty=cfg["metadata"].get("difficulty", "unmeasured"),
        origin=cfg["metadata"].get("origin", "generated"),
        instruction_md=(task_dir / "instruction.md").read_text(),
        feature_patch=(task_dir / "solution" / "feature.patch").read_text(),
        feature_test_name=test_file.name, feature_test_code=test_file.read_text(),
        fail_to_pass=json.loads((task_dir / "tests" / "fail_to_pass.json").read_text()),
        pass_to_pass=json.loads((task_dir / "tests" / "pass_to_pass.json").read_text()),
    )
