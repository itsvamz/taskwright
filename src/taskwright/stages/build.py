"""S4: build agent (local LLM via Ollama): implement the feature and write its tests.

A propose -> verify -> repair loop designed for small local models:

  1. The model sees the spec plus the relevant source (whole small files; outline + tail of big
     ones; one in-repo example class) and returns a BuildAttempt: search/replace edits and a
     pytest module, as schema-constrained JSON.
  2. The harness applies the edits to a fresh scratch copy of the base commit, sandboxed to
     src/click/ (edits.py), and syntax-checks the result. Problems are fed back without Docker.
  3. The feature tests run in the task image against the patched source; failures and pytest's
     own output are fed back.
  4. Once they pass, `check_feature` (the exact check packaging uses) must pass too: tests fail on
     the base commit, pass with the patch, and every pass_to_pass test still passes.

Each round starts from the untouched base commit, so a bad edit can never accumulate. Every round
is logged to runs/<run>/build/<task_id>/trace.jsonl.
"""

from __future__ import annotations

import ast
import json
import time
from pathlib import Path

from ..config import LLM, RepoConfig
from ..edits import (apply_edits, class_source, discard_tree, file_context, fresh_tree,
                     normalize_path, syntax_problems, tree_diff, EditError)
from ..llm import LLMError, OllamaClient
from ..llm.prompts import build_prompt
from ..llm.schemas import BuildAttempt
from ..models import TaskDraft
from .assemble import FeatureCheckError, check_feature
from .baseline import SuiteError, base_tag, run_suite_detail
from .knowledge import axis_info

MAX_ROUNDS = 4
BUILD_CTX = 12288
EXAMPLES = {"A-param-type": ("types.py", "UUIDParameterType")}


class BuildError(RuntimeError):
    pass


def source_context(repo: RepoConfig, tree: Path, axis: str,
                   extra_files: list[str] | None = None) -> tuple[str, str]:
    """(context, example) for the prompt: the axis module, __init__.py, up to 2 extra files."""
    _, _, module_file, _, _ = axis_info(axis)
    pkg = f"{repo.src_dir}/{repo.slug}/"
    rels = [pkg + module_file, pkg + "__init__.py"]
    for f in extra_files or []:
        try:
            rel = normalize_path(repo, f)
        except EditError:
            continue
        if rel not in rels and (tree / rel).exists() and len(rels) < 4:
            rels.append(rel)
    context = "\n".join(file_context(tree / r, r, max_chars=6000 if r.endswith("__init__.py")
                                     else 9000) for r in rels)
    example = ""
    if axis in EXAMPLES:
        mod, cls = EXAMPLES[axis]
        src = class_source(tree / (pkg + mod), cls)
        if src:
            example = f"\n# Example of an existing class in {pkg}{mod}\n```python\n{src}\n```\n"
    return context, example


PRELUDE = ("import pytest\nimport click\nfrom click import *  # noqa: F401,F403\n"
           "from click.testing import CliRunner\n")


def tidy_tests(code: str) -> str:
    """Fix the two slips small models make most: a real line break inside a quoted string
    (rejoined as an escaped newline) and missing imports of click / the new names."""
    prelude = set(PRELUDE.splitlines())
    lines = [ln for ln in code.splitlines() if ln not in prelude]  # idempotent across rounds
    for _ in range(40):
        try:
            ast.parse("\n".join(lines))
            break
        except SyntaxError as exc:
            n = (exc.lineno or 0) - 1
            if "unterminated string" not in str(exc) or not 0 <= n < len(lines) - 1:
                break
            lines[n:n + 2] = [lines[n] + "\\n" + lines[n + 1].lstrip()]
    for _ in range(10):  # any other syntax error: drop the one top-level block that holds it
        try:
            ast.parse("\n".join(lines))
            break
        except SyntaxError as exc:
            n = min(max((exc.lineno or 1) - 1, 0), len(lines) - 1)
            start = n
            while start > 0 and not lines[start].startswith(("def ", "@", "class ")):
                start -= 1
            while start > 0 and lines[start - 1].startswith("@"):
                start -= 1
            end = n + 1
            while end < len(lines) and (not lines[end].strip() or lines[end][0] in " \t)]}"):
                end += 1
            if start == 0 and not lines[0].startswith(("def ", "@", "class ")):
                break
            del lines[start:end]
    return PRELUDE + "\n".join(lines) + "\n"


MIN_TESTS = 5   # a task needs at least this many feature tests after pruning


def drop_tests(code: str, names: set[str]) -> str:
    """Remove the named top-level test functions (with their decorators)."""
    lines = code.splitlines()
    spans = [(min([d.lineno for d in n.decorator_list] + [n.lineno]) - 1, n.end_lineno)
             for n in ast.parse(code).body
             if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name in names]
    for a, b in sorted(spans, reverse=True):
        del lines[a:b]
    return "\n".join(lines) + "\n"


def pytest_tail(output: str, limit: int = 3000) -> str:
    lines = [ln for ln in output.splitlines() if ln.strip()]
    return "\n".join(lines[-80:])[-limit:]


class Trace:
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)

    def __call__(self, **entry) -> None:
        with self.path.open("a") as fh:
            fh.write(json.dumps({"ts": round(time.time(), 1), **entry}) + "\n")


