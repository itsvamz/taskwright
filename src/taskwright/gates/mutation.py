"""G5: mutation gate. The feature tests must catch wrong implementations.

(a) Mutation testing of the lines the reference patch adds. mutmut-style operators (comparison and
    boolean flips, arithmetic swaps, constant and string-literal changes, None-check inversion)
    are applied one at a time, per file, to the added lines only (docstrings, comments and imports
    are skipped). Each mutant runs the feature tests in the task image. Kill rate must be >= 80%.
(b) LLM-written plausible wrong implementations, one per mistake kind (off-by-one, missed edge
    case, wrong precedence, wrong error text, partial feature). Each must score < 1.0 on the
    hidden tests. At least 3 must be valid (apply cleanly and differ from the reference).

Fail closed everywhere: a Docker/pytest error is an "error", never a kill; an unusable LLM answer
is "invalid", never a kill; the gate fails if anything errored or too few mutants were valid.
"""

from __future__ import annotations

import ast
import json
import re
import shutil
import tempfile
from pathlib import Path

from ..config import LLM, RepoConfig, scratch_dir
from ..edits import apply_edits, discard_tree, fresh_tree, tree_diff
from ..llm import LLMError, OllamaClient
from ..llm.prompts import WRONG_IMPL_SYSTEM, WRONG_IMPL_USER, WRONG_KINDS
from ..llm.schemas import WrongImplementation
from ..models import GateResult, TaskDraft
from ..stages.assemble import grade_patch, patched_src
from ..stages.baseline import SuiteError, base_tag, run_suite
from ..shell import run
from ..stages.build import BUILD_CTX

KILL_THRESHOLD = 0.8
MAX_MUTANTS = 24
MIN_VALID_WRONG = 3

# (name, pattern, replacement). Each is applied to ONE occurrence at a time.
OPERATORS: list[tuple[str, str, str]] = [
    ("eq->ne", r" == ", " != "), ("ne->eq", r" != ", " == "),
    ("lt->le", r" < ", " <= "), ("le->lt", r" <= ", " < "),
    ("gt->ge", r" > ", " >= "), ("ge->gt", r" >= ", " > "),
    ("is-none-flip", r" is not None\b", " is None"), ("is-none-flip2", r" is None\b", " is not None"),
    ("and->or", r" and ", " or "), ("or->and", r" or ", " and "),
    ("not-drop", r"\bnot ", ""),
    ("add->sub", r" \+ ", " - "), ("sub->add", r" - ", " + "),
    ("mul->div", r" \* ", " / "),
    ("true->false", r"\bTrue\b", "False"), ("false->true", r"\bFalse\b", "True"),
    ("int+1", r"(?<![\w.])(\d+)(?![\w.])", None),
    ("str-change", r"(?<![\w])([\"'])([^\"'\\]{2,})\1", None),
    ("return-none", r"^(\s*)return\s+(?!None\b)\S.*$", None),
]


def added_lines_by_file(patch: str, src_dir: str) -> dict[str, list[int]]:
    """{repo-relative path: [line numbers in the NEW file that the patch adds]}."""
    out: dict[str, list[int]] = {}
    path, lineno = None, 0
    for line in patch.splitlines():
        if line.startswith("+++ "):
            p = line[4:].strip()
            path = p[2:] if p.startswith("b/") else None
            if path and not path.startswith(src_dir + "/"):
                path = None
            if path:
                out.setdefault(path, [])
        elif line.startswith("@@"):
            m = re.search(r"\+(\d+)", line)
            lineno = int(m.group(1)) if m else 0
        elif path is None or line.startswith(("diff ", "--- ", "index ", "new file", "\\")):
            continue
        elif line.startswith("+"):
            out[path].append(lineno)
            lineno += 1
        elif line.startswith("-"):
            continue
        else:
            lineno += 1
    return {k: v for k, v in out.items() if v}


def _skippable_lines(source: str) -> set[int]:
    """Docstring lines, so mutants target behaviour rather than documentation."""
    skip: set[int] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = getattr(node, "body", [])
            if body and isinstance(body[0], ast.Expr) and isinstance(
                    getattr(body[0], "value", None), ast.Constant) and isinstance(
                    body[0].value.value, str):
                skip.update(range(body[0].lineno, (body[0].end_lineno or body[0].lineno) + 1))
    return skip


