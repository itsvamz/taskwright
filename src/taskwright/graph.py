"""The task factory as a LangGraph state machine.

    learn -> invent -> specify -> build -> package -> prove -> calibrate -> record
                         ^          |                   |                      |
                         +----------+-------------------+----------------------+
                     (next idea when a step fails, a gate rejects, or a task is done)

Each node wraps one pipeline stage; conditional edges decide what happens on failure. The
build node has its own propose -> test -> repair loop inside (see stages/build.py). The same
compiled graph is drawn in the dashboard, so the diagram is the code.
"""

from __future__ import annotations

import operator
from pathlib import Path
from typing import Annotated, Any, Callable, TypedDict

from langgraph.graph import END, START, StateGraph


class FactoryState(TypedDict, total=False):
    run_dir: Path
    axes: list[str] | None
    want: int                        # how many tasks to produce
    calibrate_k: int
    queue: list[Any]                 # accepted ideas still to try
    idea: Any                        # idea being worked on
    draft: Any                       # TaskDraft as it grows
    task_dir: Path | None
    gates: dict
    error: str
    produced: Annotated[list[dict], operator.add]   # one row per finished or rejected idea


NODE_INFO = {
    "learn": "Check the repo summary (knowledge bundle) and baseline tests exist",
    "invent": "Local LLM proposes features; deterministic novelty guard filters them",
    "specify": "LLM writes instruction.md from the idea",
    "build": "LLM writes code + hidden tests; Docker runs them; repair loop until they pass",
    "package": "Render the Harbor task folder (Dockerfile, tests, solution, task.toml)",
    "prove": "Seven fairness gates in Docker + Harbor",
    "calibrate": "Blind attempts by local models measure difficulty",
    "record": "Save the outcome; move on to the next idea",
}


def build_graph(client: Any = None, log: Callable[[str], None] = print, lite: bool = False):
    """Compile the factory graph. Stage modules are imported lazily so drawing is cheap."""

    def learn(s: FactoryState) -> dict:
        from .config import CACHE_DIR, CLICK, KNOWLEDGE_DIR
        bundle = KNOWLEDGE_DIR / f"{CLICK.slug}-{CLICK.ref}"
        p2p = CACHE_DIR / "baseline" / CLICK.slug / CLICK.ref / "pass_to_pass.json"
        missing = [n for n, p in (("knowledge bundle", bundle), ("baseline", p2p)) if not p.exists()]
        if missing:
            raise RuntimeError(f"missing {', '.join(missing)}: run `taskwright knowledge` / "
                               "`taskwright baseline` first")
        return {}

    def invent(s: FactoryState) -> dict:
        from .config import CLICK, KNOWLEDGE_DIR
        from .stages.ideate import ideate
        ideas = ideate(CLICK, KNOWLEDGE_DIR / f"{CLICK.slug}-{CLICK.ref}", s["run_dir"], client,
                       axes=s.get("axes"))
        log(f"invent: {len(ideas)} ideas accepted")
        return {"queue": ideas}

    def specify(s: FactoryState) -> dict:
        from .config import CLICK, KNOWLEDGE_DIR
        from .stages.spec import spec
        idea, rest = s["queue"][0], s["queue"][1:]
        base = {"idea": idea, "queue": rest, "error": "", "task_dir": None, "gates": {}}
        try:
            draft = spec(CLICK, idea, KNOWLEDGE_DIR / f"{CLICK.slug}-{CLICK.ref}", s["run_dir"],
                         client)
            log(f"specify: {draft.task_id}")
            return {**base, "draft": draft}
        except Exception as exc:  # noqa: BLE001 - recorded, next idea
            return {**base, "error": f"spec: {exc}"[:300]}

    def build(s: FactoryState) -> dict:
        from .config import CLICK
        from .stages.build import build as run_build
        try:
            draft = run_build(CLICK, s["draft"], s["run_dir"], client,
                              s["idea"].files_likely_touched)
            log(f"build: passed with {len(draft.fail_to_pass)} hidden tests")
            return {"draft": draft}
        except Exception as exc:  # noqa: BLE001
            return {"error": f"build: {exc}"[:300]}

    def package(s: FactoryState) -> dict:
        from .config import CLICK, TASKS_DIR
        from .package import render_task
        from .stages.baseline import load_pass_to_pass
        draft = s["draft"].model_copy(update={"pass_to_pass": load_pass_to_pass(CLICK)})
        task_dir = render_task(draft, CLICK, TASKS_DIR)
        log(f"package: {task_dir}")
        return {"draft": draft, "task_dir": task_dir}

    def prove(s: FactoryState) -> dict:
        from .config import CLICK
        from .pipeline import BASIC, run_gates
        gates = run_gates(CLICK, s["task_dir"], s["draft"], s["run_dir"], client,
                          only=set(BASIC) if lite else None,
                          on_gate=lambda g: log(f"prove: {g}"))
        return {"gates": gates}

    def calibrate(s: FactoryState) -> dict:
        from .config import CLICK
        from .stages.calibrate import calibrate as run_calibrate
        label = run_calibrate(CLICK, s["task_dir"], s["run_dir"], k=s["calibrate_k"]).label
        return {"gates": {**s["gates"], "difficulty": label}}

    def record(s: FactoryState) -> dict:
        gates = {k: v for k, v in s.get("gates", {}).items() if k != "difficulty"}
        row = {"task_id": getattr(s.get("draft"), "task_id", getattr(s["idea"], "slug", "?")),
               "axis": getattr(s["idea"], "axis", ""),
               "difficulty": s.get("gates", {}).get("difficulty", "unmeasured"),
               "gates": gates,
               "accepted": bool(gates) and all(r.get("passed") is True for r in gates.values())}
        if s.get("error"):
            row["stopped"] = s["error"]
        log(f"record: {row['task_id']} -> {'kept' if row['accepted'] else 'rejected'}")
        return {"produced": [row]}

    def after_invent(s: FactoryState) -> str:
        return "specify" if s.get("queue") else END

    def ok_or_record(nxt: str) -> Callable[[FactoryState], str]:
        return lambda s: "record" if s.get("error") else nxt

    def after_prove(s: FactoryState) -> str:
        passed = all(r.get("passed") is True for r in s["gates"].values())
        return "calibrate" if passed and s.get("calibrate_k") else "record"

    def after_record(s: FactoryState) -> str:
        kept = sum(1 for r in s.get("produced", []) if r.get("accepted"))
        return "specify" if s.get("queue") and kept < s.get("want", 1) else END

    g = StateGraph(FactoryState)
    for name, fn in [("learn", learn), ("invent", invent), ("specify", specify),
                     ("build", build), ("package", package), ("prove", prove),
                     ("calibrate", calibrate), ("record", record)]:
        g.add_node(name, fn)
    g.add_edge(START, "learn")
    g.add_edge("learn", "invent")
    g.add_conditional_edges("invent", after_invent, ["specify", END])
    g.add_conditional_edges("specify", ok_or_record("build"), ["build", "record"])
    g.add_conditional_edges("build", ok_or_record("package"), ["package", "record"])
    g.add_edge("package", "prove")
    g.add_conditional_edges("prove", after_prove, ["calibrate", "record"])
    g.add_edge("calibrate", "record")
    g.add_conditional_edges("record", after_record, ["specify", END])
    return g.compile()


