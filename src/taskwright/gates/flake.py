"""G4: flake gate. Results must be deterministic.

1. Harbor reruns: nop must score 0.0 and oracle 1.0 on every one of `runs` fresh trials.
2. Order independence: with the reference patch, the feature tests run in two explicit orders
   (a seeded shuffle and its reverse; pytest runs node ids in the order given). Every test must
   pass in both. This replaces pytest-randomly, which is not installed in the task image, and
   `harbor run` has no way to pass pytest flags through.
"""

from __future__ import annotations

import random
import tempfile
from pathlib import Path

from ..config import LLM, RepoConfig, scratch_dir
from ..models import GateResult, TaskDraft
from ..stages.assemble import patched_src
from ..stages.baseline import base_tag, run_suite
from .harbor import harbor_trial


def order_check(repo: RepoConfig, draft: TaskDraft) -> dict:
    image = base_tag(repo)
    extra = {draft.feature_test_name: draft.feature_test_code}
    ids = sorted(draft.fail_to_pass)
    shuffled = ids[:]
    random.Random(LLM.seed).shuffle(shuffled)
    orders = {"shuffled": shuffled, "reversed": shuffled[::-1]}
    out = {}
    with tempfile.TemporaryDirectory(prefix="tw-flake-", dir=scratch_dir()) as tmp:
        src = patched_src(repo, draft.feature_patch, Path(tmp) / "repo")
        for name, order in orders.items():
            res = run_suite(repo, image, extra_args=order, src_override=src, extra_tests=extra)
            bad = sorted(t for t in ids if res.get(t) != "passed")
            out[name] = {"ran": len(res), "not_passing": bad}
    out["passes"] = bool(ids) and all(not v["not_passing"] and v["ran"] >= len(ids)
                                      for v in out.values() if isinstance(v, dict))
    return out


def flake_gate(repo: RepoConfig, task_dir: Path, draft: TaskDraft, runs: int = 3) -> GateResult:
    detail: dict = {"harbor": []}
    ok = True
    for i in range(runs):
        for agent, want in (("nop", 0.0), ("oracle", 1.0)):
            r = harbor_trial(task_dir, agent, f"flake-{agent}-{i}")
            good = r["reward"] == want and not r.get("exception")
            detail["harbor"].append({"agent": agent, "run": i, "reward": r["reward"],
                                     "ok": good})
            ok &= good
    try:
        detail["order"] = order_check(repo, draft)
    except Exception as exc:
        detail["order"] = {"passes": False, "error": str(exc)[:1000]}
    return GateResult(gate="G4-flake", passed=ok and detail["order"]["passes"], detail=detail)
