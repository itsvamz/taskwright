"""Taskwright UI: a self-explaining Streamlit dashboard.

Run with:  uv run streamlit run src/taskwright/ui.py

Everything runs locally (Docker via Colima, models via Ollama); no API keys. Long steps shell
out to the `taskwright` CLI so their output streams into the page.
"""

from __future__ import annotations

import json
import re
import subprocess
import tomllib
from datetime import datetime
from html import escape as esc
from pathlib import Path

import streamlit as st

from taskwright.config import CACHE_DIR, KNOWLEDGE_DIR, LLM, PROJECT_ROOT, RUNS_DIR, TASKS_DIR
from taskwright.config import CLICK as REPO
from taskwright.llm import LLMError, OllamaClient
from taskwright.stages.knowledge import EXTENSION_POINTS
from taskwright.stages.report import GATES, usage

st.set_page_config(page_title="Taskwright: fresh coding exams for AI agents", page_icon="🏭",
                   layout="wide")

BUNDLE = KNOWLEDGE_DIR / f"{REPO.slug}-{REPO.ref}"
P2P_FILE = CACHE_DIR / "baseline" / REPO.slug / REPO.ref / "pass_to_pass.json"
AXES = {a[0]: a[1] for a in EXTENSION_POINTS}
PAGES = ["The idea", "How a task is made", "How it's tested", "AI & infrastructure",
         "See a task", "Make a task", "Evidence log"]

# Each gate as a plain-language check: (short name, what it proves).
CHECKS = {
    "G1-lint": ("Correct format", "Harbor's own linter accepts the task folder."),
    "G2-nop": ("Doing nothing scores 0", "An agent that changes nothing gets 0, so the tests "
               "really need the new feature."),
    "G3-oracle": ("Answer key scores 100%", "Our reference solution passes every hidden test, "
                  "so the task is solvable."),
    "G4-flake": ("Same result every time", "Runs repeated 3 times and in shuffled order all "
                 "agree. No luck involved."),
    "G5-mutation": ("Catches wrong answers", "We plant small bugs in the answer key. The tests "
                    "must catch them, or the task is rejected."),
    "G6-blind": ("Spec is enough on its own", "A second AI tries the task seeing only the "
                 "instructions, to check nothing is left unsaid."),
    "G7-quality": ("Passes a reviewer checklist", "Harbor's official 11-point quality rubric, "
                   "checked locally."),
}

