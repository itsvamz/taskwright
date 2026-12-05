"""S0: build the base image and record which existing tests pass reliably (pass_to_pass)."""

from __future__ import annotations

import json
import shlex
import tempfile
from importlib import resources
from pathlib import Path

from jinja2 import Environment, StrictUndefined

from ..config import CACHE_DIR, RepoConfig, scratch_dir
from ..docker import build_image, run_in_image

_TEMPLATES = resources.files("taskwright") / "templates"


def base_tag(repo: RepoConfig) -> str:
    return f"taskwright/{repo.slug}-base:{repo.ref}"


def dockerfile_for(repo: RepoConfig) -> str:
    env = Environment(undefined=StrictUndefined, keep_trailing_newline=True)
    return env.from_string((_TEMPLATES / "environment/Dockerfile").read_text()).render(repo=repo)


class SuiteError(RuntimeError):
    """pytest produced no report. `code` 1-4 means pytest itself ran but could not load the code
    under test (e.g. an ImportError from conftest): a property of that code. Anything else (125+:
    docker could not run) is infrastructure and must never count as a test verdict."""

    def __init__(self, msg: str, code: int = -1, output: str = ""):
        super().__init__(msg)
        self.code, self.output = code, output

    @property
    def code_failed_to_load(self) -> bool:
        return self.code in (1, 2, 3, 4) and "rror" in self.output


def run_suite(
    repo: RepoConfig,
    image: str,
    extra_args: list[str] | None = None,
    src_override: Path | None = None,
    extra_tests: dict[str, str] | None = None,
) -> dict[str, str]:
    """Run pytest in a fresh container; return {nodeid: outcome}."""
    return run_suite_detail(repo, image, extra_args, src_override, extra_tests)[0]


def run_suite_detail(
    repo: RepoConfig,
    image: str,
    extra_args: list[str] | None = None,
    src_override: Path | None = None,
    extra_tests: dict[str, str] | None = None,
) -> tuple[dict[str, str], str]:
    """Run pytest in a fresh container; return ({nodeid: outcome}, pytest output).

    src_override: host dir mounted over the image's src dir (to test modified code).
    extra_tests: {filename: code} written into the container's tests dir before running.
    Raises SuiteError if pytest wrote no report, so infrastructure failures fail closed.
    """
    with tempfile.TemporaryDirectory(prefix="tw-suite-", dir=scratch_dir()) as tmp:
        tmp_path = Path(tmp)
        plugin_dir = tmp_path / "plugin"
        plugin_dir.mkdir()
        (plugin_dir / "tw_report.py").write_text((_TEMPLATES / "tests/tw_report.py").read_text())
        out = tmp_path / "out"
        out.mkdir()
        out.chmod(0o777)
        mounts = [(plugin_dir, "/tw", "ro"), (out, "/out", "rw")]
        if src_override is not None:
            mounts.append((src_override, f"{repo.workdir}/{repo.src_dir}", "ro"))
        prep = ""
        if extra_tests:
            xt = tmp_path / "xt"
            xt.mkdir()
            for name, code in extra_tests.items():
                (xt / name).write_text(code)
            mounts.append((xt, "/xt", "ro"))
            prep = f"cp /xt/* {repo.workdir}/{repo.tests_dir}/ && "
        pytest_cmd = " ".join(shlex.quote(a) for a in
            ["python", "-m", "pytest", "-p", "tw_report", *repo.pytest_args, *(extra_args or [])]
        )
        proc = run_in_image(
            image,
            ["bash", "-c", prep + pytest_cmd],
            mounts=mounts,
            env={"TW_REPORT": "/out/report.json", "PYTHONPATH": "/tw"},
            workdir=repo.workdir,
        )
        report = out / "report.json"
        if not report.exists():
            tail = "\n".join(proc.stdout.splitlines()[-20:])
            raise SuiteError(f"pytest wrote no report (exit {proc.returncode}):\n{tail}",
                             proc.returncode, proc.stdout)
        return json.loads(report.read_text()), proc.stdout


def baseline(repo: RepoConfig, runs: int = 3, rebuild: bool = False) -> dict:
    """Build the base image, run the suite `runs` times, keep tests that always pass."""
    out_dir = CACHE_DIR / "baseline" / repo.slug / repo.ref
    out_dir.mkdir(parents=True, exist_ok=True)
    tag = base_tag(repo)
    image_id = build_image(dockerfile_for(repo), tag)

    results = [run_suite(repo, tag) for _ in range(runs)]
    all_ids = set().union(*results)
    stable = sorted(t for t in all_ids if all(r.get(t) == "passed" for r in results))
    flaky = sorted(
        t for t in all_ids
        if len({r.get(t) for r in results}) > 1
    )
    counts = {}
    for outcome in results[0].values():
        counts[outcome] = counts.get(outcome, 0) + 1

    summary = {
        "repo": repo.url,
        "ref": repo.ref,
        "commit": repo.commit,
        "image": tag,
        "image_id": image_id,
        "runs": runs,
        "first_run_counts": counts,
        "pass_to_pass_count": len(stable),
        "flaky": flaky,
    }
    (out_dir / "pass_to_pass.json").write_text(json.dumps(stable, indent=1) + "\n")
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary


def load_pass_to_pass(repo: RepoConfig) -> list[str]:
    path = CACHE_DIR / "baseline" / repo.slug / repo.ref / "pass_to_pass.json"
    if not path.exists():
        raise FileNotFoundError("no baseline yet: run `taskwright baseline`")
    return json.loads(path.read_text())
