"""G6: blind solve. A second solver sees ONLY instruction.md and the repository source (what an
evaluated agent sees: no reference patch, no tests, no knowledge bundle) and implements the
feature. It is graded with the hidden feature tests using the brief's reward formula. It gets
feedback only on edits that fail to apply or do not parse, never on hidden test results.

If it does not reach 1.0, a judge reads the spec next to the failing hidden tests and decides
whether those tests check behaviour the spec does not state (spec_gap -> gate fails, the spec
must be rewritten) or the spec covers them and the solver simply got it wrong (solver_error ->
gate passes and the task is recorded as harder). With a 7B local judge this verdict is advisory
and is stored with its reasoning for human review.
"""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

from pydantic import BaseModel, Field

from ..config import LLM, RepoConfig
from ..edits import apply_edits, discard_tree, fresh_tree, syntax_problems, tree_diff
from ..llm import LLMError, OllamaClient
from ..llm.prompts import build_prompt
from ..llm.schemas import BuildAttempt
from ..docker import run_in_image
from ..models import GateResult, TaskDraft
from ..stages.baseline import base_tag
from ..stages.assemble import grade_patch
from ..stages.build import BUILD_CTX, source_context


class BlindJudge(BaseModel):
    cause: str = Field(description="spec_gap | solver_error")
    uncovered_tests: list[str] = Field(description="failing tests whose checked behaviour is "
                                                   "NOT stated in the specification")
    reason: str


def spec_class_names(repo: RepoConfig, instruction: str) -> list[str]:
    """CamelCase names the spec's Public API section says the package exposes."""
    m = re.search(r"^## Public API\s*\n(.*?)(?=^## |\Z)", instruction, re.M | re.S)
    text = m.group(1) if m else ""
    names = re.findall(rf"\b{repo.slug}\.([A-Z][A-Za-z0-9]+)", text)
    names += re.findall(r"\bclass\s+([A-Z][A-Za-z0-9]+)", text)
    return sorted(set(names))


def smoke_problems(repo: RepoConfig, tree: Path, names: list[str]) -> list[str]:
    """Import the package from the candidate source in the task image and check the names the
    spec promises. Uses only information from instruction.md."""
    code = (f"import {repo.slug}\nmissing = [n for n in {names!r} if not hasattr({repo.slug}, n)]"
            f"\nprint('MISSING', missing) if missing else print('OK')")
    proc = run_in_image(base_tag(repo), ["python", "-c", code],
                        mounts=[(tree / repo.src_dir, f"{repo.workdir}/{repo.src_dir}", "ro")],
                        workdir=repo.workdir)
    out = proc.stdout.strip()
    if proc.returncode >= 125:
        raise RuntimeError(f"docker could not run the smoke check: {out[-300:]}")
    if proc.returncode != 0:
        return [f"`import {repo.slug}` fails with your change:\n" + out[-1200:]]
    if out.startswith("MISSING"):
        return [f"the specification says {repo.slug} exposes {names}, but these are missing: "
                f"{out[8:]} (export them from src/{repo.slug}/__init__.py)"]
    return []


