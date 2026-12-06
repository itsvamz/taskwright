"""taskwright command-line interface: the full factory, S0 -> S8.

Every LLM stage runs on a free, open-weight model served locally by Ollama. No API keys.
"""

from __future__ import annotations

import datetime
import json
import shutil
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from .config import CACHE_DIR, CLICK, KNOWLEDGE_DIR, LLM, RUNS_DIR, TASKS_DIR
from .gates import harbor as hg
from .llm import LLMError, OllamaClient
from .package import render_task
from .pipeline import latest_run_with, run_gates
from .shell import run

app = typer.Typer(add_completion=False, help="Generate validated Harbor feature tasks.")
console = Console()
REPO = CLICK
BUNDLE = KNOWLEDGE_DIR / f"{REPO.slug}-{REPO.ref}"


def _new_run(kind: str) -> Path:
    run_dir = RUNS_DIR / f"{kind}-{datetime.datetime.now():%Y%m%d-%H%M%S}"
    run_dir.mkdir(parents=True, exist_ok=True)
    return run_dir


def _client(stage: str, run_dir: Path) -> OllamaClient:
    return OllamaClient(stage=stage, manifest=run_dir / "llm_calls.jsonl")


def _pick_run(run_id: str | None, needs: str) -> Path:
    run_dir = RUNS_DIR / run_id if run_id else latest_run_with(needs)
    if not run_dir or not (run_dir / needs).exists():
        console.print(f"[red]no run with {needs}[/] (pass --run, or run the previous stage)")
        raise typer.Exit(1)
    return run_dir


def _gate_table(task: str, results: dict[str, dict]) -> Table:
    table = Table("gate", "result", "summary", title=task)
    for name, r in results.items():
        table.add_row(name, "[green]pass[/]" if r["passed"] else "[red]FAIL[/]", r["summary"])
    return table


@app.callback()
def main(verbose: bool = typer.Option(False, "--verbose", "-v")) -> None:
    import logging
    logging.basicConfig(level=logging.DEBUG if verbose else logging.WARNING, format="%(message)s")


@app.command()
def doctor() -> None:
    """Check every prerequisite: Docker engine, buildx, Harbor, Ollama + model, baseline, bundle."""
    checks = []
    docker = run(["docker", "info", "--format", "{{.ServerVersion}}"], check=False)
    checks.append(("Docker engine", docker.returncode == 0,
                   docker.stdout.strip()[:60] if docker.returncode == 0
                   else "not running (colima start --cpu 2 --memory 3 --vm-type vz)"))
    bx = run(["docker", "buildx", "version"], check=False)
    checks.append(("docker buildx", bx.returncode == 0, bx.stdout.strip()[:60]))
    h = shutil.which("harbor")
    hv = run(["harbor", "--version"], check=False).stdout.strip() if h else ""
    checks.append(("Harbor 0.25.x", hv.startswith("0.25"), hv or "not installed"))
    try:
        OllamaClient().ping()
        checks.append(("Ollama + model", True, f"{LLM.model} at {LLM.base_url}"))
    except LLMError as exc:
        checks.append(("Ollama + model", False, str(exc)[:90]))
    p2p = CACHE_DIR / "baseline" / REPO.slug / REPO.ref / "pass_to_pass.json"
    checks.append(("S0 baseline", p2p.exists(),
                   f"{len(json.loads(p2p.read_text()))} pass_to_pass tests" if p2p.exists()
                   else "run `taskwright baseline`"))
    checks.append(("S1 OKF bundle", BUNDLE.exists(),
                   str(BUNDLE.relative_to(BUNDLE.parents[1])) if BUNDLE.exists()
                   else "run `taskwright knowledge`"))
    table = Table("check", "ok", "detail")
    for name, ok, detail in checks:
        table.add_row(name, "[green]yes[/]" if ok else "[red]no[/]", detail)
    console.print(table)
    raise typer.Exit(0 if all(ok for _, ok, _ in checks) else 1)


@app.command()
def baseline(runs: int = 3) -> None:
    """S0: build the base image and record stable pass_to_pass tests."""
    from .stages.baseline import baseline as run_baseline
    with console.status("building image and running the suite..."):
        summary = run_baseline(REPO, runs=runs)
    console.print_json(json.dumps(summary))


