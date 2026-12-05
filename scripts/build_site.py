"""Build the static showcase site (site/index.html) from real task packages and run evidence.

Vercel serves site/ as plain static files; nothing runs server-side. Rebuild after new runs:
    uv run python scripts/build_site.py
"""

from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site" / "index.html"
REPO_URL = "https://github.com/itsvamz/taskwright"

CHECKS = {
    "G1-lint": ("Correct format", "harbor lint: every Harbor 0.25 rule"),
    "G2-nop": ("Doing nothing scores 0", "harbor run -a nop must give reward 0.0"),
    "G3-oracle": ("Answer key scores 100%", "harbor run -a oracle must give reward 1.0"),
    "G4-flake": ("Same result every time", "nop + oracle repeated 3x, tests shuffled"),
    "G5-mutation": ("Catches wrong answers", "planted bugs in the solution must fail the tests"),
    "G6-blind": ("Spec is enough on its own", "a model solves from instruction.md only"),
    "G7-quality": ("Passes a reviewer checklist", "Harbor's default rubric, local judge"),
}


def esc(s: object) -> str:
    return html.escape(str(s))


def load_json(p: Path, default):
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return default


def tasks() -> list[dict]:
    rows = []
    for t in sorted((ROOT / "tasks").iterdir()):
        if not (t / "task.toml").exists():
            continue
        gates = {}
        for g in sorted((ROOT / "runs").glob(f"gate-*/gates/{t.name}.json")):
            gates = load_json(g, {})
        rows.append({
            "id": t.name,
            "instruction": (t / "instruction.md").read_text(),
            "f2p": len(load_json(t / "tests" / "fail_to_pass.json", [])),
            "p2p": len(load_json(t / "tests" / "pass_to_pass.json", [])),
            "gates": gates,
        })
    return rows


def ideas() -> tuple[list[dict], int]:
    seen, out, runs = set(), [], 0
    for c in sorted((ROOT / "runs").glob("*/ideate/candidates.json"), reverse=True):
        runs += 1
        for row in load_json(c, []):
            slug = row.get("idea", {}).get("slug", "?")
            if slug in seen:
                continue
            seen.add(slug)
            out.append({"slug": slug, "axis": row.get("axis", ""),
                        "title": row.get("idea", {}).get("title", ""),
                        "accepted": row.get("accepted", False),
                        "reason": row.get("reason", "") or "novel and in scope"})
    return out, runs


def llm_usage() -> dict:
    calls = tin = tout = 0
    secs = 0.0
    for f in (ROOT / "runs").glob("*/llm_calls.jsonl"):
        for line in f.read_text().splitlines():
            try:
                d = json.loads(line)
            except ValueError:
                continue
            calls += 1
            tin += d.get("input_tokens") or 0
            tout += d.get("output_tokens") or 0
            secs += d.get("duration_sec") or 0
    return {"calls": calls, "in": tin, "out": tout, "min": round(secs / 60)}


def mermaid() -> str:
    import sys
    sys.path.insert(0, str(ROOT / "src"))
    from taskwright.graph import build_graph
    return build_graph().get_graph().draw_mermaid()


def gate_cards(gates: dict) -> str:
    cells = []
    for key, (name, how) in CHECKS.items():
        r = gates.get(key)
        state = "none" if r is None else ("pass" if r.get("passed") else "fail")
        summary = r.get("summary", "not run") if r else "not run"
        if key == "G6-blind" and r and "inconclusive" in summary:
            state = "warn"
        cells.append(f'<div class="gate {state}"><b>{esc(key[:2])} · {esc(name)}</b>'
                     f'<small>{esc(how)}</small><code>{esc(summary[:110])}</code></div>')
    return '<div class="gates">' + "".join(cells) + "</div>"