def blind_attempt(repo: RepoConfig, draft: TaskDraft, client: OllamaClient, seed: int,
                  max_rounds: int = 3, check_p2p: bool = True) -> dict:
    """One blind implementation, graded with the hidden tests. Returns the grade dict."""
    probe = fresh_tree(repo, "tw-ctx-")
    try:
        context, example = source_context(repo, probe, draft.axis)
    finally:
        discard_tree(probe)
    system, user = build_prompt(draft.instruction_md, context, example, "", write_tests=False)
    names = spec_class_names(repo, draft.instruction_md)
    feedback, patch, problems = "", "", []
    for rnd in range(1, max_rounds + 1):
        try:
            attempt = client.structured(system, user + feedback, BuildAttempt, stage="g6-blind",
                                        temperature=0.3, num_predict=4096, num_ctx=BUILD_CTX,
                                        seed=seed + rnd)
        except LLMError as exc:
            return {"reward": 0.0, "error": f"LLM: {exc}", "rounds": rnd}
        tree = fresh_tree(repo)
        try:
            problems = apply_edits(repo, tree, attempt.edits)
            patch, changed = tree_diff(repo, tree)
            if not patch.strip():
                problems.append("the edits changed nothing under src/click/")
            problems += syntax_problems(tree, changed)
            if not problems:
                problems += smoke_problems(repo, tree, names)
        finally:
            discard_tree(tree)
        if not problems:
            break
        feedback = ("\n\n# Your previous attempt could not be applied\n- " + "\n- ".join(problems)
                    + "\nReturn a corrected, complete attempt.")
    if problems:
        return {"reward": 0.0, "applies": False, "problems": problems, "rounds": max_rounds,
                "patch": patch}
    grade = grade_patch(repo, patch, draft.feature_test_name, draft.feature_test_code,
                        draft.fail_to_pass, check_p2p=check_p2p)
    grade["patch"] = patch
    return grade


def blind_gate(repo: RepoConfig, draft: TaskDraft, run_dir: Path,
               client: OllamaClient | None = None) -> GateResult:
    client = client or OllamaClient(stage="g6-blind", manifest=run_dir / "llm_calls.jsonl")
    try:
        client.ping()
        grade = blind_attempt(repo, draft, client, seed=LLM.seed + 100)
    except Exception as exc:  # fail closed: an error is never a pass
        return GateResult(gate="G6-blind", passed=False, detail={"error": str(exc)[:2000]})
    detail = {k: v for k, v in grade.items() if k != "patch"}
    out = run_dir / "blind" / draft.task_id
    out.mkdir(parents=True, exist_ok=True)
    (out / "blind.patch").write_text(grade.get("patch", ""))
    if grade.get("reward") == 1.0:
        detail["verdict"] = "solved"
        passed = True
    elif not grade.get("applies", True) or grade.get("error") or grade.get("load_error"):
        # The solver never produced code that loads and exposes the specified names, so the
        # hidden tests say nothing about the spec. Recorded as a solver failure (task is hard
        # for this solver); not evidence of a spec gap.
        detail["verdict"] = "inconclusive: solver could not produce working code"
        detail["conclusive"] = False
        passed = True
    else:
        judge = judge_blind(client, draft, grade.get("failing", []))
        detail["judge"] = judge
        passed = judge.get("cause") == "solver_error"
        detail["verdict"] = ("spec covers the failing tests; task is hard for this solver"
                             if passed else "spec gap: rewrite the spec")
    (out / "result.json").write_text(json.dumps(detail, indent=2))
    return GateResult(gate="G6-blind", passed=passed, detail=detail)


def _test_sources(code: str, nodeids: list[str], limit: int = 6000) -> str:
    wanted = {n.split("::")[-1].split("[")[0] for n in nodeids}
    out = []
    for node in ast.parse(code).body:
        if isinstance(node, ast.FunctionDef) and node.name in wanted:
            out.append(ast.get_source_segment(code, node) or "")
    return "\n\n".join(out)[:limit]


def judge_blind(client: OllamaClient, draft: TaskDraft, failing: list[str]) -> dict:
    system = ("You check a coding task's specification against its hidden tests. A test is "
              "'uncovered' if it checks a behaviour, name, value or error text that the "
              "specification does not state (examples count only if they are exact).")
    user = (f"# Specification\n{draft.instruction_md}\n\n# Hidden tests the solver failed\n"
            f"```python\n{_test_sources(draft.feature_test_code, failing)}\n```\n\n"
            "If any failing test is uncovered, cause = spec_gap; otherwise cause = solver_error.")
    try:
        return client.structured(system, user, BlindJudge, stage="g6-judge",
                                 num_ctx=BUILD_CTX).model_dump()
    except LLMError as exc:
        return {"cause": "unknown", "reason": f"judge error: {exc}", "uncovered_tests": []}