CSS = """
<style>
.block-container {padding-top: 2.2rem; max-width: 1180px;}
h1, h2, h3 {letter-spacing: -0.02em;}
[data-testid="stSidebar"] .stRadio label p {font-size: 0.95rem;}
[data-testid="stSidebar"] .stRadio > div {gap: 0.15rem;}
.tw-hero {background: radial-gradient(1200px 400px at 85% -20%, #8b5cf6 0%, transparent 60%),
          linear-gradient(135deg, #1e1b4b 0%, #312e81 55%, #4338ca 100%);
          color: #fff; border-radius: 20px; padding: 2.4rem 2.6rem; margin-bottom: 1.4rem;
          box-shadow: 0 20px 40px -20px rgba(49,46,129,.6);}
.tw-eyebrow {text-transform: uppercase; letter-spacing: .14em; font-size: .72rem;
             font-weight: 700; opacity: .75; margin-bottom: .6rem;}
.tw-hero h1 {color: #fff !important; font-size: 2.6rem; margin: 0 0 .5rem 0; line-height: 1.1;}
.tw-hero h1 span {background: linear-gradient(90deg,#c4b5fd,#67e8f9); -webkit-background-clip: text;
                  background-clip: text; color: transparent;}
.tw-hero p {color: #e0e7ff; font-size: 1.08rem; max-width: 760px; margin: 0 0 1.2rem 0;}
.tw-chip {display: inline-block; padding: .28rem .7rem; margin: 0 .4rem .4rem 0; border-radius: 999px;
          font-size: .8rem; font-weight: 600; background: rgba(255,255,255,.12);
          border: 1px solid rgba(255,255,255,.22); color: #fff;}
.tw-head {margin: .2rem 0 1.2rem 0;}
.tw-head .tw-eyebrow {color: #4f46e5; opacity: 1;}
.tw-head h1 {font-size: 2rem; margin: 0 0 .25rem 0;}
.tw-head p {color: #475569; margin: 0; font-size: 1rem;}
.tw-grid {display: grid; gap: 14px; margin: .4rem 0 1.4rem 0;}
.tw-g2 {grid-template-columns: repeat(2, 1fr);} .tw-g3 {grid-template-columns: repeat(3, 1fr);}
.tw-g4 {grid-template-columns: repeat(4, 1fr);} .tw-g7 {grid-template-columns: repeat(7, 1fr);}
.tw-card {background: #fff; border: 1px solid #e2e8f0; border-radius: 14px; padding: 1.1rem 1.2rem;
          box-shadow: 0 1px 2px rgba(15,23,42,.04);}
.tw-card h4 {margin: .1rem 0 .4rem 0; font-size: 1rem;}
.tw-card p {margin: 0; color: #475569; font-size: .92rem; line-height: 1.5;}
.tw-icon {width: 36px; height: 36px; border-radius: 10px; display: flex; align-items: center;
          justify-content: center; font-size: 1.1rem; margin-bottom: .6rem;}
.tw-stat .v {font-size: 1.9rem; font-weight: 800; color: #0f172a; line-height: 1.1;}
.tw-stat .l {font-size: .8rem; color: #64748b; font-weight: 600; text-transform: uppercase;
             letter-spacing: .05em; margin-top: .25rem;}
.tw-stat .s {font-size: .82rem; color: #94a3b8; margin-top: .15rem;}
.tw-steps {display: flex; gap: 0; margin: .6rem 0 1.6rem 0; position: relative;}
.tw-step {flex: 1; text-align: center; position: relative; padding: 0 .3rem;}
.tw-step:not(:last-child)::after {content: ""; position: absolute; top: 19px; left: 50%; width: 100%;
          height: 2px; background: linear-gradient(90deg,#c7d2fe,#e0e7ff); z-index: 0;}
.tw-num {width: 40px; height: 40px; border-radius: 50%; background: #eef2ff; color: #4338ca;
         border: 2px solid #c7d2fe; display: inline-flex; align-items: center;
         justify-content: center; font-weight: 800; position: relative; z-index: 1;}
.tw-step.hl .tw-num {background: #16a34a; color: #fff; border-color: #16a34a;}
.tw-step b {display: block; margin-top: .5rem; font-size: .88rem; color: #0f172a;}
.tw-step small {color: #64748b; font-size: .76rem; line-height: 1.3; display: block;}
.tw-gate {background: #fff; border: 1px solid #e2e8f0; border-radius: 12px; padding: .7rem .75rem;
          border-top: 4px solid var(--c);}
.tw-gate .id {font-size: .72rem; font-weight: 800; color: #64748b; letter-spacing: .06em;}
.tw-gate .nm {font-size: .86rem; font-weight: 700; color: #0f172a; margin: .1rem 0 .35rem 0;}
.tw-pill {display: inline-block; padding: .12rem .55rem; border-radius: 999px; font-size: .72rem;
          font-weight: 800; color: var(--c); background: var(--bg); text-transform: uppercase;
          letter-spacing: .04em;}
.tw-gaterow {background: #fff; border: 1px solid #e2e8f0; border-left: 5px solid var(--c);
             border-radius: 12px; padding: .9rem 1.1rem; margin-bottom: .2rem; display: flex;
             gap: 1rem; align-items: flex-start;}
.tw-gaterow .q {font-weight: 700; font-size: 1rem; color: #0f172a;}
.tw-gaterow .h {color: #64748b; font-size: .88rem; margin: .2rem 0 .45rem 0;}
.tw-gaterow code {font-size: .8rem;}
.tw-gaterow .badge {margin-left: auto; white-space: nowrap;}
.tw-banner {border-radius: 14px; padding: 1rem 1.3rem; display: flex; align-items: center; gap: 1rem;
            margin-bottom: 1rem; border: 1px solid var(--c); background: var(--bg);}
.tw-banner .big {font-size: 1.8rem; font-weight: 800; color: var(--c);}
.tw-tag {display: inline-block; padding: .2rem .6rem; border-radius: 6px; font-size: .78rem;
         font-weight: 600; background: #f1f5f9; color: #334155; margin: 0 .35rem .35rem 0;}
.tw-tag.ac {background: #eef2ff; color: #4338ca;}
[data-testid="stVerticalBlockBorderWrapper"] h1 {font-size: 1.7rem;}
[data-testid="stVerticalBlockBorderWrapper"] h2 {font-size: 1.25rem; margin-top: .8rem;}
@media (max-width: 900px) {.tw-g4,.tw-g7 {grid-template-columns: repeat(2,1fr);}
  .tw-g3 {grid-template-columns: 1fr;} .tw-steps {flex-wrap: wrap; row-gap: 1rem;}
  .tw-step {flex: 0 0 33%;} .tw-step::after {display: none;}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

COLOURS = {"green": ("#16a34a", "#dcfce7"), "red": ("#dc2626", "#fee2e2"),
           "orange": ("#d97706", "#fef3c7"), "gray": ("#64748b", "#f1f5f9")}


# ------------------------------------------------------------------ helpers

def html(markup: str) -> None:
    st.markdown(markup, unsafe_allow_html=True)


def header(eyebrow: str, title: str, subtitle: str = "") -> None:
    html(f'<div class="tw-head"><div class="tw-eyebrow">{esc(eyebrow)}</div>'
         f'<h1>{esc(title)}</h1><p>{esc(subtitle)}</p></div>')


def go(page: str) -> None:
    st.session_state["page"] = page


def read(p: Path) -> str:
    return p.read_text() if p.exists() else ""


def mtime(p: Path) -> str:
    return datetime.fromtimestamp(p.stat().st_mtime).strftime("%d %b %H:%M")


def task_dirs() -> list[Path]:
    return sorted(p for p in TASKS_DIR.iterdir() if (p / "task.toml").exists()) \
        if TASKS_DIR.exists() else []


def gate_results(task: str) -> dict:
    path = RUNS_DIR / f"gate-{task}" / "gates" / f"{task}.json"
    return json.loads(path.read_text()) if path.exists() else {}


def check_state(r: dict | None) -> tuple[str, str]:
    if not r:
        return "not run", "gray"
    if r.get("passed") is not True:
        return "failed", "red"
    if "inconclusive" in str(r.get("summary", "")):
        return "inconclusive", "orange"
    return "passed", "green"


def n_passed(results: dict) -> int:
    return sum(1 for g in GATES if (results.get(g) or {}).get("passed") is True)


def check_tiles(results: dict) -> None:
    tiles = ""
    for g in GATES:
        label, colour = check_state(results.get(g))
        c, bg = COLOURS[colour]
        tiles += (f'<div class="tw-gate" style="--c:{c};--bg:{bg}" title="{esc(CHECKS[g][1])}">'
                  f'<div class="nm">{esc(CHECKS[g][0])}</div>'
                  f'<span class="tw-pill">{label}</span></div>')
    html(f'<div class="tw-grid tw-g7">{tiles}</div>')


def running_jobs() -> list[str]:
    try:
        out = subprocess.run(["ps", "-axo", "command"], capture_output=True, text=True).stdout
    except OSError:
        return []
    jobs = []
    for line in out.splitlines():
        m = re.search(r"/taskwright (gates|ideate|spec|build|factory|calibrate)\b(.*)", line)
        if m and "uv run" not in line:
            jobs.append(f"{m.group(1)}{m.group(2)}".replace(str(PROJECT_ROOT) + "/", ""))
    return jobs


def running_banner(match: str = "") -> bool:
    jobs = [j for j in running_jobs() if match in j]
    for j in jobs:
        st.info(f"**Working on it:** `taskwright {j}`. Refresh the page to see progress.",
                icon="⏳")
    return bool(jobs)


def run_live(args: list[str]) -> int:
    cmd = ["uv", "run", "taskwright", *args]
    box = st.empty()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                            cwd=str(PROJECT_ROOT))
    out: list[str] = []
    for line in proc.stdout:  # type: ignore[union-attr]
        out.append(line)
        box.code("".join(out[-150:]), language="text", height=320)
    proc.wait()
    st.cache_data.clear()
    return proc.returncode


@st.cache_data(ttl=20)
def setup_ok() -> list[tuple[str, bool, str]]:
    try:
        docker = subprocess.run(["docker", "info"], capture_output=True, timeout=10).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        docker = False
    try:
        OllamaClient().ping()
        model, why = True, LLM.model
    except LLMError as exc:
        model, why = False, str(exc)[:120]
    return [("Docker", docker, "running" if docker else
             "start it: colima start --cpu 2 --memory 3 --vm-type vz"),
            ("Local AI model", model, why)]


def latest_ideas() -> tuple[list[dict], Path | None]:
    for f in sorted(RUNS_DIR.glob("*/ideate/ideas.json"), key=lambda p: p.stat().st_mtime,
                    reverse=True):
        ideas = json.loads(f.read_text())
        if ideas:
            return ideas, f.parents[1]
    return [], None


# ------------------------------------------------------------------ sidebar

st.session_state.setdefault("page", PAGES[0])
with st.sidebar:
    st.markdown("## 🏭 Taskwright")
    st.caption("Fresh coding exams for AI agents, proven fair automatically.")
    st.radio("Go to", PAGES, key="page", label_visibility="collapsed")
    st.divider()
    for name, ok, detail in setup_ok():
        st.markdown(f"{'🟢' if ok else '🔴'} {name}", help=detail)
    st.caption("100% free and local · no API keys")

page = st.session_state["page"]
tasks = task_dirs()

# ------------------------------------------------------------------ the idea

if page == "The idea":
    html(f"""