@app.command()
def knowledge(validate_okf: bool = True) -> None:
    """S1: compile the repo into an OKF v0.3 bundle and check it with OKF's official validator."""
    from .stages.knowledge import compile_bundle
    bundle = compile_bundle(REPO)
    console.print(f"[green]compiled[/] {bundle} ({len(list(bundle.rglob('*.md')))} files)")
    if not validate_okf:
        return
    okf = CACHE_DIR / "okf"
    if not okf.exists():
        run(["git", "clone", "-q", "--depth", "1",
             "https://github.com/open-knowledge-format/open-knowledge-format.git", str(okf)])
    validator = okf / "skills" / "okf-generate" / "scripts" / "validate.py"
    proc = run(["uv", "run", "--no-project", "--python", "3.12", "--with", "pyyaml",
                "python", "-I", str(validator), str(bundle), "--strict"], check=False)
    console.print(proc.stdout.strip().splitlines()[-1])
    raise typer.Exit(proc.returncode)


@app.command()
def golden(name: str = "click-duration-type") -> None:
    """Assemble the hand-written golden fixture through the same checks as generated tasks."""
    from .stages.assemble import assemble, load_golden
    with console.status(f"checking {name}..."):
        task_dir, evidence = assemble(load_golden(REPO, name), REPO)
    console.print(f"[green]packaged[/] {task_dir}")
    console.print_json(json.dumps({k: len(v) if isinstance(v, list) else v
                                   for k, v in evidence.items()}))


@app.command()
def validate(task: list[Path] = typer.Argument(None)) -> None:
    """G1-G3: lint, nop and oracle on task directories (default: all in tasks/)."""
    task_dirs = task or sorted(p for p in TASKS_DIR.iterdir() if (p / "task.toml").exists())
    table = Table("task", "G1 lint", "G2 nop", "G3 oracle")
    all_ok = True
    for task_dir in task_dirs:
        with console.status(f"validating {task_dir.name}..."):
            results = [hg.lint(task_dir), hg.nop_gate(task_dir), hg.oracle_gate(task_dir)]
        out = hg.JOBS_DIR / task_dir.name / "gates.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps([r.model_dump() for r in results], indent=2))
        cells = []
        for r in results:
            reward = r.detail.get("reward")
            mark = "[green]pass[/]" if r.passed else "[red]FAIL[/]"
            cells.append(f"{mark} ({reward})" if reward is not None else mark)
            all_ok &= r.passed
        table.add_row(task_dir.name, *cells)
    console.print(table)
    raise typer.Exit(0 if all_ok else 1)


@app.command()
def gates(task: Path = typer.Argument(..., help="Packaged task directory"),
          only: list[str] = typer.Option(None, help="Run only these gates, e.g. G5-mutation")) -> None:
    """G1-G7 on one packaged task (G4+ are skipped if G1-G3 fail)."""
    from .stages.calibrate import draft_from_task
    if not (task / "task.toml").exists():
        console.print(f"[red]not a task directory: {task}[/]")
        raise typer.Exit(1)
    run_dir = RUNS_DIR / f"gate-{task.name}"
    run_dir.mkdir(parents=True, exist_ok=True)
    with console.status("gates...") as status:
        results = run_gates(REPO, task, draft_from_task(task), run_dir,
                            _client("gates", run_dir), set(only) if only else None,
                            on_gate=lambda g: status.update(f"{g}..."))
    console.print(_gate_table(task.name, results))
    console.print(f"evidence: {run_dir / 'gates' / (task.name + '.json')}")
    raise typer.Exit(0 if results and all(r["passed"] for r in results.values()) else 1)


@app.command()
def ideate(axis: list[str] = typer.Option(None, help="Only these axes, e.g. A-param-type")) -> None:
    """S2: propose one novel feature per variation axis (local LLM)."""
    from .stages.ideate import ideate as run_ideate
    if not BUNDLE.exists():
        console.print("[red]no knowledge bundle yet: run `taskwright knowledge`[/]")
        raise typer.Exit(1)
    run_dir = _new_run("ideate")
    with console.status(f"ideating with {LLM.model}..."):
        ideas = run_ideate(REPO, BUNDLE, run_dir, _client("s2-ideate", run_dir), axes=axis)
    table = Table("axis", "slug", "new names", "title")
    for i in ideas:
        table.add_row(i.axis, i.slug, ", ".join(i.new_names), i.title)
    console.print(table)
    console.print(f"[green]{len(ideas)} accepted[/]; all candidates and verdicts: "
                  f"{run_dir / 'ideate' / 'candidates.json'}")