def line_mutants(source: str, line_nos: list[int]) -> list[tuple[int, str, str]]:
    """[(lineno, operator, mutated_source)] for every operator site on the given lines."""
    lines = source.splitlines(keepends=True)
    skip = _skippable_lines(source)
    out = []
    for n in line_nos:
        if n in skip or not (1 <= n <= len(lines)):
            continue
        orig = lines[n - 1]
        stripped = orig.strip()
        if not stripped or stripped.startswith(("#", "import ", "from ", "@")):
            continue
        for name, pat, repl in OPERATORS:
            for m in re.finditer(pat, orig.rstrip("\n"), flags=re.M):
                if name == "int+1":
                    new = orig[:m.start()] + str(int(m.group(1)) + 1) + orig[m.end():]
                elif name == "str-change":
                    # Insert the marker INSIDE the text (after its first space) so a test that
                    # checks a substring of the message still notices; plain "XX...XX" wrapping
                    # survives `assert "text" in output`.
                    q, body = m.group(1), m.group(2)
                    cut = body.find(" ") + 1 or len(body)
                    new = orig[:m.start()] + f"{q}{body[:cut]}XX{body[cut:]}{q}" + orig[m.end():]
                elif name == "return-none":
                    new = f"{m.group(1)}return None\n"
                else:
                    new = orig[:m.start()] + repl + orig[m.end():]
                if new == orig:
                    continue
                mutated = "".join(lines[:n - 1] + [new] + lines[n:])
                try:
                    ast.parse(mutated)
                except SyntaxError:
                    continue
                out.append((n, name, mutated))
                break  # one site per operator per line keeps the count proportional
    return out


def _sample(items: list, k: int) -> list:
    if len(items) <= k:
        return items
    step = len(items) / k
    return [items[int(i * step)] for i in range(k)]


def mutation_score(repo: RepoConfig, draft: TaskDraft, max_mutants: int = MAX_MUTANTS) -> dict:
    image = base_tag(repo)
    target = f"{repo.tests_dir}/{draft.feature_test_name}"
    extra = {draft.feature_test_name: draft.feature_test_code}
    results = []
    with tempfile.TemporaryDirectory(prefix="tw-mut-", dir=scratch_dir()) as tmp:
        correct = patched_src(repo, draft.feature_patch, Path(tmp) / "correct")
        # Sanity: the reference implementation itself must pass, or every mutant would "die".
        ref = run_suite(repo, image, extra_args=[target], src_override=correct, extra_tests=extra)
        if not ref or any(o != "passed" for o in ref.values()):
            return {"passes": False, "error": "reference implementation does not pass its own "
                                              "feature tests", "reference": ref}
        candidates = []
        for rel, nums in added_lines_by_file(draft.feature_patch, repo.src_dir).items():
            inner = rel.removeprefix(repo.src_dir + "/")
            src = (correct / inner).read_text()
            candidates += [(inner, n, op, m) for n, op, m in line_mutants(src, nums)]
        chosen = _sample(candidates, max_mutants)
        mdir = Path(tmp) / "mutant"
        for inner, n, op, mutated in chosen:
            shutil.rmtree(mdir, ignore_errors=True)
            shutil.copytree(correct, mdir)
            (mdir / inner).write_text(mutated)
            entry = {"file": inner, "line": n, "operator": op}
            try:
                res = run_suite(repo, image, extra_args=[target], src_override=mdir,
                                extra_tests=extra)
                entry["status"] = "killed" if any(o != "passed" for o in res.values()) or \
                    set(res) != set(ref) else "survived"
            except SuiteError as exc:
                entry["status"] = "killed" if exc.code_failed_to_load else "error"
                entry["note" if exc.code_failed_to_load else "error"] = (
                    "code failed to load" if exc.code_failed_to_load else str(exc)[:300])
            except Exception as exc:
                entry["status"] = "error"
                entry["error"] = str(exc)[:300]
            results.append(entry)
    killed = sum(r["status"] == "killed" for r in results)
    survived = [r for r in results if r["status"] == "survived"]
    errors = sum(r["status"] == "error" for r in results)
    valid = killed + len(survived)
    rate = killed / valid if valid else 0.0
    return {"candidates": len(candidates), "run": len(results), "killed": killed,
            "survived": survived, "errors": errors, "kill_rate": round(rate, 3),
            "passes": valid > 0 and errors == 0 and rate >= KILL_THRESHOLD}


def changed_regions(repo: RepoConfig, tree: Path, patch: str, pad: int = 4) -> str:
    """The new code the patch adds, shown with a few lines of surrounding context."""
    out = []
    for rel, nums in added_lines_by_file(patch, repo.src_dir).items():
        lines = (tree / rel).read_text().splitlines()
        spans: list[list[int]] = []
        for n in nums:
            lo, hi = max(1, n - pad), min(len(lines), n + pad)
            if spans and lo <= spans[-1][1] + 1:
                spans[-1][1] = hi
            else:
                spans.append([lo, hi])
        body = "\n# ...\n".join("\n".join(lines[lo - 1:hi]) for lo, hi in spans)
        out.append(f"### {rel}\n```python\n{body}\n```")
    return "\n".join(out)


