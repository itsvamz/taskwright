# Taskwright: technical explanation (team Inowright)

Innodata AI Hackathon, Track 1 (Coding Task Factory).
Repository under test: [pallets/click](https://github.com/pallets/click), tag `8.5.1`, commit
`cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`.

## 1. What it does

Taskwright is a pipeline that reads Click at a pinned commit and produces feature-development
task packages in Harbor 0.25 format. Each package contains:

- `instruction.md`: the only file the evaluated agent sees;
- `solution/`: the reference patch;
- `tests/`: the hidden feature tests, `fail_to_pass.json`, `pass_to_pass.json` and the runners;
- `environment/Dockerfile`: the repository at the base commit;
- `task.toml`: the full base commit hash and the licence.

A package is kept only if it passes seven automatic gates.

## 2. Pipeline (LangGraph state machine, `src/taskwright/graph.py`)

| Node | What happens | AI or deterministic |
|---|---|---|
| learn | Checks that the repo knowledge bundle and baseline test list exist | deterministic |
| invent | The model proposes one feature per variation axis. A novelty guard filters the proposals | AI + deterministic guard |
| specify | The model writes `instruction.md` from the accepted idea | AI |
| build | The model writes the code edits and the hidden tests. Docker runs them, and a repair loop (up to 4 rounds) feeds the errors back | AI + Docker |
| package | Renders the Harbor task folder from templates | deterministic |
| prove | Runs gates G1–G7 (below) | mostly deterministic |
| calibrate | Blind attempts by local models measure the task's difficulty | AI |
| record | Logs the outcome and moves to the next idea | deterministic |

Conditional edges send any failed step or rejected task to `record` and then on to the next idea.
Nothing is fixed by hand inside the loop.

## 3. Validation gates

| Gate | Check | Pass if |
|---|---|---|
| G1 | `harbor lint`, all rules | 0 findings |
| G2 | `harbor run -a nop -k 1 ...` | reward 0.0 |
| G3 | `harbor run -a oracle -k 1 ...` | reward 1.0 |
| G4 | nop and oracle each run 3 times, with the test order shuffled | identical rewards every time |
| G5 | Mutation testing of the reference solution (line mutants, plus model-written wrong implementations) | every runnable mutant is killed |
| G6 | A blind solver that sees only `instruction.md` | the spec is solvable. If the solver cannot produce working code, the result is *inconclusive* and does not count as a failure |
| G7 | Harbor's default task rubric, judged by the local model | each criterion passes or is waived with a reason |

Reward follows the brief exactly: any `pass_to_pass` failure gives 0.0; otherwise the reward is the share of `fail_to_pass` tests that pass. The verifier runs in a separate container with no network. It receives only the agent's `src/`, so the agent cannot change the tests that grade it.

## 4. Variation strategy

Ideas are drawn from six Click extension points, so the tasks differ in behaviour and not only in names:

- A: new parameter type (`types.py`)
- B: cross-parameter validation rule (`core.py`)
- C: help output rendering (`formatting.py`)
- D: defaults, environment variables and config precedence (`core.py`)
- E: interactive input and terminal UI (`termui.py`)
- F: shell completion and introspection (`shell_completion.py`)

The novelty guard is deterministic, using git and string checks only. It rejects an idea if:

- it is vague, for example a slug that names the axis rather than the capability;
- it adds no new public name to Click;
- any name it adds already exists on upstream `main`;
- it overlaps an idea that was already accepted or an existing task.

Every verdict and its reason is saved to `runs/<run>/ideate/candidates.json`.

## 5. Model choices

| Use | Model | Why |
|---|---|---|
| All AI steps (default) | `qwen2.5-coder:3b` via Ollama, Q4_K_M, 1.9 GB | Open-weight and runs on an 8 GB laptop GPU. No API key or cost, and nothing leaves the machine |
| Larger option | `qwen2.5-coder:7b` (Apache-2.0), set with `OLLAMA_MODEL` | Better at code. Needs about 16 GB of RAM |

All model output is JSON-schema constrained: Pydantic schemas become Ollama's `format` argument. Length caps in the schema stop small models from looping. Every call is logged with its token counts to `runs/<run>/llm_calls.jsonl`.

## 6. Tools and components declared

| Component | Version | Role |
|---|---|---|
| Harbor | 0.25.x | Task format, lint, nop/oracle runs |
| Docker (Colima on macOS) | any recent | Builds the task environments and runs every test |
| pytest | Click's own runner | Feature and regression tests |
| Ollama | latest | Local model server |
| qwen2.5-coder | 3b (7b optional) | The only model used |
| LangGraph | 1.2.x | Factory orchestration |
| Pydantic, Jinja2, Typer, Rich, httpx | see `uv.lock` | Schemas, templates, CLI |
| Streamlit | 1.4x+ | Local dashboard (`make ui`) |
| uv | latest | Python environment |
| Vercel | static hosting | Read-only showcase (`site/`) |

No paid APIs were used. Claude Code was used as a coding assistant while developing the pipeline. It is not part of the pipeline, and the pipeline does not call it.

## 7. Assumptions

- Click 8.5.1 builds and its 2,434 baseline tests pass. This was checked 3 times with 0 flaky tests, and the list is stored as the `pass_to_pass` set.
- A feature counts as "not upstream" if none of its new public names appear on Click's upstream `main`.
- The grading runs need no network or credentials.

## 8. Validation evidence

The evidence lives in `runs/`.

**Golden task** (`tasks/click-duration-type`): 38 hidden feature tests, and 2,434 existing tests that must keep passing.

| Gate | Result |
|---|---|
| G1 | 0 lint findings |
| G2 (nop) | 0.0 |
| G3 (oracle) | 1.0 |
| G4 | rewards `[0,1,0,1,0,1]` |
| G5 | 24/24 mutants killed; 3/3 wrong implementations rejected |
| G6 | inconclusive (the blind solver produced no runnable code; this is not counted as a failure) |
| G7 | 10 of 11 criteria pass, plus 1 waiver |

The gate results are in `runs/gate-click-duration-type/gates/click-duration-type.json`. A separate anti-cheat check showed that an agent which rewrites the tests still scores 0.0.

**Ideation:** 7 runs logged, every idea saved with its verdict and reason.

**Hardening:** pytest start-up errors are fed back to the model; test files are tidied before they run; tests the reference implementation fails are pruned (at least 5 must remain, and every kept test must still fail before the feature and pass after it). `--lite` runs only the required G1–G3 checks.

## 9. Run notes

Failure cases, manual fixes and hardware notes: [docs/NOTES.md](docs/NOTES.md).

## 10. Reproducing

See `README.md`. In short:

```bash
uv sync
uv tool install "harbor==0.25.*"
make baseline
make validate
```

or run everything in a container with `docker build -t taskwright . && docker run ...`, as described in the README.
