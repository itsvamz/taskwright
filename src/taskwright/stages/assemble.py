"""Turn (instruction, patch, feature tests) into a verified TaskDraft, then a Harbor task.

Used for both generated tasks and the hand-written golden fixture, so both go through the
exact same checks:
  * feature tests must FAIL on the base commit and PASS with the patch -> fail_to_pass
  * the full existing suite must still pass with the patch          -> pass_to_pass intact
"""

from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

from ..config import FIXTURES_DIR, TASKS_DIR, RepoConfig, scratch_dir
from ..models import TaskDraft
from ..package import render_task
from ..repo import ensure_clone
from ..shell import CommandError, run
from .baseline import SuiteError, base_tag, load_pass_to_pass, run_suite


class FeatureCheckError(RuntimeError):
    pass


def patched_src(repo: RepoConfig, patch: str, dest: Path) -> Path:
    """Export the base commit's src dir to `dest` and apply `patch` to it."""
    clone = ensure_clone(repo)
    dest.mkdir(parents=True, exist_ok=True)
    # git archive emits binary tar data, so pipe it straight into tar.
    archive = subprocess.Popen(
        ["git", "archive", "--format=tar", repo.commit], cwd=clone, stdout=subprocess.PIPE
    )
    subprocess.run(["tar", "-x", "-C", str(dest)], stdin=archive.stdout, check=True)
    if archive.wait() != 0:
        raise RuntimeError("git archive failed")
    # dest lives inside this project's own git repo; without its own .git, `git apply`
    # would treat it as a subdirectory and silently skip every path in the patch.
    run(["git", "init", "-q"], cwd=dest)
    patch_file = dest / ".tw.patch"
    patch_file.write_text(patch)
    applied = run(["git", "apply", "--whitespace=nowarn", "--numstat", "--apply", str(patch_file)],
                  cwd=dest).stdout
    patch_file.unlink()
    if not applied.strip():
        raise FeatureCheckError("patch applied no changes")
    return dest / repo.src_dir


def check_feature(
    repo: RepoConfig, patch: str, test_name: str, test_code: str
) -> tuple[list[str], dict]:
    """Return (fail_to_pass ids, evidence). Raises FeatureCheckError if the feature is invalid."""
    image = base_tag(repo)
    target = [f"{repo.tests_dir}/{test_name}"]
    extra = {test_name: test_code}
    with tempfile.TemporaryDirectory(prefix="tw-feat-", dir=scratch_dir()) as tmp:
        src = patched_src(repo, patch, Path(tmp) / "repo")
        with_patch = run_suite(repo, image, extra_args=target, src_override=src, extra_tests=extra)
        full_with_patch = run_suite(
            repo, image, extra_args=["--continue-on-collection-errors", f"--ignore={target[0]}"],
            src_override=src,
        )
    at_base = run_suite(repo, image, extra_args=target, extra_tests=extra)

    passing = sorted(t for t, o in with_patch.items() if o == "passed")
    f2p = [t for t in passing if at_base.get(t) != "passed"]
    not_failing_at_base = sorted(t for t in passing if at_base.get(t) == "passed")
    p2p = load_pass_to_pass(repo)
    broken = [t for t in p2p if full_with_patch.get(t) != "passed"]
    evidence = {
        "feature_tests_total": len(with_patch),
        "feature_tests_passing_with_patch": len(passing),
        "feature_tests_not_passing_with_patch": sorted(
            t for t, o in with_patch.items() if o != "passed"
        ),
        "feature_tests_already_passing_at_base": not_failing_at_base,
        "pass_to_pass_total": len(p2p),
        "pass_to_pass_broken_by_patch": broken,
        "fail_to_pass": f2p,
    }
    problems = []
    if not with_patch:
        problems.append("feature tests produced no results")
    if evidence["feature_tests_not_passing_with_patch"]:
        problems.append("some feature tests fail even with the reference patch")
    if not f2p:
        problems.append("no feature test fails on the base commit")
    if broken:
        problems.append(f"patch breaks {len(broken)} existing tests")
    if problems:
        raise FeatureCheckError("; ".join(problems) + "\n" + json.dumps(evidence, indent=1)[:3000])
    return f2p, evidence


def grade_patch(repo: RepoConfig, patch: str, test_name: str, test_code: str,
                fail_to_pass: list[str], check_p2p: bool = True) -> dict:
    """Score a candidate implementation with the brief's reward formula, using the hidden tests:
    any pass_to_pass failure -> 0.0, else passed fail_to_pass / total fail_to_pass.

    check_p2p=False skips the full suite (about a minute) when only "does it reach 1.0 on the
    feature tests?" matters; the result then says p2p_checked=False. Raises on infrastructure
    errors (never turns them into a score)."""
    image = base_tag(repo)
    target = f"{repo.tests_dir}/{test_name}"
    with tempfile.TemporaryDirectory(prefix="tw-grade-", dir=scratch_dir()) as tmp:
        try:
            src = patched_src(repo, patch, Path(tmp) / "repo")
        except (FeatureCheckError, CommandError) as exc:
            return {"reward": 0.0, "applies": False, "error": str(exc)[:500]}
        try:
            feature = run_suite(repo, image, extra_args=[target], src_override=src,
                                extra_tests={test_name: test_code})
            broken: list[str] = []
            if check_p2p:
                full = run_suite(repo, image, extra_args=["--continue-on-collection-errors",
                                                          f"--ignore={target}"], src_override=src)
                broken = [t for t in load_pass_to_pass(repo) if full.get(t) != "passed"]
        except SuiteError as exc:
            if not exc.code_failed_to_load:
                raise
            return {"reward": 0.0, "applies": True, "f2p_passed": 0,
                    "f2p_total": len(fail_to_pass), "load_error": exc.output[-800:],
                    "failing": fail_to_pass[:50]}
    ids = fail_to_pass or sorted(feature)
    passed = [t for t in ids if feature.get(t) == "passed"]
    reward = 0.0 if broken or not ids else len(passed) / len(ids)
    return {"reward": round(reward, 4), "applies": True, "f2p_passed": len(passed),
            "f2p_total": len(ids), "p2p_checked": check_p2p, "p2p_broken": len(broken),
            "failing": sorted(set(ids) - set(passed))[:50]}


def assemble(draft: TaskDraft, repo: RepoConfig, out_root: Path = TASKS_DIR) -> tuple[Path, dict]:
    f2p, evidence = check_feature(repo, draft.feature_patch, draft.feature_test_name,
                                  draft.feature_test_code)
    draft = draft.model_copy(update={"fail_to_pass": f2p, "pass_to_pass": load_pass_to_pass(repo)})
    task_dir = render_task(draft, repo, out_root)
    return task_dir, evidence


def load_golden(repo: RepoConfig, name: str) -> TaskDraft:
    root = FIXTURES_DIR / "golden" / name
    meta = json.loads((root / "meta.json").read_text())
    test_file = next(root.glob("test_feature_*.py"))
    return TaskDraft(
        task_id=name,
        title=meta["title"],
        keywords=meta["keywords"],
        axis=meta["axis"],
        origin="golden-fixture",
        instruction_md=(root / "instruction.md").read_text(),
        feature_patch=(root / "feature.patch").read_text(),
        feature_test_name=test_file.name,
        feature_test_code=test_file.read_text(),
    )