def _correct_tree(repo: RepoConfig, patch: str) -> Path:
    tree = fresh_tree(repo)
    pf = tree / ".tw.patch"
    pf.write_text(patch)
    run(["git", "apply", "--whitespace=nowarn", str(pf)], cwd=tree)
    pf.unlink()
    return tree


def wrong_implementations(repo: RepoConfig, draft: TaskDraft, client: OllamaClient,
                          run_dir: Path) -> dict:
    """Start from the CORRECT implementation and let the model introduce one mistake; the
    resulting tree is diffed against the base commit to get a complete wrong patch."""
    probe = _correct_tree(repo, draft.feature_patch)
    try:
        context = changed_regions(repo, probe, draft.feature_patch)
    finally:
        discard_tree(probe)
    out_dir = run_dir / "mutation" / draft.task_id
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for i, kind in enumerate(WRONG_KINDS):
        row: dict = {"kind": kind}
        user = WRONG_IMPL_USER.format(instruction=draft.instruction_md, context=context, kind=kind)
        patch, problems, wrong = "", ["no attempt"], None
        for attempt in range(2):  # one repair round with the exact apply error
            try:
                wrong = client.structured(
                    WRONG_IMPL_SYSTEM, user, WrongImplementation, stage="g5-wrong-impl",
                    temperature=0.4, num_predict=2048, num_ctx=BUILD_CTX,
                    seed=LLM.seed + 200 + 10 * i + attempt)
            except LLMError as exc:
                problems = [f"LLM: {exc}"[:300]]
                break
            tree = _correct_tree(repo, draft.feature_patch)
            try:
                problems = apply_edits(repo, tree, wrong.edits)
                patch, _ = tree_diff(repo, tree)
            finally:
                discard_tree(tree)
            if not problems and patch.strip() and patch.strip() != draft.feature_patch.strip():
                break
            problems = problems or ["the edit changed nothing"]
            user += ("\n\nYour previous edit could not be used:\n- " + "\n- ".join(problems)
                     + "\nCopy `search` character for character from the code shown above.")
        row["flaw"] = wrong.flaw if wrong else ""
        row["attempts"] = attempt + 1
        if problems:
            rows.append({**row, "status": "invalid", "why": "; ".join(problems)[:300]})
            continue
        if patch.strip() == draft.feature_patch.strip():
            rows.append({**row, "status": "invalid", "why": "identical to the reference"})
            continue
        (out_dir / f"wrong-{i + 1}.patch").write_text(patch)
        try:
            g = grade_patch(repo, patch, draft.feature_test_name, draft.feature_test_code,
                            draft.fail_to_pass, check_p2p=False)
        except Exception as exc:
            rows.append({**row, "status": "error", "why": str(exc)[:300]})
            continue
        if not g.get("applies"):
            rows.append({**row, "status": "invalid", "why": g.get("error", "")[:300]})
            continue
        rows.append({**row, "status": "survived" if g["reward"] >= 1.0 else "killed",
                     "reward": g["reward"]})
    valid = [r for r in rows if r["status"] in ("killed", "survived")]
    errors = sum(r["status"] == "error" for r in rows)
    survived = [r for r in rows if r["status"] == "survived"]
    return {"results": rows, "valid": len(valid), "killed": len(valid) - len(survived),
            "survived": len(survived), "errors": errors,
            "passes": len(valid) >= MIN_VALID_WRONG and not survived and errors == 0}


def mutation_gate(repo: RepoConfig, draft: TaskDraft, run_dir: Path,
                  client: OllamaClient | None = None, llm: bool = True) -> GateResult:
    detail: dict = {}
    try:
        detail["mutation"] = mutation_score(repo, draft)
    except Exception as exc:
        detail["mutation"] = {"passes": False, "error": str(exc)[:1000]}
    if llm:
        client = client or OllamaClient(stage="g5-wrong-impl",
                                        manifest=run_dir / "llm_calls.jsonl")
        try:
            client.ping()
            detail["wrong_implementations"] = wrong_implementations(repo, draft, client, run_dir)
        except Exception as exc:
            detail["wrong_implementations"] = {"passes": False, "error": str(exc)[:1000]}
    else:
        detail["wrong_implementations"] = {"passes": False, "skipped": True}
    passed = all(part.get("passes") is True for part in detail.values())
    out = run_dir / "mutation" / draft.task_id
    out.mkdir(parents=True, exist_ok=True)
    (out / "result.json").write_text(json.dumps(detail, indent=2))
    return GateResult(gate="G5-mutation", passed=passed, detail=detail)
