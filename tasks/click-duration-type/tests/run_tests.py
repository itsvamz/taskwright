"""Taskwright verifier. Runs inside the Harbor verifier container.

Reward (as defined by the hackathon brief):
  * any pass_to_pass test not passing -> 0.0
  * otherwise -> passed fail_to_pass tests / total fail_to_pass tests

Writes the single number to /logs/verifier/reward.txt and a breakdown to
/logs/verifier/report.json (deliberately NOT reward.json, which Harbor would prefer).
Standard library only.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

TESTS = Path("/tests")
LOGS = Path("/logs/verifier")
CFG = json.loads((TESTS / "verifier_config.json").read_text())
REPO = Path(CFG["workdir"])


def run_pytest(args, report_name):
    report = LOGS / report_name
    env = dict(os.environ, TW_REPORT=str(report), PYTHONPATH=str(TESTS))
    cmd = [sys.executable, "-m", "pytest", "-p", "tw_report", *CFG["pytest_args"], *args]
    proc = subprocess.run(cmd, cwd=REPO, env=env, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (LOGS / (report_name + ".log")).write_text(proc.stdout)
    try:
        return json.loads(report.read_text())
    except (OSError, ValueError):
        return {}


def main():
    LOGS.mkdir(parents=True, exist_ok=True)
    f2p = json.loads((TESTS / "fail_to_pass.json").read_text())
    p2p = json.loads((TESTS / "pass_to_pass.json").read_text())
    feature_files = CFG["feature_test_files"]

    # 1. Feature tests: copy into the repo's tests dir and run only them.
    for rel in feature_files:
        dest = REPO / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(TESTS / Path(rel).name, dest)
    f2p_results = run_pytest(feature_files, "f2p.json")

    # 2. Full existing suite, run separately so a broken feature file cannot hide regressions.
    ignore = [f"--ignore={rel}" for rel in feature_files]
    full_results = run_pytest(["--continue-on-collection-errors", *ignore], "full.json")

    f2p_passed = [t for t in f2p if f2p_results.get(t) == "passed"]
    p2p_broken = [t for t in p2p if full_results.get(t) != "passed"]

    if p2p_broken:
        reward = 0.0
    elif not f2p:
        reward = 0.0
    else:
        reward = len(f2p_passed) / len(f2p)

    (LOGS / "reward.txt").write_text(str(round(reward, 4)))
    summary = {
        "reward": reward,
        "fail_to_pass": {"total": len(f2p), "passed": len(f2p_passed),
                         "failing": [t for t in f2p if t not in f2p_passed]},
        "pass_to_pass": {"total": len(p2p), "broken": len(p2p_broken),
                         "broken_sample": p2p_broken[:25]},
    }
    (LOGS / "report.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
