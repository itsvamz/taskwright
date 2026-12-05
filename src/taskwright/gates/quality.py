"""G7: quality gate. Harbor's own default task-quality rubric, judged locally.

`harbor check` runs the rubric through an agent whose default is claude-code with a paid Claude
model, so instead we load the very same rubric file from the installed Harbor package
(harbor/cli/quality_checker/default-rubric.toml) and evaluate it with:

* deterministic checks for the mechanical criteria (what the Dockerfile copies and installs), and
* the local Ollama model for the judgement criteria, one criterion per call (small models answer
  one focused question far more reliably than eleven at once), with a constrained verdict enum.

Waivers are explicit and reported, never silent: `test_deps_in_image` is waived because pytest is
Click's own test runner, needed both by the agent and by the verifier, which runs with no network
and so cannot install it in test.sh.
"""

from __future__ import annotations

import re
import shutil
import tomllib
from pathlib import Path
from typing import Literal

from pydantic import BaseModel

from ..llm import LLMError, OllamaClient
from ..llm.prompts import JUDGE_SYSTEM
from ..models import GateResult

WAIVERS = {
    "test_deps_in_image": "pytest is the repository's own test runner; the verifier runs with "
                          "network_mode=no-network, so it must be present in the image.",
}
LLM_FILES = {  # which files each judgement criterion needs to see
    "behavior_in_task_description": ("instruction", "tests"),
    "behavior_in_tests": ("instruction", "tests"),
    "informative_test_structure": ("tests",),
    "anti_cheating_measures": ("instruction", "dockerfile", "task_toml"),
    "structured_data_schema": ("instruction",),
    "typos": ("instruction", "tests"),
    "hardcoded_solution": ("solve",),
    "file_reference_mentioned": ("instruction", "tests"),
}


class Verdict(BaseModel):
    verdict: Literal["PASS", "FAIL", "NOT_APPLICABLE"]
    explanation: str


def harbor_rubric() -> list[dict]:
    exe = shutil.which("harbor")
    if not exe:
        raise FileNotFoundError("harbor is not installed")
    tool_root = Path(exe).resolve().parent.parent
    hits = list(tool_root.glob("lib/python*/site-packages/harbor/cli/quality_checker/"
                               "default-rubric.toml"))
    if not hits:
        raise FileNotFoundError(f"Harbor's default-rubric.toml not found under {tool_root}")
    return tomllib.loads(hits[0].read_text())["criteria"]


def _files(task_dir: Path) -> dict[str, str]:
    tests = sorted((task_dir / "tests").glob("test_feature_*.py"))
    return {
        "instruction": (task_dir / "instruction.md").read_text(),
        "tests": tests[0].read_text()[:9000] if tests else "",
        "dockerfile": (task_dir / "environment" / "Dockerfile").read_text(),
        "task_toml": (task_dir / "task.toml").read_text(),
        "solve": (task_dir / "solution" / "solve.sh").read_text(),
    }


def deterministic(name: str, files: dict[str, str]) -> tuple[str, str] | None:
    docker = files["dockerfile"]
    if name == "tests_or_solution_in_image":
        bad = re.findall(r"^\s*(?:COPY|ADD)\s.*\b(tests|solution)\b", docker, re.M | re.I)
        return ("FAIL", f"Dockerfile copies {bad}") if bad else (
            "PASS", "Dockerfile has no COPY/ADD of tests/ or solution/")
    if name == "pinned_dependencies":
        reqs = []
        for line in re.findall(r"pip install([^\n]*)", docker):
            reqs += [t.strip("\"'") for t in line.split() if not t.startswith("-") and t != "."]
        unpinned = [r for r in reqs if "==" not in r and "@" not in r]
        return ("FAIL", f"unpinned: {unpinned}") if unpinned else (
            "PASS", f"pip packages pinned: {reqs}; the repo itself is pinned to a commit")
    return None


def quality_gate(task_dir: Path, client: OllamaClient | None = None,
                 run_dir: Path | None = None) -> GateResult:
    try:
        rubric = harbor_rubric()
    except Exception as exc:
        return GateResult(gate="G7-quality", passed=False, detail={"error": str(exc)})
    files = _files(task_dir)
    client = client or OllamaClient(stage="g7-quality",
                                    manifest=(run_dir / "llm_calls.jsonl") if run_dir else None)
    rows, llm_down = {}, None
    for c in rubric:
        name = c["name"]
        if name in WAIVERS:
            rows[name] = {"verdict": "WAIVED", "by": "policy", "explanation": WAIVERS[name]}
            continue
        det = deterministic(name, files)
        if det:
            rows[name] = {"verdict": det[0], "by": "deterministic", "explanation": det[1]}
            continue
        if llm_down:
            rows[name] = {"verdict": "ERROR", "by": "llm", "explanation": llm_down}
            continue
        shown = "\n\n".join(f"## {k}\n```\n{files[k]}\n```"
                            for k in LLM_FILES.get(name, ("instruction", "tests")))
        user = (f"Criterion: {name}\n{c['description']}\n\nGuidance: {c['guidance']}\n\n"
                f"Files (tests/ and solution/ are hidden from the agent):\n{shown}")
        try:
            v = client.structured(JUDGE_SYSTEM, user, Verdict, stage="g7-quality",
                                  num_ctx=12288, num_predict=512)
            rows[name] = {"verdict": v.verdict, "by": client.model,
                          "explanation": v.explanation}
        except LLMError as exc:
            llm_down = str(exc)[:300]
            rows[name] = {"verdict": "ERROR", "by": "llm", "explanation": llm_down}
    failed = [k for k, v in rows.items() if v["verdict"] in ("FAIL", "ERROR")]
    return GateResult(gate="G7-quality", passed=not failed,
                      detail={"rubric": "harbor default-rubric.toml", "criteria": rows,
                              "failed": failed})
