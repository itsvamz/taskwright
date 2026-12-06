<p align="center">
  <img src="site/assets/tasky.svg" width="170" alt="Tasky, the Taskwright mascot">
</p>

<h1 align="center">Taskwright</h1>

<p align="center">
  <b>A factory that makes fresh coding tasks for testing AI, and proves every one is fair.</b><br>
  Team <b>Inowright</b> · Innodata AI Hackathon · Track 1: Coding Task Factory
</p>

<p align="center">
  <a href="https://taskwright-eight.vercel.app"><b>Live site</b></a> ·
  <a href="TECHNICAL.md">Technical explanation</a> ·
  <a href="DEMO.md">Demo script</a> ·
  <a href="tasks/click-duration-type">Sample task</a>
</p>

<p align="center">
  <img alt="Harbor 0.25" src="https://img.shields.io/badge/Harbor-0.25-4f46e5">
  <img alt="LangGraph" src="https://img.shields.io/badge/LangGraph-1.2-7c3aed">
  <img alt="Docker" src="https://img.shields.io/badge/Docker-isolated%20tests-0891b2">
  <img alt="Ollama" src="https://img.shields.io/badge/Ollama-qwen2.5--coder-059669">
  <img alt="Cost" src="https://img.shields.io/badge/API%20cost-%240-10b981">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12-334155">
</p>

---

## Meet Tasky

