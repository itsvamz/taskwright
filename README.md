# Taskwright

A factory that generates **validated feature-development tasks** for evaluating AI coding agents, in
[Harbor](https://www.harborframework.com/) 0.25 format, from a real repository at a pinned commit.
Innodata AI Hackathon, Track 1. Target repository: [pallets/click](https://github.com/pallets/click)
at tag `8.5.1` (`cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`).

- **Live showcase (static, Vercel):** the `site/` folder. Rebuild with `uv run python scripts/build_site.py`.
- **Technical explanation** (design, models, tools, variation strategy, evidence, manual fixes): [TECHNICAL.md](TECHNICAL.md)
- **Demo video script:** [DEMO.md](DEMO.md) · Original build plan: [PLAN.md](PLAN.md)

## Status

| Piece | State |
|---|---|
| Baseline: base image + stable pass_to_pass list (2,434 tests, 3 runs, 0 flaky) | done |
| Task packager (Harbor 0.25 layout, F2P/P2P lists, reward per brief) | done |
| Golden task `click-duration-type` (hand-written reference): gates G1–G5 and G7 pass, G6 inconclusive; nop **0.0**, oracle **1.0**, 24/24 mutants killed | done |
| Factory as a LangGraph state machine: invent → specify → build → package → prove → calibrate → record | done |
| Ideation with a deterministic novelty guard (local model via Ollama) | working, 7 runs logged in `runs/` |
| Spec writer | working |
| Build agent with a repair loop | runs; the 3B model has not yet built a task that passes every gate (see TECHNICAL.md §8–9) |

## Requirements

- macOS or Linux with a Docker engine: Docker Desktop, or on macOS the lighter
  [Colima](https://github.com/abiosoft/colima) (`brew install colima docker docker-compose docker-buildx`).
  Harbor needs the `compose` and `buildx` plugins.
- [uv](https://docs.astral.sh/uv/) (installs Python 3.12 for you)
- Harbor 0.25: `uv tool install --python 3.12 "harbor==0.25.*"`

With Colima, start the engine with `colima start --cpu 2 --memory 3 --vm-type vz`. Colima only shares
your home folder with containers, so keep this project inside your home folder.

## Run

```bash
uv sync                      # project dependencies
make baseline                # S0: build image, record pass_to_pass (about 1 min)
make knowledge               # S1: compile OKF bundle into knowledge/ and validate it
make golden                  # package the golden fixture through the shared checks
make validate                # G1 lint, G2 nop, G3 oracle on every task in tasks/
make test                    # unit tests (no Docker)

# --- free, local LLM stages (Ollama; no API key) ---
ollama pull qwen2.5-coder:3b   # once, ~1.9 GB (fits an 8 GB Mac's GPU; use :7b on bigger machines)
uv run taskwright doctor       # checks Docker, buildx, Harbor, Ollama + model, baseline, bundle
uv run taskwright ideate       # S2: one novel feature per axis (--axis A-param-type to limit)
uv run taskwright spec <slug>  # S3: write instruction.md for an accepted idea
uv run taskwright build <slug> # S4+S5: implement + test until check_feature passes, then package
uv run taskwright gates tasks/<id>       # G1-G7 on a packaged task
uv run taskwright calibrate tasks/<id>   # S7: difficulty from blind solve rates
uv run taskwright factory 3    # end to end (add --lite on 8 GB machines: G1-G3 only): ideate → spec → build → package → gates → calibrate → report
make ui                        # Streamlit dashboard (http://localhost:8501)
```

The validation matrix uses the brief's exact commands, for example:

```bash
harbor run -p tasks/click-duration-type -a nop    -k 1 -o jobs/nop    --no-delete -y   # 0.0
harbor run -p tasks/click-duration-type -a oracle -k 1 -o jobs/oracle --no-delete -y   # 1.0
```

## Run in Docker (standardized environment)

The image holds uv, Harbor 0.25 and the Docker CLI. Task containers run on the host's Docker
engine, and the model runs in Ollama on the host. Mount the repository at the **same path**
inside the container, so the task containers Harbor starts can find the files:

```bash
docker build -t taskwright .
docker run --rm -it -v /var/run/docker.sock:/var/run/docker.sock \
  -v "$PWD:$PWD" -w "$PWD" --add-host=host.docker.internal:host-gateway \
  taskwright doctor          # then: baseline, validate, factory 5, ...
```

## Deploy the showcase on Vercel

`vercel.json` serves `site/` as static files. There is no build step and no server code.
Import the repository in Vercel, or run `npx vercel --prod`. The pipeline itself needs Docker
and a local model, so it runs on your machine or in the image above, not on Vercel.

## Task package layout

```
tasks/<task-id>/
├── instruction.md            # the only file the evaluated agent sees
├── task.toml                 # [metadata] base_commit = full 40-char hash
├── environment/Dockerfile    # repo at base commit, deps pinned, non-root user, no tests inside
├── solution/{solve.sh, feature.patch}
└── tests/{test.sh, run_tests.py, tw_report.py, test_feature_*.py,
          fail_to_pass.json, pass_to_pass.json, verifier_config.json}
```

Reward, as defined by the brief: any pass_to_pass failure gives 0.0; otherwise the share of
fail_to_pass tests passing. The verifier runs in a separate, network-less container and receives only
the agent's `src/` directory, so edits to tests cannot affect grading.

## Credentials

None needed. All LLM stages run on a free, open-weight model served locally by
[Ollama](https://ollama.com/) (default `qwen2.5-coder:3b`). Nothing leaves your machine and no
API key is ever required. Settings (environment variables): `OLLAMA_MODEL`, `OLLAMA_HOST`,
`OLLAMA_NUM_CTX`, `TASKWRIGHT_SEED`. Every call is logged with token counts to
`runs/<run>/llm_calls.jsonl`.

On an 8 GB machine, Colima (3 GB) and the 3B model (about 2.2 GB) fit together. The 7B model
does not fit on the GPU there and runs about 10 times slower.