<div class="tw-hero">
  <div class="tw-eyebrow">Innodata AI Hackathon · Track 1</div>
  <h1>AI coding benchmarks are leaking.<br><span>We make fresh ones, and prove they're fair.</span></h1>
  <p>Benchmarks like SWE-bench are built from <b>old public GitHub fixes</b>. Models have
  seen them during training, so scores can reflect memory instead of skill. <b>Taskwright</b> invents
  <b>brand-new features</b> for a real codebase (here: the Click library, {esc(REPO.ref)}),
  turns each into a ready-to-run exam for AI agents, and <b>automatically proves</b> every exam
  is fair before it's used.</p>
  <span class="tw-chip">🆕 Never-seen tasks</span><span class="tw-chip">✅ 7 automatic fairness checks</span>
  <span class="tw-chip">⚓ Harbor format</span><span class="tw-chip">🔒 Free &amp; local, no API keys</span>
</div>""")

    st.markdown("### How it works")
    html("""
<div class="tw-grid tw-g3">
 <div class="tw-card"><div class="tw-icon" style="background:#e0e7ff">💡</div>
  <h4>1 · Invent</h4><p>A local AI proposes a small feature Click doesn't have. We auto-reject
  anything that already exists, even on Click's latest version, so the task is truly new.</p></div>
 <div class="tw-card"><div class="tw-icon" style="background:#fae8ff">🛠️</div>
  <h4>2 · Build the exam</h4><p>It writes the instructions the agent will get, a hidden test
  suite, and an answer key, then packages it all as a standard Harbor task.</p></div>
 <div class="tw-card"><div class="tw-icon" style="background:#dcfce7">🛡️</div>
  <h4>3 · Prove it's fair</h4><p>Seven automatic checks: solvable, can't be passed by doing
  nothing, stable, catches wrong answers… A task that fails any check is thrown away.</p></div>
</div>""")

    if tasks:
        t = tasks[0]
        meta = tomllib.loads(read(t / "task.toml"))
        results = gate_results(t.name)
        f2p = json.loads(read(t / "tests/fail_to_pass.json") or "[]")
        p2p = json.loads(read(t / "tests/pass_to_pass.json") or "[]")
        st.markdown("### Example: one finished exam")
        html(f"""
<div class="tw-card" style="margin-bottom:.8rem">
 <div class="tw-eyebrow" style="color:#4f46e5;opacity:1">The AI agent is asked to</div>
 <h3 style="margin:.1rem 0 .8rem 0">{esc(meta.get('task', {}).get('description', t.name))}</h3>
 <div class="tw-grid tw-g3" style="margin:0">
  <div class="tw-stat"><div class="v">{len(f2p)}</div><div class="l">hidden tests</div>
   <div class="s">check the new feature</div></div>
  <div class="tw-stat"><div class="v">{len(p2p):,}</div><div class="l">existing tests</div>
   <div class="s">must not break (or score = 0)</div></div>
  <div class="tw-stat"><div class="v">{n_passed(results)}/7</div><div class="l">fairness checks</div>
   <div class="s">passed</div></div>
 </div>
