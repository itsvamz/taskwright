"""S8: evidence report, a static HTML page summarising a factory run.

Each gate cell has three explicit states: pass, FAIL, or "not run". A gate is green only when its
recorded `passed` is literally True.
"""

from __future__ import annotations

import html
import json
from datetime import datetime, timezone
from pathlib import Path

from ..config import PROJECT_ROOT, RUNS_DIR, RepoConfig
from ..llm.client import read_manifest

GATES = ["G1-lint", "G2-nop", "G3-oracle", "G4-flake", "G5-mutation", "G6-blind", "G7-quality"]


def gate_cell(result: dict | None) -> str:
    if not result:
        return '<td class="skip">not run</td>'
    note = html.escape(result.get("summary", ""))
    if result.get("passed") is True:
        return f'<td class="ok" title="{note}">pass</td>'
    return f'<td class="bad" title="{note}">FAIL</td>'


def usage(run_dir: Path) -> dict:
    calls = read_manifest(run_dir / "llm_calls.jsonl")
    return {
        "calls": len(calls),
        "errors": sum(1 for c in calls if c.get("error")),
        "input_tokens": sum(c.get("input_tokens") or 0 for c in calls),
        "output_tokens": sum(c.get("output_tokens") or 0 for c in calls),
        "seconds": round(sum(c.get("duration_sec") or 0 for c in calls)),
        "models": sorted({c["model"] for c in calls}),
    }


def build_report(repo: RepoConfig, run_id: str, tasks: list[dict]) -> Path:
    run_dir = RUNS_DIR / run_id
    out_dir = PROJECT_ROOT / "reports" / run_id
    out_dir.mkdir(parents=True, exist_ok=True)
    u = usage(run_dir)
    rows = ""
    for t in tasks:
        g = t.get("gates", {})
        ready = all((g.get(name) or {}).get("passed") is True for name in GATES)
        rows += (f"<tr><td>{html.escape(t['task_id'])}</td><td>{html.escape(t.get('axis', ''))}"
                 f"</td><td>{html.escape(str(t.get('difficulty', '')))}</td>"
                 + "".join(gate_cell(g.get(name)) for name in GATES)
                 + f'<td class="{"ok" if ready else "bad"}">{"yes" if ready else "no"}</td></tr>')
    head = "".join(f"<th>{n}</th>" for n in GATES)
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Taskwright evidence report: {html.escape(run_id)}</title>
<style>
body{{font:15px/1.5 system-ui,sans-serif;margin:2rem auto;max-width:1100px;padding:0 1rem;color:#1f2328}}
table{{border-collapse:collapse;width:100%;margin:1rem 0}}
th,td{{border:1px solid #d0d7de;padding:6px 10px;text-align:left}}
th{{background:#f6f8fa}} .ok{{color:#1a7f37;font-weight:600}} .bad{{color:#cf222e;font-weight:600}}
.skip{{color:#6e7781}} code{{background:#f6f8fa;padding:1px 5px;border-radius:4px}}
</style></head><body>
<h1>Taskwright evidence report</h1>
<p>Run <code>{html.escape(run_id)}</code>, generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC.
Repository <code>{html.escape(repo.url)}</code> at <code>{repo.ref}</code> (<code>{repo.commit}</code>).</p>
<p>Local LLM usage (Ollama, no API cost): {u['calls']} calls ({u['errors']} failed),
{u['input_tokens']:,} input / {u['output_tokens']:,} output tokens, {u['seconds']} s,
models: {html.escape(', '.join(u['models']) or 'none')}.</p>
<table><thead><tr><th>Task</th><th>Axis</th><th>Difficulty</th>{head}<th>Ready</th></tr></thead>
<tbody>{rows or '<tr><td colspan="11">No tasks reached packaging in this run.</td></tr>'}</tbody></table>
<p>Hover a cell for its summary. Raw evidence: <code>runs/{html.escape(run_id)}/</code> and Harbor
job directories under <code>jobs/</code>.</p>
</body></html>"""
    (out_dir / "index.html").write_text(page)
    (out_dir / "summary.json").write_text(json.dumps({"usage": u, "tasks": tasks}, indent=2))
    return out_dir / "index.html"
