"""Gates that call Harbor itself: lint (G1) and the nop / oracle validation matrix (G2, G3)."""

from __future__ import annotations

import json
from pathlib import Path

from ..config import PROJECT_ROOT
from ..models import GateResult
from ..shell import run

JOBS_DIR = PROJECT_ROOT / "jobs"


def lint(task_dir: Path) -> GateResult:
    proc = run(["harbor", "lint", str(task_dir), "--select", "ALL", "--json"], check=False)
    try:
        findings = json.loads(proc.stdout.strip() or "[]")
    except ValueError:
        findings = [{"raw": proc.stdout[-2000:]}]
    return GateResult(gate="G1-lint", passed=proc.returncode == 0 and not findings,
                      detail={"findings": findings})


def harbor_trial(task_dir: Path, agent: str, label: str, extra: list[str] | None = None) -> dict:
    """Run one Harbor trial with the brief's exact flags; return reward and verifier report."""
    out = JOBS_DIR / task_dir.name / label
    cmd = ["harbor", "run", "-p", str(task_dir), "-a", agent, "-k", "1", "-o", str(out),
           "--no-delete", "-y", *(extra or [])]
    proc = run(cmd, check=False, timeout=3600)
    job = max(out.glob("*/"), key=lambda p: p.stat().st_mtime, default=None)
    trial = next((p for p in (job.glob("*/") if job else []) if (p / "result.json").exists()), None)
    result = {"agent": agent, "exit_code": proc.returncode, "job_dir": str(job) if job else None,
              "reward": None, "exception": None, "report": None}
    if trial:
        reward_file = trial / "verifier" / "reward.txt"
        if reward_file.exists():
            result["reward"] = float(reward_file.read_text().strip())
        report = trial / "verifier" / "report.json"
        if report.exists():
            result["report"] = json.loads(report.read_text())
        exc = trial / "exception.txt"
        if exc.exists():
            result["exception"] = exc.read_text()[-3000:]
    return result


def nop_gate(task_dir: Path) -> GateResult:
    r = harbor_trial(task_dir, "nop", "nop")
    p2p_ok = bool(r["report"]) and r["report"]["pass_to_pass"]["broken"] == 0
    return GateResult(gate="G2-nop", passed=r["reward"] == 0.0 and p2p_ok and not r["exception"],
                      detail=r)


def oracle_gate(task_dir: Path) -> GateResult:
    r = harbor_trial(task_dir, "oracle", "oracle")
    return GateResult(gate="G3-oracle", passed=r["reward"] == 1.0 and not r["exception"], detail=r)