</div>""")
        if results:
            check_tiles(results)
        c1, c2 = st.columns(2)
        c1.button("Open this exam →", on_click=go, args=("See a task",), type="primary",
                  width="stretch")
        c2.button("Make a new one →", on_click=go, args=("Make a task",), width="stretch")

    l1, l2, l3 = st.columns(3)
    l1.button("How a task is made →", on_click=go, args=("How a task is made",), width="stretch")
    l2.button("How it's tested →", on_click=go, args=("How it's tested",), width="stretch")
    l3.button("AI & infrastructure →", on_click=go, args=("AI & infrastructure",),
              width="stretch")

    st.markdown("### Explainable by design")
    st.caption("Nothing is a black box. Every decision the factory makes is saved with its "
               "reason. These are real decisions from the latest run:")
    cand_files = sorted(RUNS_DIR.glob("*/ideate/candidates.json"),
                        key=lambda p: p.stat().st_mtime) if RUNS_DIR.exists() else []
    if cand_files:
        rows = json.loads(cand_files[-1].read_text())
        kept = [r for r in rows if r.get("accepted")][:2]
        rejected = [r for r in rows if r.get("accepted") is False][:3]
        cards = ""
        for r in kept + rejected:
            ok = r.get("accepted")
            c, bg = COLOURS["green" if ok else "red"]
            title = (r.get("idea") or {}).get("title", "")[:90]
            cards += (f'<div class="tw-gaterow" style="--c:{c};--bg:{bg}"><div style="flex:1">'
                      f'<div class="q">{esc(title)}</div><div class="h" style="margin:.2rem 0 0 0">'
                      f'{esc(AXES.get(r.get("axis"), ""))} · {esc(str(r.get("reason", ""))[:220])}'
                      f'</div></div><div class="badge"><span class="tw-pill">'
                      f'{"kept" if ok else "rejected"}</span></div></div>')
        html(cards)
    html("""<div class="tw-grid tw-g3">
 <div class="tw-card"><h4>Every AI call logged</h4><p>Stage, model, seed, tokens and time for
  each call, so any output can be traced and reproduced.</p></div>
 <div class="tw-card"><h4>Every check has evidence</h4><p>Raw Harbor results, mutation tables and
  judge reasoning are stored next to each verdict.</p></div>
 <div class="tw-card"><h4>Rules, not vibes</h4><p>Accept/reject decisions are made by
  deterministic code. The AI proposes; the rules decide.</p></div>
</div>""")

    st.markdown("### Why it matters")
    html("""
<div class="tw-grid tw-g3">
 <div class="tw-card"><h4>For AI labs</h4><p>An endless supply of uncontaminated tasks to
  measure coding agents honestly.</p></div>
 <div class="tw-card"><h4>For data teams</h4><p>Replaces days of hand-writing and reviewing
  each task with a pipeline that rejects bad tasks on its own.</p></div>
 <div class="tw-card"><h4>Built to extend</h4><p>Click is the demo. The repo, commit and test command live in one
  config, so other Python projects are the natural next step.</p></div>
</div>""")

# ------------------------------------------------------------------ how a task is made

elif page == "How a task is made":
    header("Pipeline", "How a task is made",
           "The factory is a LangGraph state machine. This diagram is drawn from the compiled "
           "graph itself, so it is exactly what runs.")
    from taskwright.graph import graph_dot
    with st.container(border=True):
        st.graphviz_chart(st.cache_data(graph_dot)(), width="stretch")
        st.caption("Solid arrows always happen. Dashed arrows are decisions: a failed step or a "
                   "rejected task goes to `record`, and the graph moves on to the next idea. "
                   "Hover a node for details.")

    STAGES = [
        ("learn", "📚", "Learn the repo",
         "Click's source is summarised into a knowledge bundle (modules, public API, conventions, "
         "where features plug in). Click's full test suite runs 3× in Docker to find the "
         "2,434 tests that pass reliably.", ["git", "Python AST", "OKF v0.3", "Docker", "pytest"],
         "knowledge/ · pass_to_pass.json"),
        ("invent", "💡", "Invent a feature",
         "The local model proposes one feature per kind, in a fixed JSON shape. A deterministic "
         "novelty guard then checks it: new names must not exist in Click (git grep), not even on "
         "upstream main; no duplicates; concrete rules; nothing unsafe. Rejections are fed back "
         "so the model retries.", ["Ollama", "qwen2.5-coder", "JSON-schema decoding", "Pydantic",
                                   "git grep"], "ideas.json · candidates.json (with reasons)"),
        ("specify", "📝", "Write the spec",
         "The model writes instruction.md: background, exact public API, numbered behaviour "
         "rules, examples, exact error messages and what's out of scope.",
         ["Ollama", "Pydantic schema"], "instruction.md"),
        ("build", "🛠️", "Build solution + hidden tests",
         "An agent loop: the model proposes search/replace edits (sandboxed to src/click/) and "
         "a pytest file. They're applied to a fresh copy of Click and run in Docker. Failures go "
         "back to the model, up to 4 rounds. Tests must fail on the original code and pass with "
         "the change.", ["Ollama", "git", "Docker", "pytest"], "feature.patch · test_feature_*.py"),
        ("package", "📦", "Package for Harbor",
         "Everything is rendered into a standard Harbor task: a pinned Dockerfile, hidden tests, "
         "the answer key, and task.toml with a separate no-network grader.",
         ["Jinja2", "Harbor 0.25 schema"], "tasks/<id>/"),
        ("prove", "🛡️", "Prove it's fair",
         "Seven automatic checks (see the next page). Fail any one and the task is thrown away.",
         ["Harbor", "Docker", "pytest", "AST mutation", "Ollama"], "gates/<id>.json"),
        ("calibrate", "🎯", "Measure difficulty",
         "Local models attempt the task blind; their pass rate becomes easy / medium / hard in "
         "task.toml.", ["Ollama", "Harbor grading"], "difficulty label"),
        ("record", "🧾", "Record",
         "Each outcome, kept or rejected, is written to the run's summary and HTML report.",
         ["JSON", "HTML report"], "summary.json · report"),
    ]
    cols = st.columns(2)
    for i, (node, icon, title, text, tech, out) in enumerate(STAGES):
        chips = "".join(f'<span class="tw-tag ac">{esc(t)}</span>' for t in tech)
        cols[i % 2].markdown(
            f'<div class="tw-card" style="margin-bottom:14px"><div style="display:flex;gap:.6rem;'
            f'align-items:center"><div class="tw-icon" style="background:#eef2ff;margin:0">{icon}'
            f'</div><div><div class="tw-eyebrow" style="color:#4f46e5;opacity:1;margin:0">node: '
            f'{node}</div><h4 style="margin:0">{esc(title)}</h4></div></div>'
            f'<p style="margin:.6rem 0">{esc(text)}</p>{chips}'
            f'<p style="margin-top:.4rem;font-size:.8rem">Output: <code>{esc(out)}</code></p></div>',
            unsafe_allow_html=True)
    with st.expander("Run the whole graph from a terminal"):
        st.code("uv run taskwright factory 5      # LangGraph: invent → … → record, until 5 kept\n"
                "uv run taskwright factory 1 --axis A-param-type", language="bash")

# ------------------------------------------------------------------ how it's tested

elif page == "How it's tested":
    header("Testing", "How it's tested",
           "Three layers: how an AI agent's answer is graded, how we prove each task is fair, "
           "and how Taskwright tests itself.")
    t0 = tasks[0].name if tasks else ""
    res = gate_results(t0) if t0 else {}
    f2p_n = len(json.loads(read(TASKS_DIR / t0 / "tests/fail_to_pass.json") or "[]")) if t0 else 0
    p2p_n = len(json.loads(P2P_FILE.read_text())) if P2P_FILE.exists() else 0

    st.markdown("### Layer 1 · Grading an AI agent's answer")
    with st.container(border=True):
        st.graphviz_chart(f"""