def graph_dot() -> str:
    """Graphviz DOT of the compiled graph (nodes and edges read from LangGraph itself)."""
    gr = build_graph().get_graph()
    colours = {"prove": "#dcfce7", "build": "#fae8ff", "invent": "#e0e7ff"}
    lines = ['digraph G { rankdir=LR; bgcolor="transparent"; nodesep=0.35; ranksep=0.45;',
             'node [shape=box style="rounded,filled" fontname="Helvetica" fontsize=11 '
             'color="#6366f1" fillcolor="#eef2ff" margin="0.18,0.08"];',
             'edge [color="#94a3b8" fontname="Helvetica" fontsize=9 fontcolor="#64748b"];']
    for nid in gr.nodes:
        if nid in ("__start__", "__end__"):
            label = "start" if nid == "__start__" else "done"
            lines.append(f'"{nid}" [label="{label}" shape=circle fillcolor="#0f172a" '
                         'fontcolor="white" color="#0f172a" fontsize=9 width=0.5];')
        else:
            lines.append(f'"{nid}" [label="{nid}" fillcolor="{colours.get(nid, "#eef2ff")}" '
                         f'tooltip="{NODE_INFO.get(nid, "")}"];')
    labels = {("specify", "record"): "spec failed", ("build", "record"): "build failed",
              ("prove", "record"): "rejected", ("record", "specify"): "next idea",
              ("invent", "__end__"): "no ideas", ("prove", "calibrate"): "all 7 pass"}
    for e in gr.edges:
        style = ' style="dashed"' if e.conditional else ""
        lab = labels.get((e.source, e.target), "")
        lab = f' label=" {lab}"' if lab else ""
        lines.append(f'"{e.source}" -> "{e.target}" [{style.strip()}{lab}];'.replace("[ ", "["))
    lines.append('"build" -> "build" [label=" repair loop" style="dashed" color="#c026d3"];')
    lines.append("}")
    return "\n".join(lines)


def run_factory(run_dir: Path, client: Any, want: int = 1, axes: list[str] | None = None,
                calibrate_k: int = 2, log: Callable[[str], None] = print,
                lite: bool = False) -> list[dict]:
    """lite: only the brief's required checks (G1 lint, G2 nop, G3 oracle), no calibration;
    for small machines. G4-G7 can be run later with `taskwright gates`."""
    graph = build_graph(client, log, lite)
    final = graph.invoke({"run_dir": run_dir, "axes": axes, "want": want,
                          "calibrate_k": 0 if lite else calibrate_k, "produced": []},
                         {"recursion_limit": 200})
    return final.get("produced", [])