def build(repo: RepoConfig, draft: TaskDraft, run_dir: Path, client: OllamaClient | None = None,
          extra_files: list[str] | None = None, max_rounds: int = MAX_ROUNDS) -> TaskDraft:
    """Return the draft with feature_patch, feature_test_code and fail_to_pass filled in."""
    client = client or OllamaClient(stage="s4-build", manifest=run_dir / "llm_calls.jsonl")
    client.ping()
    image = base_tag(repo)
    out = run_dir / "build" / draft.task_id
    trace = Trace(out / "trace.jsonl")
    target = f"{repo.tests_dir}/{draft.feature_test_name}"

    probe = fresh_tree(repo, "tw-ctx-")
    try:
        context, example = source_context(repo, probe, draft.axis, extra_files)
    finally:
        discard_tree(probe)

    system, first_user = build_prompt(draft.instruction_md, context, example, "", True)
    messages = [{"role": "system", "content": system}, {"role": "user", "content": first_user}]
    for rnd in range(1, max_rounds + 1):
        try:
            attempt = client.structured(messages[0]["content"], messages[-1]["content"]
                                        if rnd == 1 else _followup(messages), BuildAttempt,
                                        stage="s4-build", temperature=0.2, num_predict=4096,
                                        num_ctx=BUILD_CTX, seed=LLM.seed + rnd)
        except LLMError as exc:
            trace(round=rnd, error=str(exc))
            raise BuildError(f"LLM call failed: {exc}") from exc
        attempt = attempt.model_copy(update={"test_code": tidy_tests(attempt.test_code)})
        (out / f"attempt-{rnd}.json").write_text(attempt.model_dump_json(indent=2))

        feedback, done = _verify(repo, image, draft, attempt, target, trace, rnd)
        if done is not None:
            (out / "evidence.json").write_text(json.dumps(done[1], indent=2))
            trace(round=rnd, result="success", fail_to_pass=len(done[0].fail_to_pass))
            return done[0]
        messages = messages[:2] + [
            {"role": "assistant", "content": attempt.model_dump_json()},
            {"role": "user", "content": feedback},
        ]
    raise BuildError(f"build agent did not converge in {max_rounds} rounds for {draft.task_id}; "
                     f"see {out / 'trace.jsonl'}")


def _followup(messages: list[dict]) -> str:
    """Single-turn prompt for the repair round: original request + last attempt + feedback.
    (Small models follow one well-formed request better than a long multi-turn history.)"""
    return (messages[1]["content"] + "\n\n# Your previous attempt\n" + messages[2]["content"]
            + "\n\n# What went wrong\n" + messages[3]["content"]
            + "\n\nReturn a complete corrected attempt: all edits again (they are applied to the "
              "ORIGINAL files), and the full test_code.")


def _verify(repo: RepoConfig, image: str, draft: TaskDraft, attempt: BuildAttempt, target: str,
            trace: Trace, rnd: int) -> tuple[str, tuple[TaskDraft, dict] | None]:
    tree = fresh_tree(repo)
    try:
        problems = apply_edits(repo, tree, attempt.edits)
        if not attempt.test_code.strip():
            problems.append("test_code is empty: write the pytest module")
        patch, changed = tree_diff(repo, tree)
        if not patch.strip():
            problems.append("the edits changed nothing under src/click/")
        problems += syntax_problems(tree, changed, {draft.feature_test_name: attempt.test_code})
        if any("unterminated string" in p for p in problems):
            problems.append("a quoted string contains a real line break. Do not put newlines "
                            "inside '...' strings; compare with result.output.strip() == "
                            "'#FF0000' style checks instead")
        if problems:
            trace(round=rnd, stage="apply", problems=problems, plan=attempt.plan)
            return "Problems applying your attempt:\n- " + "\n- ".join(problems), None

        def run(code: str):
            return run_suite_detail(repo, image, extra_args=[target, "--tb=short"],
                                    src_override=tree / repo.src_dir,
                                    extra_tests={draft.feature_test_name: code})
        try:
            results, output = run(attempt.test_code)
        except SuiteError as exc:  # e.g. the edits broke `import click`: tell the model
            trace(round=rnd, stage="suite-error", problems=str(exc)[-1500:])
            if "circular import" in str(exc):
                return ("Your edit causes a circular import. Inside src/click/ never write "
                        "`from click import ...` or `import click`: use names defined in the same "
                        "module, or relative imports such as `from .core import Context`.\n"
                        f"{str(exc)[-1200:]}"), None
            return ("pytest could not even start with your change (fix the implementation so "
                    f"`import click` works):\n{str(exc)[-2500:]}"), None
        failing = sorted(t for t, o in results.items() if o != "passed")
        trace(round=rnd, stage="feature-tests", total=len(results), failing=len(failing),
              plan=attempt.plan, changed=changed)
        # Keep only the tests the reference implementation passes (they are still checked to
        # fail on unmodified Click below), if enough remain to specify the feature.
        bad = {t.split("::")[-1].split("[")[0] for t in failing}
        keep = [t for t in results if t.split("::")[-1].split("[")[0] not in bad]
        if failing and len(keep) >= MIN_TESTS:
            pruned = drop_tests(attempt.test_code, bad)
            try:
                results, output = run(pruned)
            except SuiteError:
                results = {}
            if results and all(o == "passed" for o in results.values()):
                trace(round=rnd, stage="pruned", dropped=sorted(bad), kept=len(results))
                attempt = attempt.model_copy(update={"test_code": pruned})
                failing = []
        if not results or failing:
            return (f"{len(failing)} of {len(results)} feature tests did not pass with your "
                    f"implementation. Fix the implementation (or a test that contradicts the "
                    f"specification). pytest output:\n{pytest_tail(output)}"), None

        try:
            f2p, evidence = check_feature(repo, patch, draft.feature_test_name, attempt.test_code)
        except FeatureCheckError as exc:
            trace(round=rnd, stage="check-feature", problems=str(exc)[:1500])
            return f"The full check failed:\n{str(exc)[:2500]}", None
        new = draft.model_copy(update={"feature_patch": patch,
                                       "feature_test_code": attempt.test_code,
                                       "fail_to_pass": f2p})
        return "", (new, evidence)
    finally:
        discard_tree(tree)