digraph {{ rankdir=LR; bgcolor="transparent"; node [shape=box style="rounded,filled"
 fontname="Helvetica" fontsize=11 color="#6366f1" fillcolor="#eef2ff"]; edge [color="#94a3b8"
 fontname="Helvetica" fontsize=9 fontcolor="#64748b"];
 A [label="AI agent\\nreads instruction.md\\nedits Click source"];
 C1 [label="Agent container\\n(Docker, non-root)"];
 V [label="Grader container\\nseparate · NO network" fillcolor="#dcfce7" color="#16a34a"];
 P [label="{p2p_n:,} existing tests\\n(pass-to-pass)"];
 F [label="{f2p_n} hidden feature tests\\n(fail-to-pass)"];
 R [label="Reward" shape=ellipse fillcolor="#0f172a" fontcolor="white"];
 A -> C1; C1 -> V [label=" only /app/src copied"]; V -> P; V -> F;
 P -> R [label=" any broken → 0"]; F -> R [label=" passed / total"]; }}""", width="stretch")
        st.markdown("Only the agent's source folder reaches the grader, so it **can't touch the "
                    "tests**. Breaking anything that worked before scores **0**, and otherwise "
                    "the score is the share of hidden tests passed. Built on **Harbor 0.25**, "
                    "**Docker** and **pytest**.")

    st.markdown("### Layer 2 · Seven checks that prove a task is fair")
    st.caption("Every check fails closed: an error or timeout counts as a fail, never as a pass. "
               "Results shown are the real ones for the sample task.")
    GATE_DETAIL = {
        "G1-lint": ("`harbor lint --select ALL` on the task folder.", "0 findings",
                    ["Harbor CLI"]),
        "G2-nop": ("A Harbor trial with the built-in *nop* agent, which changes nothing.",
                   "reward 0.0 and no existing test broken", ["Harbor", "Docker"]),
        "G3-oracle": ("A Harbor trial with the *oracle* agent, which applies the answer key.",
                      "reward exactly 1.0", ["Harbor", "Docker"]),
        "G4-flake": ("nop and oracle repeated 3× each; the hidden tests also run in a seeded "
                     "shuffle and in reverse order.", "every run identical",
                     ["Harbor", "pytest", "Docker"]),
        "G5-mutation": ("(a) Mutation testing: up to 24 small bugs (flipped comparisons, booleans, "
                        "arithmetic, constants, strings, `return None`) are planted one at a time "
                        "in the answer key's new lines. (b) The model writes 5 plausible-but-wrong "
                        "versions: off-by-one, missed edge case, wrong precedence, wrong error "
                        "text, half-done feature.",
                        "≥80% of mutants caught, every wrong version scores below 1.0",
                        ["Python AST", "Docker", "pytest", "Ollama"]),
        "G6-blind": ("A second model solves the task seeing only instruction.md and the source, "
                     "like a real agent. If it fails, a judge model compares the spec with the "
                     "failing tests: was the behaviour actually written down?",
                     "solved, or failures caused by the solver rather than a spec gap",
                     ["Ollama", "Docker", "pytest"]),
        "G7-quality": ("Harbor's official default-rubric.toml (11 criteria). Mechanical points "
                       "are checked by code, judgement points by the model one at a time "
                       "(PASS / FAIL / N/A).", "all criteria pass (documented waivers only)",
                       ["Harbor rubric", "Ollama"]),
    }
    for g in GATES:
        how, crit, tech = GATE_DETAIL[g]
        r = res.get(g)
        label, colour = check_state(r)
        c, bg = COLOURS[colour]
        chips = "".join(f'<span class="tw-tag ac">{esc(t)}</span>' for t in tech)
        how_html = re.sub(r"`([^`]+)`", r"<code>\1</code>", esc(how))
        how_html = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", how_html)
        html(f'<div class="tw-gaterow" style="--c:{c};--bg:{bg}"><div style="flex:1">'
             f'<div class="q">{esc(CHECKS[g][0])}</div><div class="h">{esc(CHECKS[g][1])}</div>'
             f'<p style="margin:.3rem 0;font-size:.9rem"><b>How:</b> {how_html}</p>'
             f'<p style="margin:.2rem 0 .5rem 0;font-size:.9rem"><b>Pass if:</b> {esc(crit)}</p>'
             f'{chips}' + (f'<div style="margin-top:.4rem"><b style="font-size:.85rem">Sample '
                           f'result:</b> <code>{esc(str(r.get("summary", "")))}</code></div>'
                           if r else "")
             + f'</div><div class="badge"><span class="tw-pill">{label}</span></div></div>')

    st.markdown("### Layer 3 · Taskwright tests itself")
    html("""<div class="tw-grid tw-g3">
 <div class="tw-card"><h4>Unit tests</h4><p>31 pytest tests: the edit sandbox can't escape
  src/click/, mutation mapping, novelty extraction, the LLM client (with a mock server), the
  LangGraph wiring, and gate status logic.</p></div>
 <div class="tw-card"><h4>Golden task</h4><p>A reference task (Duration) that must always pass
  all 7 checks. It's the regression test for the whole pipeline.</p></div>
 <div class="tw-card"><h4>Lint</h4><p>ruff on the code; Harbor's own linter on every task.</p></div>
