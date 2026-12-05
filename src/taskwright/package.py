"""S5: render a TaskDraft into a Harbor 0.25 task directory."""

from __future__ import annotations

import json
import shutil
from importlib import resources
from pathlib import Path

from jinja2 import Environment, StrictUndefined

from . import __version__
from .config import RepoConfig
from .models import TaskDraft

_TEMPLATES = resources.files("taskwright") / "templates"
_env = Environment(undefined=StrictUndefined, keep_trailing_newline=True, autoescape=False)
# JSON strings/arrays are valid TOML basic strings/arrays; unlike Jinja's tojson this keeps quotes readable.
_env.filters["toml"] = lambda value: json.dumps(value, ensure_ascii=False)


def _render(rel: str, **ctx) -> str:
    return _env.from_string((_TEMPLATES / rel).read_text()).render(**ctx)


def _check_patch_scope(patch: str, repo: RepoConfig) -> None:
    for line in patch.splitlines():
        if line.startswith("diff --git "):
            a_path = line.split(" ")[2][2:]
            if not a_path.startswith(repo.src_dir + "/"):
                raise ValueError(f"solution patch touches {a_path}; only {repo.src_dir}/ is allowed")


def render_task(draft: TaskDraft, repo: RepoConfig, out_root: Path) -> Path:
    if not draft.fail_to_pass:
        raise ValueError("fail_to_pass is empty; run the build stage first")
    if not draft.pass_to_pass:
        raise ValueError("pass_to_pass is empty; run the baseline stage first")
    _check_patch_scope(draft.feature_patch, repo)

    task_dir = out_root / draft.task_id
    if task_dir.exists():
        shutil.rmtree(task_dir)
    (task_dir / "environment").mkdir(parents=True)
    (task_dir / "solution").mkdir()
    (task_dir / "tests").mkdir()

    ctx = {"repo": repo, "task": draft, "workdir": repo.workdir, "generator_version": __version__}

    (task_dir / "instruction.md").write_text(draft.instruction_md.rstrip() + "\n")
    (task_dir / "task.toml").write_text(_render("task.toml", **ctx))
    (task_dir / "environment" / "Dockerfile").write_text(_render("environment/Dockerfile", **ctx))

    solve = task_dir / "solution" / "solve.sh"
    solve.write_text(_render("solution/solve.sh", **ctx))
    solve.chmod(0o755)
    (task_dir / "solution" / "feature.patch").write_text(draft.feature_patch)

    tests = task_dir / "tests"
    for name in ("test.sh", "run_tests.py", "tw_report.py"):
        (tests / name).write_text((_TEMPLATES / "tests" / name).read_text())
    (tests / "test.sh").chmod(0o755)
    (tests / draft.feature_test_name).write_text(draft.feature_test_code)
    (tests / "fail_to_pass.json").write_text(json.dumps(sorted(draft.fail_to_pass), indent=1) + "\n")
    (tests / "pass_to_pass.json").write_text(json.dumps(sorted(draft.pass_to_pass), indent=1) + "\n")
    verifier_cfg = {
        "workdir": repo.workdir,
        "pytest_args": repo.pytest_args,
        "feature_test_files": [f"{repo.tests_dir}/{draft.feature_test_name}"],
    }
    (tests / "verifier_config.json").write_text(json.dumps(verifier_cfg, indent=2) + "\n")
    return task_dir