@app.command()
def spec(slug: str, run_id: str = typer.Option(None, "--run")) -> None:
    """S3: write instruction.md for one accepted idea."""
    from .stages.ideate import load_ideas
    from .stages.spec import spec as run_spec
    run_dir = _pick_run(run_id, "ideate/ideas.json")
    idea = next((i for i in load_ideas(run_dir) if i.slug == slug), None)
    if not idea:
        console.print(f"[red]no idea '{slug}' in {run_dir.name}[/]")
        raise typer.Exit(1)
    with console.status("writing spec..."):
        draft = run_spec(REPO, idea, BUNDLE, run_dir, _client("s3-spec", run_dir))
    console.print(draft.instruction_md)
    console.print(f"[green]spec written[/] -> {run_dir / 'spec' / (draft.task_id + '.md')}")


@app.command()
def build(slug: str, run_id: str = typer.Option(None, "--run"),
          package: bool = typer.Option(True, help="Render the Harbor task when the build passes"),
          rounds: int = 4) -> None:
    """S4 + S5: build agent implements and tests the feature, then the task is packaged."""
    from .models import FeatureIdea
    from .stages.baseline import load_pass_to_pass
    from .stages.build import build as run_build
    from .stages.spec import load_draft
    task_id = f"{REPO.slug}-{slug}"
    run_dir = _pick_run(run_id, f"spec/{task_id}.draft.json")
    draft = load_draft(run_dir, task_id)
    idea_path = run_dir / "spec" / f"{task_id}.idea.json"
    files = FeatureIdea(**json.loads(idea_path.read_text())).files_likely_touched \
        if idea_path.exists() else []
    with console.status(f"build agent ({LLM.model})..."):
        draft = run_build(REPO, draft, run_dir, _client("s4-build", run_dir), files, rounds)
    console.print(f"[green]build passed[/]: {len(draft.fail_to_pass)} fail_to_pass tests")
    (run_dir / "build" / task_id / "draft.json").write_text(draft.model_dump_json(indent=2))
    if package:
        draft = draft.model_copy(update={"pass_to_pass": load_pass_to_pass(REPO)})
        console.print(f"[green]packaged[/] -> {render_task(draft, REPO, TASKS_DIR)}")


@app.command()
def calibrate(task: Path, k: int = 2,
              solver: list[str] = typer.Option(None, help="Ollama models to use as solvers")) -> None:
    """S7: measure difficulty from blind solve rates."""
    from .stages.calibrate import calibrate as run_calibrate
    run_dir = _new_run("calibrate")
    with console.status("calibrating..."):
        diff = run_calibrate(REPO, task, run_dir, solver, k)
    console.print(f"{diff.task_id}: [bold]{diff.label}[/] {diff.pass_rate} ({diff.reason})")


@app.command()
def report(run_id: str) -> None:
    """S8: rebuild the HTML evidence report for a factory run."""
    from .stages.report import build_report
    summary = RUNS_DIR / run_id / "summary.json"
    tasks = json.loads(summary.read_text()) if summary.exists() else []
    console.print(f"[green]report[/] -> {build_report(REPO, run_id, tasks)}")


@app.command()
def factory(n: int = typer.Argument(1, help="Maximum number of tasks to produce"),
            axis: list[str] = typer.Option(None, help="Only these axes"),
            calibrate_k: int = typer.Option(2, help="Blind attempts for difficulty (0 = skip)"),
            lite: bool = typer.Option(False, help="Small machines: only the brief's G1-G3 checks")) -> None:
    """End to end, as a LangGraph state machine (see taskwright/graph.py):
    learn -> invent -> specify -> build -> package -> prove -> calibrate -> record."""
    from .graph import run_factory
    from .stages.report import build_report

    run_dir = _new_run("factory")
    produced = run_factory(run_dir, _client("factory", run_dir), want=n, axes=axis,
                           calibrate_k=calibrate_k, log=lambda m: console.print(f"[cyan]{m}[/]"),
                           lite=lite)
    (run_dir / "summary.json").write_text(json.dumps(produced, indent=2))
    for row in produced:
        if row.get("gates"):
            console.print(_gate_table(row["task_id"], row["gates"]))
        if row.get("stopped"):
            console.print(f"[red]{row['task_id']} stopped[/]: {row['stopped']}")
    console.print(f"report -> {build_report(REPO, run_dir.name, produced)}")

if __name__ == "__main__":
    app()
