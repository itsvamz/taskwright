"""Shared orchestration used by the CLI, the factory command and the dashboard."""

from __future__ import annotations

import json
from pathlib import Path

from .config import RUNS_DIR, RepoConfig
from .gates import harbor as hg
from .gates.blind import blind_gate
from .gates.flake import flake_gate
from .gates.mutation import mutation_gate
from .gates.quality import quality_gate
from .llm import OllamaClient
from .models import GateResult, TaskDraft


BASIC = ("G1-lint", "G2-nop", "G3-oracle")


def summarize(r: GateResult) -> str:
    d = r.detail or {}
    if "error" in d:
        return f"error: {str(d['error'])[:120]}"
    if r.gate == "G1-lint":
        return f"{len(d.get('findings') or [])} findings"
    if r.gate in ("G2-nop", "G3-oracle"):
        return f"reward {d.get('reward')}"
    if r.gate == "G4-flake":
        rewards = [h["reward"] for h in d.get("harbor", [])]
        order = d.get("order", {})
        return f"harbor rewards {rewards}; order check {'ok' if order.get('passes') else 'FAIL'}"
    if r.gate == "G5-mutation":
        m, w = d.get("mutation", {}), d.get("wrong_implementations", {})
        return (f"kill rate {m.get('kill_rate')} ({m.get('killed')}/{m.get('run')}, "
                f"{m.get('errors')} errors); wrong impls killed {w.get('killed')}/{w.get('valid')}"
                f" valid")
    if r.gate == "G6-blind":
        return f"reward {d.get('reward')}: {d.get('verdict')}"  # verdict says if inconclusive
    if r.gate == "G7-quality":
        c = d.get("criteria", {})
        return f"{sum(v['verdict'] == 'PASS' for v in c.values())}/{len(c)} pass; " \
               f"failed {d.get('failed')}"
    return ""


def gate_record(r: GateResult) -> dict:
    return {"passed": r.passed, "summary": summarize(r), "detail": r.detail}


def run_gates(repo: RepoConfig, task_dir: Path, draft: TaskDraft, run_dir: Path,
              client: OllamaClient | None = None, only: set[str] | None = None,
              on_gate=None) -> dict[str, dict]:
    """Run G1..G7 on one packaged task. Later gates are skipped if G1-G3 fail (they would only
    burn time on a broken task). Results are written to run_dir/gates/<task>.json."""
    client = client or OllamaClient(stage="gates", manifest=run_dir / "llm_calls.jsonl")
    steps = [
        ("G1-lint", lambda: hg.lint(task_dir)),
        ("G2-nop", lambda: hg.nop_gate(task_dir)),
        ("G3-oracle", lambda: hg.oracle_gate(task_dir)),
        ("G4-flake", lambda: flake_gate(repo, task_dir, draft)),
        ("G5-mutation", lambda: mutation_gate(repo, draft, run_dir, client)),
        ("G6-blind", lambda: blind_gate(repo, draft, run_dir, client)),
        ("G7-quality", lambda: quality_gate(task_dir, client, run_dir)),
    ]
    out = run_dir / "gates" / f"{task_dir.name}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    # With `only`, keep earlier results for the other gates so the file stays complete.
    results: dict[str, dict] = json.loads(out.read_text()) if only and out.exists() else {}
    for name, fn in steps:
        if only and name not in only:
            continue
        if name not in BASIC and any(not results.get(g, {"passed": True})["passed"]
                                for g in BASIC):
            break
        if on_gate:
            on_gate(name)
        try:
            r = fn()
        except Exception as exc:  # fail closed
            r = GateResult(gate=name, passed=False, detail={"error": str(exc)[:2000]})
        results[name] = gate_record(r)
        out.write_text(json.dumps(results, indent=2))
    return results


def latest_run_with(path_in_run: str) -> Path | None:
    """Most recent runs/<id>/ containing `path_in_run` (e.g. 'ideate/ideas.json')."""
    if not RUNS_DIR.exists():
        return None
    runs = [p for p in RUNS_DIR.iterdir() if (p / path_in_run).exists()]
    return max(runs, key=lambda p: p.stat().st_mtime, default=None)
