"""Export real task packages and run evidence to site/data.json for the static showcase.

The site (site/index.html, site/assets/*) is hand-written and reads data.json in the browser.
Vercel serves site/ as static files. Rebuild after new runs:
    uv run python scripts/build_site.py
"""

from __future__ import annotations

import collections
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
OUT = ROOT / "site" / "data.json"


def load(p: Path, default=None):
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return default


def read(p: Path) -> str:
    try:
        return p.read_text()
    except OSError:
        return ""


def slim_gates(g: dict) -> dict:
    out = {}
    for k, v in g.items():
        d = v.get("detail") or {}
        row = {"passed": v.get("passed"), "summary": v.get("summary", "")}
        if k.startswith(("G2", "G3")):
            rep = d.get("report") or {}
            row["reward"] = d.get("reward")
            row["f2p"] = {x: (rep.get("fail_to_pass") or {}).get(x) for x in ("total", "passed")}
            pp = rep.get("pass_to_pass") or {}
            row["p2p"] = {"total": pp.get("total"),
                          "passed": (pp.get("total") or 0) - (pp.get("broken") or 0)}
        elif k.startswith("G4"):
            row["runs"] = d.get("harbor", [])
            row["order"] = {n: (d.get("order") or {}).get(n, {}).get("ran") for n in
                            ("shuffled", "reversed")}
        elif k.startswith("G5"):
            row["mutation"] = d.get("mutation", {})
            row["wrong"] = [{"kind": r.get("kind"), "status": r.get("status"),
                             "reward": r.get("reward"), "flaw": (r.get("flaw") or "")[:240]}
                            for r in (d.get("wrong_implementations") or {}).get("results", [])]
        elif k.startswith("G7"):
            row["criteria"] = {n: {"verdict": c.get("verdict"),
                                   "why": (c.get("explanation") or "")[:220]}
                               for n, c in (d.get("criteria") or {}).items()}
        out[k] = row
    return out


def tasks() -> list[dict]:
    rows = []
    for t in sorted((ROOT / "tasks").iterdir()):
        if not (t / "task.toml").exists():
            continue
        gates = {}
        for g in sorted((ROOT / "runs").glob(f"gate-*/gates/{t.name}.json")):
            gates = load(g, {})
        tests = sorted((t / "tests").glob("test_feature_*.py"))
        rows.append({
            "id": t.name,
            "instruction": read(t / "instruction.md"),
            "task_toml": read(t / "task.toml"),
            "dockerfile": read(t / "environment" / "Dockerfile"),
            "patch": read(t / "solution" / "feature.patch"),
            "tests": read(tests[0]) if tests else "",
            "f2p": load(t / "tests" / "fail_to_pass.json", []),
            "p2p": len(load(t / "tests" / "pass_to_pass.json", [])),
            "files": sorted(str(p.relative_to(t)) for p in t.rglob("*") if p.is_file()),
            "gates": slim_gates(gates),
            "origin": "hand-written reference (golden task)",
        })
    return rows


def ideas() -> tuple[list[dict], list[dict]]:
    seen, out, runs = set(), [], []
    for c in sorted((ROOT / "runs").glob("*/ideate/candidates.json")):
        run = c.parent.parent.name
        cands = load(c, [])
        runs.append({"run": run, "proposed": len(cands),
                     "accepted": sum(1 for r in cands if r.get("accepted"))})
        for row in cands:
            idea = row.get("idea") or {}
            slug = idea.get("slug") or "?"
            if not idea or (slug in seen and not row.get("accepted")):
                continue
            if slug in seen:  # a later run accepted it: replace the earlier rejection
                out = [o for o in out if o["slug"] != slug]
            seen.add(slug)
            out.append({"slug": slug, "run": run, "axis": row.get("axis", ""),
                        "title": idea.get("title", ""), "motivation": idea.get("motivation", ""),
                        "api": idea.get("public_api", ""),
                        "rules": (idea.get("behaviour_rules") or [])[:4],
                        "accepted": bool(row.get("accepted")),
                        "reason": row.get("reason") or "novel, specific and in scope"})
    return out, runs


def usage() -> dict:
    by_stage = collections.defaultdict(lambda: {"calls": 0, "in": 0, "out": 0, "sec": 0.0})
    models = collections.Counter()
    for f in (ROOT / "runs").glob("*/llm_calls.jsonl"):
        for line in read(f).splitlines():
            try:
                d = json.loads(line)
            except ValueError:
                continue
            s = by_stage[(d.get("stage") or "other").split("-", 1)[-1]]
            s["calls"] += 1
            s["in"] += d.get("input_tokens") or 0
            s["out"] += d.get("output_tokens") or 0
            s["sec"] += d.get("duration_sec") or 0
            models[d.get("model", "?")] += 1
    stages = [{"stage": k, **v, "sec": round(v["sec"])} for k, v in
              sorted(by_stage.items(), key=lambda kv: -kv[1]["calls"])]
    tot = {k: sum(s[k] for s in stages) for k in ("calls", "in", "out", "sec")}
    return {"stages": stages, "total": tot, "models": dict(models)}


def datasets() -> dict:
    from taskwright.stages.knowledge import EXTENSION_POINTS
    t = next((ROOT / "tasks").glob("*/tests/pass_to_pass.json"), None)
    p2p = load(t, []) if t else []
    by_file = collections.Counter(x.split("::")[0].removeprefix("tests/") for x in p2p)
    kb = ROOT / "knowledge" / "click-8.5.1"
    kb_counts = collections.Counter(p.relative_to(kb).parts[0] for p in kb.rglob("*")
                                    if p.is_file())
    return {
        "baseline_total": len(p2p),
        "baseline_files": len(by_file),
        "baseline_by_file": by_file.most_common(14),
        "knowledge": dict(kb_counts.most_common()),
        "knowledge_total": sum(kb_counts.values()),
        "axes": [{"axis": a, "title": ti, "module": m, "how": how}
                 for a, ti, m, _n, how in EXTENSION_POINTS],
    }


def spec_sample() -> dict:
    for md in sorted((ROOT / "runs").glob("*/spec/*.md"), reverse=True):
        return {"run": md.parent.parent.name, "task_id": md.stem, "md": read(md)}
    return {}


def main() -> None:
    from taskwright.graph import NODE_INFO, build_graph
    idea_rows, runs = ideas()
    data = {
        "generated": time.strftime("%Y-%m-%d %H:%M"),
        "meta": {"repo": "pallets/click", "tag": "8.5.1",
                 "commit": "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1",
                 "harbor": "0.25.x", "model": "qwen2.5-coder:3b",
                 "github": "https://github.com/itsvamz/taskwright"},
        "graph": build_graph().get_graph().draw_mermaid(),
        "nodes": NODE_INFO,
        "tasks": tasks(),
        "ideas": idea_rows,
        "runs": runs,
        "usage": usage(),
        "datasets": datasets(),
        "spec": spec_sample(),
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1))
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size:,} bytes): "
          f"{len(data['tasks'])} task(s), {len(idea_rows)} ideas, {len(runs)} runs")


if __name__ == "__main__":
    main()