def main() -> None:
    ts = tasks()
    idea_rows, n_runs = ideas()
    use = llm_usage()
    kept = [i for i in idea_rows if i["accepted"]]
    rejected = [i for i in idea_rows if not i["accepted"]]

    task_html = ""
    for t in ts:
        passed = sum(1 for g in t["gates"].values() if g.get("passed"))
        task_html += f"""
<article class="card">
  <h3><code>{esc(t['id'])}</code> <span class="pill">{passed}/7 checks</span></h3>
  <p class="muted">{t['f2p']} hidden feature tests · {t['p2p']:,} existing tests must keep
  passing · <a href="{REPO_URL}/tree/main/tasks/{esc(t['id'])}">open package</a></p>
  {gate_cards(t['gates'])}
  <details><summary>Read the question the AI agent sees (instruction.md)</summary>
  <div class="md" data-md="{esc(t['instruction'])}"></div></details>
</article>"""

    def idea_li(i: dict) -> str:
        return (f"<li><code>{esc(i['slug'])}</code> <span class='muted'>{esc(i['axis'])}</span>"
                f"<br><small>{esc(i['reason'])}</small></li>")

    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Taskwright · fresh, provably fair coding tasks</title>
<style>
:root{{--ink:#0f172a;--mut:#64748b;--line:#e2e8f0;--acc:#4f46e5;--bg:#f8fafc}}
*{{box-sizing:border-box}}body{{margin:0;font:16px/1.55 system-ui,-apple-system,Segoe UI,sans-serif;
color:var(--ink);background:var(--bg)}}
main{{max-width:1040px;margin:auto;padding:0 20px 80px}}
header.hero{{background:linear-gradient(135deg,#1e1b4b,#4338ca);color:#fff;padding:64px 20px}}
header.hero div{{max-width:1040px;margin:auto}}h1{{font-size:40px;line-height:1.15;margin:0 0 12px}}
header p{{font-size:19px;opacity:.9;max-width:720px}}h2{{margin:56px 0 8px}}
.btn{{display:inline-block;background:#fff;color:#312e81;padding:10px 18px;border-radius:10px;
font-weight:600;text-decoration:none;margin-right:8px}}.muted{{color:var(--mut)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}}
.card{{background:#fff;border:1px solid var(--line);border-radius:14px;padding:18px 20px;margin:12px 0}}
.card h3{{margin:0 0 6px}}.pill{{background:#dcfce7;color:#166534;border-radius:99px;padding:2px 10px;
font-size:13px;vertical-align:middle}}
.gates{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;margin:14px 0}}
.gate{{border-radius:10px;padding:10px 12px;border:1px solid var(--line);display:flex;
flex-direction:column;gap:3px}}.gate small{{color:var(--mut)}}.gate code{{font-size:12px}}
.pass{{background:#f0fdf4;border-color:#bbf7d0}}.fail{{background:#fef2f2;border-color:#fecaca}}
.warn{{background:#fffbeb;border-color:#fde68a}}.none{{background:#f8fafc}}
.stat b{{font-size:28px;display:block}}code{{font-family:ui-monospace,Menlo,monospace}}
.md{{border-top:1px solid var(--line);margin-top:10px;padding-top:6px}}
.md pre{{background:#0f172a;color:#e2e8f0;padding:12px;border-radius:8px;overflow:auto}}
ul.ideas{{padding-left:18px}}ul.ideas li{{margin:6px 0}}
table{{border-collapse:collapse;width:100%;background:#fff}}td,th{{border:1px solid var(--line);
padding:8px 10px;text-align:left;vertical-align:top}}
nav{{position:sticky;top:0;z-index:9;background:#0f172acc;backdrop-filter:blur(8px);
padding:10px 20px;text-align:center}}nav a{{color:#e2e8f0;text-decoration:none;margin:0 12px;font-size:14px;
font-weight:500}}nav a:hover{{color:#fff}}h2{{scroll-margin-top:60px}}
summary{{cursor:pointer;font-weight:600;color:var(--acc)}}
</style></head><body>
<nav><a href="#how">How it works</a><a href="#graph">Factory graph</a><a href="#tasks">Tasks &amp; checks</a><a href="#ideas">Ideas</a><a href="#ai">AI &amp; infra</a><a href="#run">Run it</a></nav>
<header class="hero"><div>
<h1>AI coding benchmarks are leaking.<br>We make fresh ones, and prove they're fair.</h1>
<p>Taskwright is an automated factory that reads a real repository (pallets/click 8.5.1), invents
new features that don't exist upstream, and turns each one into a Harbor 0.25 task package:
a spec, hidden tests and a reference solution. Every package must pass 7 automatic checks.</p>
<a class="btn" href="{REPO_URL}">Source code</a><a class="btn" href="#tasks">See a task</a><a class="btn" href="#graph">How a task is made ↓</a>
</div></header>
<main>

<h2 id="how">How it works</h2>
<div class="grid">
 <div class="card"><h3>1 · Invent</h3>A local open-weight model proposes features. A deterministic
 novelty guard rejects anything that already exists in Click, including upstream <code>main</code>.</div>
 <div class="card"><h3>2 · Build the exam</h3>The model writes <code>instruction.md</code>, code and
 hidden tests. Docker runs them, and a repair loop feeds errors back until they pass.</div>
 <div class="card"><h3>3 · Prove it's fair</h3>Seven gates: doing nothing scores 0, the answer key
 scores 1, results repeat, planted bugs get caught, and more. A task that fails any gate is dropped.</div>
</div>

<h2 id="graph">The factory graph</h2>
<p class="muted">Drawn from the compiled LangGraph state machine in
<code>src/taskwright/graph.py</code>, so the diagram is the code. Dashed edges are decisions:
a failed step or a rejected task moves on to the next idea.</p>
<div class="card"><pre class="mermaid">{esc(mermaid())}</pre></div>

<h2 id="tasks">Task packages</h2>
<p class="muted">Base commit <code>cf19179e8e2fd54c601378cec9e0d21bb12b6fb1</code> (tag 8.5.1).
Reward: any existing test broken gives 0, otherwise the share of hidden feature tests passing.</p>
{task_html}

<h2 id="ideas">Explainable by design</h2>
<p class="muted">Every idea the model proposes is kept with the reason it was accepted or rejected
({len(idea_rows)} unique ideas across {n_runs} runs).</p>
<div class="grid">
 <div class="card"><h3>Kept ({len(kept)})</h3><ul class="ideas">{''.join(map(idea_li, kept[:12]))}</ul></div>
 <div class="card"><h3>Rejected ({len(rejected)})</h3><ul class="ideas">{''.join(map(idea_li, rejected[:12]))}</ul></div>
</div>

<h2 id="ai">AI &amp; infrastructure</h2>
<div class="grid">
 <div class="card stat"><b>qwen2.5-coder:3b</b>open-weight, run locally by Ollama</div>
 <div class="card stat"><b>{use['calls']}</b>model calls logged</div>
 <div class="card stat"><b>{use['in'] + use['out']:,}</b>tokens ({use['in']:,} in / {use['out']:,} out)</div>
 <div class="card stat"><b>$0</b>no paid API, no keys</div>
</div>
<table>
<tr><th>Layer</th><th>Tool</th></tr>
<tr><td>Orchestration</td><td>LangGraph state machine, Typer CLI</td></tr>
<tr><td>Model</td><td>Ollama + qwen2.5-coder:3b with JSON-schema constrained output (Pydantic)</td></tr>
<tr><td>Task format &amp; grading</td><td>Harbor 0.25 (lint, nop, oracle), pytest inside Docker</td></tr>
<tr><td>Isolation</td><td>Docker (Colima on macOS); grading runs with no network</td></tr>
<tr><td>Test quality</td><td>Mutation testing on the reference solution</td></tr>
<tr><td>Dashboard</td><td>Streamlit (local); this static page on Vercel</td></tr>
</table>

<h2 id="run">Run it yourself</h2>
<div class="card"><pre>git clone {REPO_URL} &amp;&amp; cd taskwright
uv sync &amp;&amp; uv tool install "harbor==0.25.*"
make baseline &amp;&amp; make validate      # nop 0.0, oracle 1.0 on every task
ollama pull qwen2.5-coder:3b
uv run taskwright factory 5          # ideate, spec, build, package, gates</pre>
See the README and TECHNICAL.md in the repository for details.</div>
</main>
<script type="module">
import {{ marked }} from "https://cdn.jsdelivr.net/npm/marked@15/lib/marked.esm.js";
import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";
document.querySelectorAll(".md").forEach(el => el.innerHTML = marked.parse(el.dataset.md));
mermaid.initialize({{ startOnLoad: false, theme: "neutral" }});
await mermaid.run({{ querySelector: ".mermaid" }});
</script>
</body></html>"""
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(page)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(page):,} bytes, {len(ts)} task(s))")


if __name__ == "__main__":
    main()