Tasky is our mascot and the little worker who runs the factory. He reads real code, comes up with
new features, writes the task and its hidden tests, and then checks, seven different ways, that the
task is fair. If a task fails even one check, Tasky throws it out. On the [live site](https://taskwright-eight.vercel.app)
he follows you from page to page and explains what you're looking at.

## The problem

AI coding tools are measured with sets of coding tasks. Once those tasks are public, they end up in
the AI's training data, so the AI may simply remember the answers and the score stops meaning much.
Writing new tasks by hand is slow and expensive.

**Taskwright makes new tasks automatically.** It starts from a real project
([pallets/click](https://github.com/pallets/click), release `8.5.1`), invents features that don't
exist yet, and turns each one into a complete, gradable task package in
[Harbor](https://www.harborframework.com/) 0.25 format.

## How a task is made

The factory is a [LangGraph](https://langchain-ai.github.io/langgraph/) state machine
(`src/taskwright/graph.py`). Each step either succeeds and moves on, or records why it stopped
and moves to the next idea.

```mermaid
flowchart LR
  L[Learn<br/>read Click + its tests] --> I[Invent<br/>AI ideas + novelty check]
  I --> S[Specify<br/>write instruction.md]
  S --> B[Build<br/>code + hidden tests in Docker]
  B -->|errors go back to the AI| B
  B --> P[Package<br/>Harbor task folder]
  P --> V[Prove<br/>7 fairness checks]
  V -->|pass| K[(Kept)]
  V -->|fail| R[Rejected, reason saved]
```

| Step | What happens | Who decides |
|---|---|---|
| **Learn** | Reads the Click project and confirms all 2,434 of its tests pass at the starting commit | code |
| **Invent** | The AI suggests features in 6 different areas of Click. A rule book rejects ideas that are vague, not new, or already in the latest Click | AI suggests, code decides |
| **Specify** | The AI writes `instruction.md`, the only file the AI being tested will ever see | AI |
| **Build** | The AI writes the code and hidden tests. They run in Docker, and any error goes back to the AI to fix | AI + Docker |
| **Package** | Saves everything in the exact Harbor folder layout | code |
| **Prove** | Runs the 7 checks below. One failure and the task is dropped | code |

## The 7 fairness checks

| # | Check | Passes when |
|---|---|---|
| G1 | Correct format | `harbor lint` finds nothing |
| G2 | Doing nothing scores 0 | `harbor run -a nop` gives reward **0.0** |
| G3 | The answer key scores 100% | `harbor run -a oracle` gives reward **1.0** |
| G4 | Same result every time | nop and oracle repeated 3 times, with the tests shuffled and reversed |
| G5 | Catches wrong answers | small bugs planted in the answer key are all caught by the tests |
| G6 | The description is enough | a model tries to solve it from `instruction.md` alone |
| G7 | Passes a reviewer checklist | Harbor's task rubric, judged by the local model |

**Reward** (exactly as the brief defines it): if any of the existing tests breaks, the reward is 0.0.
Otherwise it's the share of hidden feature tests that pass. Grading runs in a separate container
with no internet and receives only the agent's `src/` folder, so editing the tests can't help.

## Results on the sample task

[`tasks/click-duration-type`](tasks/click-duration-type) adds a duration parameter type to Click
(for example `1h30m`).

| | |
|---|---|
| Hidden feature tests | **38** |
| Existing tests that must keep passing | **2,434** |
| nop / oracle reward | **0.0 / 1.0** |
| Planted bugs caught | **24 of 24** |
| Repeat runs | `[0, 1, 0, 1, 0, 1]`, identical every time |
| Reviewer checklist | 10 of 11 pass, 1 waived |

All evidence is in [`runs/`](runs): check results, mutation results, every AI idea with the reason it
was kept or rejected, and a log of every AI call with token counts.

## Quick start

**You need:** macOS or Linux, a Docker engine ([Docker Desktop](https://www.docker.com/products/docker-desktop/),
or [Colima](https://github.com/abiosoft/colima) on macOS), [uv](https://docs.astral.sh/uv/) and
[Ollama](https://ollama.com/).

```bash
git clone https://github.com/itsvamz/taskwright && cd taskwright
uv sync                                            # Python 3.12 + dependencies
uv tool install --python 3.12 "harbor==0.25.*"     # Harbor CLI
ollama pull qwen2.5-coder:7b                       # the AI model (free, runs locally)

uv run taskwright doctor                           # checks Docker, Harbor, Ollama and the model
make baseline                                      # records Click's 2,434 passing tests (~1 min)
make validate                                      # nop 0.0 / oracle 1.0 on every task in tasks/
uv run taskwright factory 5 --lite                 # make 5 new tasks, end to end
```

<details>
<summary><b>Using Colima on macOS</b></summary>

```bash
brew install colima docker docker-compose docker-buildx
colima start --cpu 2 --memory 3 --vm-type vz
```
Colima only shares your home folder with containers, so keep the project inside it.
</details>

### The brief's validation commands

```bash
harbor run -p tasks/click-duration-type -a nop    -k 1 -o jobs/nop    --no-delete -y   # 0.0
harbor run -p tasks/click-duration-type -a oracle -k 1 -o jobs/oracle --no-delete -y   # 1.0
```

### All commands

| Command | What it does |
|---|---|
| `uv run taskwright doctor` | Checks that everything is installed and running |
| `make baseline` | Builds the base image and records the tests that pass at the starting commit |
| `make knowledge` | Builds the knowledge bundle the AI reads (120 files from Click's code, docs and tests) |
| `uv run taskwright ideate` | Invents ideas (`--axis A-param-type` to pick one area) |
| `uv run taskwright spec <idea>` | Writes `instruction.md` for an accepted idea |
| `uv run taskwright build <idea>` | Writes code and tests until they pass, then packages the task |
| `uv run taskwright gates tasks/<id>` | Runs the 7 checks on a task |
| `uv run taskwright calibrate tasks/<id>` | Measures difficulty with blind attempts |
| `uv run taskwright factory N` | All of the above, end to end (`--lite` runs only the required G1–G3 checks) |
| `make validate` | nop and oracle on every task in `tasks/` |
| `make test` | The factory's own 31 unit tests (no Docker needed) |
| `make ui` | Local dashboard at http://localhost:8501 |

## Run in Docker (for judges)

The image contains uv, Harbor 0.25 and the Docker CLI. Tasks run on your machine's Docker engine,
and the AI model runs in Ollama on your machine. Mount the project at the **same path** inside the
container, so the containers Harbor starts can find the files:

```bash
docker build -t taskwright .
docker run --rm -it -v /var/run/docker.sock:/var/run/docker.sock \
  -v "$PWD:$PWD" -w "$PWD" --add-host=host.docker.internal:host-gateway \
  taskwright doctor          # then: baseline, validate, factory 5 --lite
```

## What a task package looks like

```
tasks/<task-id>/
├── instruction.md            # the only file the AI being tested sees
├── task.toml                 # repo, licence, base_commit = full 40-character hash
├── environment/Dockerfile    # Click at the starting commit, pinned, non-root, no tests inside
├── solution/                 # feature.patch + solve.sh (the answer key)
└── tests/                    # hidden feature tests, fail_to_pass.json, pass_to_pass.json, runners
```

## Tech stack

| Part | Tool | Why |
|---|---|---|
| Factory steps | LangGraph, Typer | Clear steps and rules for what happens next |
| AI model | qwen2.5-coder via Ollama | Free, open and runs on a laptop. No API keys |
| AI output | Pydantic JSON schemas | Every AI reply must match a fixed shape, so nothing breaks downstream |
| Task format and grading | Harbor 0.25 | Required by the brief |
| Isolation | Docker | Every test runs in a sealed container |
| Tests | pytest | Click's own test runner |
| Templates | Jinja2 | Task folders are generated the same way every time |
| Showcase | Static site on Vercel, Streamlit locally | Browse tasks, checks and evidence |

No paid services are used. Model settings live in environment variables: `OLLAMA_MODEL`,
`OLLAMA_HOST`, `OLLAMA_NUM_CTX`, `TASKWRIGHT_SEED`.

## Project layout

```
src/taskwright/     the factory: graph.py (LangGraph), cli.py, stages/, gates/, llm/, templates/
tasks/              task packages (Harbor 0.25)
runs/               evidence: ideas, specs, build traces, check results, AI call logs
knowledge/          what the AI reads about Click (120 files)
tests/              the factory's unit tests
site/               the showcase website (static, deployed on Vercel)
scripts/            build_site.py exports the evidence to the website
```

## Deploy the website

`vercel.json` serves `site/` as static files, with no build step. Import the repo at
[vercel.com/new](https://vercel.com/new), or run `npx vercel --prod`. After new runs, update the
site data with `uv run python scripts/build_site.py`.

## Documents

- [TECHNICAL.md](TECHNICAL.md): design decisions, assumptions, models, every tool used, variation strategy, evidence
- [DEMO.md](DEMO.md): the walkthrough video script
- [PLAN.md](PLAN.md): the original build plan

<p align="center">
  <img src="site/assets/tasky.svg" width="60" alt=""><br>
  <sub>Made by team Inowright · Tasky says hi</sub>
</p>