</div>""")

# ------------------------------------------------------------------ AI & infrastructure

elif page == "AI & infrastructure":
    header("AI stack", "AI & infrastructure",
           "Which model does what, how a small local model is made reliable, and where "
           "everything runs.")
    total = {"calls": 0, "input_tokens": 0, "output_tokens": 0, "seconds": 0}
    if RUNS_DIR.exists():
        for rd in RUNS_DIR.iterdir():
            if rd.is_dir():
                u = usage(rd)
                for k in total:
                    total[k] += u[k]
    small = "qwen2.5-coder:3b" in LLM.model
    html(f"""
<div class="tw-hero" style="padding:1.8rem 2.2rem">
 <div class="tw-eyebrow">Model in use</div>
 <h1 style="font-size:2rem"><span>{esc(LLM.model)}</span></h1>
 <p>Alibaba's open-weight code model, served locally by <b>Ollama</b> on the laptop's Apple GPU
 (Metal). No cloud, no API key, no per-token cost.</p>
 <span class="tw-chip">{'3.1B parameters' if small else 'local model'}</span>
 <span class="tw-chip">{'Q4_K_M quantised · 1.9 GB' if small else ''}</span>
 <span class="tw-chip">32k context (we use 4–12k)</span>
 <span class="tw-chip">fixed seed {LLM.seed} → reproducible</span>
 <span class="tw-chip">swap with OLLAMA_MODEL=qwen2.5-coder:7b</span>
</div>""")
    stat = lambda v, l, s: (v, l, s)  # noqa: E731
    cells = "".join(f'<div class="tw-card tw-stat"><div class="v">{esc(v)}</div><div class="l">'
                    f'{esc(lab)}</div><div class="s">{esc(s)}</div></div>' for v, lab, s in [
        stat(f"{total['calls']}", "AI calls so far", "all logged"),
        stat(f"{total['input_tokens'] // 1000}k / {total['output_tokens'] // 1000}k",
             "tokens in / out", "measured by Ollama"),
        stat(f"{total['seconds'] // 60} min", "model time", "on an 8 GB M1"),
        stat("$0", "API cost", "fully local")])
    html(f'<div class="tw-grid tw-g4">{cells}</div>')

    st.markdown("### Where AI is used, and where it isn't")
    c1, c2 = st.columns(2)
    with c1.container(border=True):
        st.markdown("**🤖 AI (local LLM)**")
        st.markdown("- **invent**: propose features\n- **specify**: write instruction.md\n"
                    "- **build**: write code + hidden tests (agent loop)\n"
                    "- **G5**: write plausible-but-wrong versions\n"
                    "- **G6**: blind solver + spec judge\n- **G7**: rubric judgement points\n"
                    "- **calibrate**: blind attempts for difficulty")
    with c2.container(border=True):
        st.markdown("**⚙️ Deterministic (no AI, can't hallucinate)**")
        st.markdown("- Novelty guard (git grep, upstream check)\n- Edit sandbox and patching\n"
                    "- Running tests in Docker\n- Grading formula\n"
                    "- G1–G4 checks and mutation operators\n- Accept / reject decisions")

    st.markdown("### Making a small model reliable")
    html("""<div class="tw-grid tw-g3">
 <div class="tw-card"><h4>Constrained output</h4><p>Every call passes a JSON schema to Ollama, so
  the model can only produce valid structure. Pydantic validates it, and a failure is fed back
  for one retry.</p></div>
 <div class="tw-card"><h4>Focused context</h4><p>Instead of the whole repo, each call gets about
  2.5k characters of relevant API and conventions from the knowledge bundle.</p></div>
 <div class="tw-card"><h4>Real feedback loops</h4><p>The build agent sees actual pytest output
  from Docker and repairs its own code. Novelty rejections come back with reasons.</p></div>
 <div class="tw-card"><h4>Small edits, not whole files</h4><p>Search/replace edits, sandboxed to
  src/click/, so a small model can't rewrite or escape the package.</p></div>
 <div class="tw-card"><h4>One question per call</h4><p>Rubric criteria are judged one at a time
  with a fixed PASS / FAIL / N/A answer.</p></div>
 <div class="tw-card"><h4>Fully traceable</h4><p>Each call's stage, model, seed, token counts and
  timing are written to llm_calls.jsonl.</p></div>
</div>""")

    st.markdown("### Infrastructure")
    with st.container(border=True):
        st.graphviz_chart("""
digraph { rankdir=LR; bgcolor="transparent"; compound=true;
 node [shape=box style="rounded,filled" fontname="Helvetica" fontsize=11 color="#6366f1" fillcolor="#eef2ff"];
 edge [color="#94a3b8" fontname="Helvetica" fontsize=9 fontcolor="#64748b"];
 subgraph cluster_mac { label="MacBook (Apple M1, 8 GB)"; fontname="Helvetica"; style="rounded"; color="#cbd5e1";
   UI [label="Streamlit\\ndashboard"]; CLI [label="Typer CLI\\ntaskwright"];
   LG [label="LangGraph\\nfactory graph" fillcolor="#fae8ff" color="#c026d3"];
   OL [label="Ollama\\nqwen2.5-coder · Metal GPU" fillcolor="#e0e7ff"];
   subgraph cluster_vm { label="Colima VM (Docker engine, 2 CPU · 3 GB)"; style="rounded,dashed"; color="#94a3b8";
     IMG [label="Task image\\nPython + Click @ cf19179"];
     AG [label="Agent container"]; GR [label="Grader container\\nno network" fillcolor="#dcfce7" color="#16a34a"]; }
   H [label="Harbor 0.25\\ntrials + lint"]; }
 UI -> CLI -> LG; LG -> OL [label=" HTTP :11434"]; LG -> IMG [label=" build & test"];
 LG -> H; H -> AG; H -> GR; }""", width="stretch")

    st.markdown("### Full stack (all free & open source)")
    st.dataframe([
        {"Layer": "Orchestration", "Technology": "LangGraph", "Role": "factory state machine with retry / reject edges"},
        {"Layer": "LLM serving", "Technology": "Ollama", "Role": "local inference, JSON-schema constrained decoding"},
        {"Layer": "Model", "Technology": "Qwen2.5-Coder 3B (7B optional)", "Role": "ideas, specs, code, tests, judging"},
        {"Layer": "Validation", "Technology": "Pydantic", "Role": "typed schemas for every model output"},
        {"Layer": "Task format", "Technology": "Harbor 0.25", "Role": "task standard, nop/oracle trials, lint, rubric"},
        {"Layer": "Isolation", "Technology": "Docker + Colima", "Role": "reproducible images, no-network grader"},
        {"Layer": "Testing", "Technology": "pytest + AST mutation", "Role": "grading, mutation testing, unit tests"},
        {"Layer": "Knowledge", "Technology": "OKF v0.3 + Python AST", "Role": "repo summary that grounds the model"},
        {"Layer": "Templates", "Technology": "Jinja2", "Role": "renders Harbor task folders"},
        {"Layer": "Interface", "Technology": "Streamlit · Typer · Rich", "Role": "dashboard and CLI"},
        {"Layer": "Tooling", "Technology": "uv · ruff · git", "Role": "env, lint, patches, novelty checks"},
    ], width="stretch", hide_index=True, height=460)

# ------------------------------------------------------------------ see a task

elif page == "See a task":
    header("Exam viewer", "See a task",
           "Everything an AI agent gets, how it is graded, and the proof the task is fair.")
    if not tasks:
        st.info("No tasks yet.")
        st.button("Make one →", on_click=go, args=("Make a task",))
    else:
        name = st.selectbox("Task", [t.name for t in tasks], label_visibility="collapsed")
        td = TASKS_DIR / name
        meta = tomllib.loads(read(td / "task.toml"))
        md = meta.get("metadata", {})
        f2p = json.loads(read(td / "tests/fail_to_pass.json") or "[]")
        p2p = json.loads(read(td / "tests/pass_to_pass.json") or "[]")
        results = gate_results(name)
        axis = md.get("variation_axis", "?")

        html(f'<div class="tw-card" style="margin-bottom:1rem"><h3 style="margin:0 0 .6rem 0">'
             f'{esc(meta.get("task", {}).get("description", name))}</h3>'
             f'<span class="tw-tag ac">{esc(AXES.get(axis, axis))}</span>'
             f'<span class="tw-tag">{len(f2p)} hidden tests</span>'
             f'<span class="tw-tag">{len(p2p):,} existing tests protected</span>'
             f'<span class="tw-tag">{n_passed(results)}/7 checks passed</span></div>')

        t1, t2, t3 = st.tabs(["1 · The question", "2 · Fairness checks", "3 · Answer key & tests"])
        with t1:
            st.caption("This is exactly what the AI agent reads (instruction.md). It also gets "
                       "the Click source code, and nothing else.")
            with st.container(border=True):
                st.markdown(read(td / "instruction.md"))
        with t2:
            busy = running_banner(f"gates tasks/{name}")
            st.caption("A task is only kept if it passes all seven.")
            for g in GATES:
                r = results.get(g)
                label, colour = check_state(r)
                c, bg = COLOURS[colour]
                html(f'<div class="tw-gaterow" style="--c:{c};--bg:{bg}"><div>'
                     f'<div class="q">{esc(CHECKS[g][0])}</div>'
                     f'<div class="h">{esc(CHECKS[g][1])}</div>'
                     + (f'<code>{esc(str(r.get("summary", "")))}</code>' if r else "")
                     + f'</div><div class="badge"><span class="tw-pill">{label}</span></div></div>')
                if label == "inconclusive":
                    st.caption("⚠️ The small local AI couldn't write working code at all, so this "
                               "check couldn't judge the instructions either way. A bigger "
                               "model would make it conclusive.")
            with st.expander("Raw evidence (for reviewers)"):
                st.json(results, expanded=False)
            if not busy and st.button("Re-run the checks (15–30 min)"):
                rc = run_live(["gates", str(td)])
                (st.success if rc == 0 else st.error)("Done." if rc == 0 else "A check failed.")
        with t3:
            st.markdown(f"**Scoring:** break any of Click's {len(p2p):,} existing tests and the "
                        f"score is **0**. Otherwise score = share of the {len(f2p)} hidden tests "
                        "that pass. Grading runs in a separate sandbox with no internet.")
            for tf in sorted((td / "tests").glob("test_feature_*.py")):
                with st.expander(f"Hidden tests ({tf.name})"):
                    st.code(tf.read_text(), language="python")
            with st.expander("Answer key (reference solution)"):
                st.code(read(td / "solution/feature.patch"), language="diff")
            with st.expander("Run it yourself"):
                st.code(f"harbor run -p tasks/{name} -a oracle   # answer key  -> 1.0\n"
                        f"harbor run -p tasks/{name} -a nop      # do nothing  -> 0.0",
                        language="bash")

# ------------------------------------------------------------------ make a task

elif page == "Make a task":
    header("Live demo", "Make a task", "Watch the local AI invent and build a brand-new exam.")
    running_banner()
    st.caption(f"Runs on this laptop with {LLM.model}. Each AI step takes about a minute, so be "
               "patient. Ideas that already exist in Click are thrown out automatically.")

    st.markdown("#### Step 1 · Invent ideas")
    axes = st.multiselect("What kind of feature? (leave empty for all)", list(AXES),
                          format_func=lambda a: AXES[a])
    if st.button("💡 Invent ideas", type="primary"):
        args = ["ideate"]
        for a in axes:
            args += ["--axis", a]
        rc = run_live(args)
        (st.success if rc == 0 else st.error)("Ideas ready below." if rc == 0 else "Failed.")

    st.markdown("#### Step 2 · Pick an idea and build the exam")
    ideas, run_dir = latest_ideas()
    if not ideas:
        st.info("No ideas yet. Do step 1 first.")
    else:
        for idea in ideas:
            built = (TASKS_DIR / f"click-{idea['slug']}").exists()
            with st.container(border=True):
                left, right = st.columns([4, 1])
                left.markdown(f"**{idea['title']}**  \n:violet-background[{AXES.get(idea['axis'], '')}]")
                with left.expander("What it would add"):
                    st.markdown(f"`{idea.get('public_api', '')}`")
                    for rule in idea.get("behaviour_rules", []):
                        st.markdown(f"- {rule}")
                if built:
                    right.button("Open →", key=f"open-{idea['slug']}", on_click=go,
                                 args=("See a task",), width="stretch")
                elif right.button("🛠️ Build", key=f"b-{idea['slug']}", width="stretch"):
                    st.session_state["build"] = (idea["slug"], run_dir.name)
        target = st.session_state.pop("build", None)
        if target:
            slug, run_id = target
            st.markdown(f"##### Building `{slug}`: writing instructions, then code and tests")
            rc = run_live(["spec", slug, "--run", run_id])
            if rc == 0:
                rc = run_live(["build", slug, "--run", run_id])
            if rc == 0:
                st.success("Exam built. Open it in **See a task** and run its fairness checks.")
            else:
                st.error("The AI couldn't get this one to work. That's expected sometimes with "
                         "a small local model; the attempt is saved under runs/. Try another idea.")

# ------------------------------------------------------------------ under the hood

elif page == "Evidence log":
    header("For reviewers", "Evidence log",
           "Every run: ideas considered and why they were kept or rejected, checks, AI usage.")
    runs = sorted((p for p in RUNS_DIR.iterdir() if p.is_dir()), key=lambda p: p.stat().st_mtime,
                  reverse=True) if RUNS_DIR.exists() else []
    st.markdown("#### Run history")
    for rd in runs[:12]:
        u = usage(rd)
        files = [f for f in rd.rglob("*") if f.is_file()]
        if not files:
            continue
        with st.expander(f"{rd.name} · {mtime(rd)}"):
            if u["calls"]:
                st.caption(f"{u['calls']} AI calls · {u['input_tokens']:,} tokens in / "
                           f"{u['output_tokens']:,} out · {u['seconds']} s · cost $0")
            cands = rd / "ideate" / "candidates.json"
            if cands.exists():
                st.dataframe([{"kind": AXES.get(c.get("axis"), c.get("axis")),
                               "kept": "✅" if c.get("accepted") else "❌",
                               "idea": (c.get("idea") or {}).get("title", ""),
                               "why": c.get("reason") or c.get("error", "")}
                              for c in json.loads(cands.read_text())],
                             width="stretch", hide_index=True)
            for gj in sorted((rd / "gates").glob("*.json")) if (rd / "gates").exists() else []:
                st.markdown(f"Checks for **{gj.stem}**")
                check_tiles(json.loads(gj.read_text()))
    if BUNDLE.exists():
        with st.expander(f"Knowledge the AI is given about Click "
                         f"({len(list(BUNDLE.rglob('*.md')))} files)"):
            for axis, title, module, _n, how in EXTENSION_POINTS:
                st.markdown(f"**{title}** (`{module}`): {how}")
