# Taskwright — Build Plan

**Innodata AI Hackathon · Track 1: Coding Task Factory**
Plan date: 4 Dec 2026. Finalist presentations: 20 Dec 2026.

> A pipeline that reads a real repository at a pinned commit and produces validated feature-development
> task packages in Harbor format, for evaluating AI coding agents. It ships proof with every task:
> nop = 0.0, oracle = 1.0, mutation kill rate, blind-solve result, and measured difficulty.

Every version, commit hash, file name and command in this document was checked on 4 Dec 2026.
Section 3 lists each fact and how it was checked. Anything not yet confirmed is marked **[VERIFY]**.

---

## 1. What we are building, in one picture

```
            ┌──────────────── Taskwright factory (Python 3.12, one command) ────────────────┐
 click @    │                                                                                │
 8.5.1  ──► │ S0 Baseline ─► S1 Knowledge ─► S2 Ideate ─► S3 Spec ─► S4 Build ─► S5 Package │
 (cf19179)  │  (Docker,      (AST + docs →   (axes +      (instr.md)  (agent loop  (Harbor   │
            │   P2P list)     OKF bundle)     novelty)                 in Docker)   format)  │
            │                                                                   │            │
            │      ┌────────────────────────── S6 Validation gates ◄────────────┘            │
            │      │ G1 harbor lint · G2 nop=0.0 · G3 oracle=1.0 · G4 flake ×3                │
            │      │ G5 mutation kill (line mutants + LLM wrong-implementations)             │
            │      │ G6 blind solve (sees only instruction.md) · G7 Harbor rubric (local)    │
            │      └──► fail → regenerate (auto, never hand-fixed)    pass ──► S7 Calibrate   │
            │                                                   (k blind attempts per local │
            │                                                    Ollama model → mean reward)│
            │                                                              │                 │
            │                                   S8 Evidence report + OKF task catalog ◄──────┘
            └────────────────────────────────────────────────────────────────────────────────┘
 Output: tasks/<id>/{instruction.md, task.toml, environment/, solution/, tests/} + reports/
```

---

## 2. Key decisions and why

| Decision | Choice | Why |
|---|---|---|
| Track | **Track 1 (Coding Task Factory)** | Grading is objective (nop/oracle matrix), so we can prove we meet the bar before submitting. Benchmark-task generation is what Innodata sells (AI training data and model evaluation), so this is the "actually usable" option. |
| Repository | **pallets/click** | Pure Python with pytest. The full suite runs in about 5 s (measured), so every validation loop is cheap. Clear extension points (`ParamType`, `Option`, `HelpFormatter`, `termui`, decorators). zod needs pnpm + a build step; jsoncpp needs C++ compile cycles. |
| Starting commit | **Tag `8.5.1` → `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`** (5 Nov 2026) | Latest release tag, which the brief calls ideal. The suite passes: 2433 passed, 25 skipped, 1 xfailed (measured, §3). |
| Task interface | **Harbor `0.25.0`** (`pip install "harbor==0.25.*"` resolves to 0.25.0; the 0.25.1 builds are dev pre-releases) | Required by the brief. We read the 0.25.0 source directly (task-config schema, linter, verifier) rather than the online docs, which describe 0.28. |
| Pipeline language | **Python 3.12** | Harbor 0.25 needs Python ≥ 3.12. Same language as click, so one toolchain. |
| LLM provider | **Ollama, local model (qwen2.5-coder:7b)** | Free, runs entirely on this machine, no API key, nothing leaves the machine. |
| Agent harness for building | **Taskwright's own propose → verify → repair loop** on Ollama | The model returns schema-constrained search/replace edits plus tests; the harness applies them in a sandboxed scratch copy of the base commit and runs the tests in the task's Docker image. No Agent SDK, no API key. |
| Knowledge layer | **Open Knowledge Format (OKF) v0.3** | A new open standard (first published June 2026) for agent-ready knowledge: plain Markdown files with front matter, one concept per file, cross-linked. We compile click's API, extension points, tests and design docs into an OKF bundle that grounds every agent. That cuts hallucinated APIs and makes the strategy portable to other repos. Details in §8. |
| Verification design | **Separate verifier container. Only `/app/src` is carried over from the agent.** | This is Harbor 0.25's own recommended setup (the linter flags shared verifiers). An agent cannot pass by editing tests, because its test edits never reach the verifier. |
| Track 2 / Innodata HF datasets | **Not used** | Innodata's public Hugging Face datasets (`innodatalabs`) are LLM safety and red-teaming text. They don't apply to click feature tasks, and forcing them in would look contrived to judges. We use Innodata's evaluation framing in the pitch instead. |

---

## 3. Facts ledger (what is real, and how we checked it)

| Fact | Value | How checked |
|---|---|---|
| click latest release | `8.5.1`, commit `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`, 2026-11-05 | `git ls-remote --tags`, `git log -1` |
| click baseline suite at 8.5.1 | **2433 passed, 25 skipped, 1 xfailed, ~5 s** | Ran locally: `pip install -e . pytest` then `pytest -p no:randomly` (local Python 3.15.2) |
| click pytest config | `addopts = "-m 'not stress'"` (31,000 stress tests deselected by default); `filterwarnings = ["error"]` | `pyproject.toml` |
| click Python support | `requires-python >= 3.10` at 8.5.1 (main has since dropped 3.10) | `pyproject.toml`, `git log 8.5.1..main` |
| click license | BSD-3-Clause | `pyproject.toml`, `LICENSE.txt` |
| click test dependency group | `tests = ["pytest"]` (dev groups add pytest-randomly and pytest-xdist) | `pyproject.toml [dependency-groups]` |
| Upstream work after 8.5.1 (must not duplicate) | 28 commits on main, including `CliRunner.invoke(context_settings=...)`, `Parameter.spec`, deprecations for non-identifier parameter names, `^D`/`^Z` echo in CliRunner, no line breaks inside hyphenated words in help, an "open file object" fix, a Click UI scope doc | `git log 8.5.1..main` |
| Harbor 0.25.x on PyPI | `0.25.0` (2026-10-25); `0.25.1.devYYYYMMDD` pre-releases; latest overall 0.28.0; needs Python ≥ 3.12 | PyPI JSON API |
| Harbor 0.25 task config | `schema_version = "1.4"`; sections `[task]` (name, description, authors, keywords), free-form `[metadata]`, `[agent]` (timeout_sec, user), `[verifier]` (timeout_sec, env, user, environment_mode, network_mode), `[environment]` (build_timeout_sec, docker_image, cpus, memory_mb, allow_internet, ...), top-level `artifacts` | Read `harbor/models/task/config.py` in the 0.25.0 wheel |
| Harbor network modes | `no-network`, `public`, `allowlist` | `NetworkMode` enum, same file |
| Harbor separate verifier | `environment_mode = "separate"` with no `[verifier.environment]` uses "a fresh copy of the top-level [environment]". Artifacts reappear in the verifier at their original source path. | Field docs plus `trial/artifact_handler.py` |
| Harbor paths | tests at `/tests`, solution at `/solution`, reward at `/logs/verifier/reward.txt` or `reward.json` (if both exist, **reward.json wins**) | `models/trial/paths.py`, `verifier/verifier.py`, docs |
| Harbor 0.25 CLI | `run`, `lint`, `check`, `analyze`, `init`, `exec`, `view`, `task ...`; `--delete/--no-delete` | `harbor/cli/main.py`, `cli/jobs.py` |
| Default `harbor lint` rules | invalid-task-config, unknown-config-field, invalid-task-files, shared-verifier, artifact-log-overlap, compose-*, unpinned-python-dependency, verifier-runtime-install, verifier-network-download, agent-image-test-leak (plus optional root-agent, unpinned-image, overlapping-artifacts) | `harbor/lint/models.py` |
| `harbor check` default rubric (LLM quality review) | behavior_in_task_description, behavior_in_tests, informative_test_structure, anti_cheating_measures, structured_data_schema, pinned_dependencies, typos, tests_or_solution_in_image, test_deps_in_image, hardcoded_solution, file_reference_mentioned | `harbor/cli/quality_checker/default-rubric.toml` |
| Built-in agents | `nop`, `oracle`, `claude-code`, `codex`, `terminus-2`, `openhands`, `gemini-cli`, ... | Harbor docs plus `agents/factory.py` |
| OKF | v0.3 at `github.com/open-knowledge-format/open-knowledge-format` (Apache-2.0). The `GoogleCloudPlatform/open-knowledge-format` repo (v0.2) is deprecated. Only required front-matter key: `type`. | Read the repo README and SPEC.md |
| Claude models (API) | `claude-opus-5-5` $4/$20 per MTok · `claude-sonnet-5-5` $2/$10 · `claude-haiku-5-5` $0.10/$0.50 | Claude API reference (cached 2026-11-03) |
| Package versions (PyPI, today) | claude-agent-sdk 0.2.189 · anthropic 2.17.0 · mutmut 3.10.0 · pytest 9.2.0 · hypothesis 6.170.28 · docker 7.2.0 · typer 0.29.3 · pydantic 2.14.4 · jinja2 3.1.6 · rich 15.0.0 | PyPI JSON API |
| This Mac | **Docker not installed**, uv not installed, Python 3.15.2 only, Claude Code CLI installed | `which`, `docker info` |

---

## 4. How we win each judging criterion

| Judging criterion | What judges look for | What we do |
|---|---|---|
| **Implementation & repeatability** (judges re-run it in Docker; automation counts for more than hand fixes) | One command, deterministic, no hand-editing | `make factory N=5`. Every LLM call has its prompt, model, effort and seed recorded in a run manifest. All task files come from templates. **Zero hand-edited tasks:** a failing gate triggers automatic regeneration. Cached stage outputs let judges re-validate tasks without spending API credit. |
| **Validity & validation evidence** (validation matrix, test integrity) | nop = 0.0, oracle = 1.0, tests that catch broken code | Seven gates per task (§7). Raw Harbor job directories kept. A mutation kill-rate table. Flake reruns. Clean `harbor lint`. A failure-case log showing what the pipeline rejected and why. |
| **Task quality & novelty** (realistic features, clear requirements, real variation) | Features a maintainer would plausibly merge; specs a solver can follow; 5 tasks that truly differ | Ideas grounded in click's own design docs and extension points (via OKF). A novelty guard checks the codebase and upstream main. Each of the 5 tasks comes from a different **variation axis**, and we measure the difference (files touched, test overlap, behaviour type). A blind solver checks spec clarity. Real agents measure difficulty. |

---

## 5. Pipeline stages in detail

### S0 — Baseline (deterministic, no LLM)
1. Build `taskwright/click-base:8.5.1` from the generated `environment/Dockerfile` (§6.3).
2. Run the full suite in the container **3 times** with junit XML output (`pytest -p no:randomly --junitxml=...`), then once more with random ordering.
3. **pass_to_pass (P2P)** = test IDs that passed in all runs. Skipped, xfailed and flaky tests are excluded. Expect about 2,433.
4. Record the image digest, pytest version and test count in `runs/<run-id>/baseline.json`.

### S1 — Knowledge compiler → OKF bundle (deterministic, no LLM)
- Parse `src/click/*.py` with `ast`: public classes and functions, signatures, docstrings, extension hooks (`ParamType.convert`, `Parameter.handle_parse_result`, `Command.format_options`, `HelpFormatter.section`, `termui.prompt`, ...), with file:line links pinned to the base commit.
- Map tests to code: which test modules exercise which symbols (from imports and names, refined with `coverage` contexts).
- Pull in click's own docs: `docs/design-opinions.md`, `docs/extending-click.md`, `docs/parameter-types.md`, `docs/options.md`, `docs/prompts.md`, `docs/testing.md`, plus the upstream "Click UI scope" doc on main. These hold the maintainers' stated design direction, which keeps generated features realistic.
- Record repo conventions as concepts: "warnings are errors in tests", "Python ≥ 3.10 support (no `tomllib` at 3.10)", "type hints required (`py.typed`)", "CHANGES entry style".
- Output: `knowledge/click-8.5.1/` (OKF bundle, §8). It is the stable, cacheable prefix for every LLM call.

### S2 — Feature ideation + novelty guard (LLM)
- **Variation axes.** We force diversity across these instead of hoping for it:

| Axis | click extension point | Kind of behaviour |
|---|---|---|
| A. New parameter type | `types.py` (`ParamType.convert`, `shell_complete`, `to_info_dict`) | Parsing and normalisation |
| B. Cross-parameter rule | `core.py` (`Command.parse_args`, `Parameter.handle_parse_result`) | Validation and constraints |
| C. Help rendering | `formatting.py` (`HelpFormatter.section`, `write_dl`), `Command.format_options` | Output formatting |
| D. Defaults and config | `Context.default_map`, `decorators.py` | Precedence and sources |
| E. Interactive I/O | `termui.py` (`prompt`, `confirm`) | User interaction and state |
| F. Shell completion / introspection | `shell_completion.py`, `to_info_dict` | Machine-readable behaviour |

- The local model (Ollama structured outputs: the JSON Schema constrains decoding) proposes one candidate per axis, grounded in an axis-specific excerpt of the OKF bundle (~2.5k characters, not the whole 21k digest). Each candidate has: motivation, public API, behaviour rules, edge cases, files likely touched, and a difficulty estimate.
- **Novelty guard** (deterministic, so every rejection is explainable; implemented in `stages/ideate.py`):
  1. Specificity: at least 3 concrete rules, 2 edge cases, example values, real signatures.
  2. New-name check: the public names the idea adds must not exist at the base commit (`git grep -w`). An idea adding no new name is rejected.
  3. Upstream check: the same names must not exist on upstream `main`.
  4. Duplicate check: slug and defined names must not collide with existing tasks or golden fixtures.
  5. Concept check: the idea's key concept word (from its slug) must not already appear in the axis module (catches renamed re-implementations, e.g. "EnumParamType" when `Choice` already takes enums).
  6. Scope and security: files under `src/click/` only; no network, credentials, subprocesses or deletion.
- A rejected candidate is retried (up to 4 attempts) with the rejection reason in the prompt. All candidates and verdicts are saved to `runs/<run>/ideate/candidates.json`.
- Not yet implemented: GitHub issue search as a demand signal, and an LLM realism judge.

### S3 — Spec writer → `instruction.md` (LLM)
- Template sections: *Background → Required behaviour (numbered rules) → Public API (exact names and signatures) → Examples (CLI invocations with expected output) → Edge cases and errors (exact messages where tests assert them) → Out of scope.*
- Rule: **every behaviour a test asserts must appear in the spec.** That includes names, error text and precedence. Gate G6 enforces it.
- Rule: no hints about implementation location, no test code, no solution code.

### S4 — Build loop (local model, sandboxed; `stages/build.py`)
- Designed for small local models: each round the model sees the spec plus the relevant source (small files whole; big files as an outline plus their last lines; one in-repo example class) and returns one schema-constrained `BuildAttempt`: search/replace edits and a pytest module.
- The harness applies the edits to a **fresh scratch copy of the base commit** (each round starts clean), confined to `src/click/` (no `..`, absolute paths or symlinks), syntax-checks them, runs the feature tests **inside the task Docker image**, and feeds pytest's output back for the next round.
- The agent writes **(a)** the implementation in `src/click/` and **(b)** new tests in `tests/test_feature_<id>.py`. It loops until:
  - the new tests **fail on the base commit** (checked by stashing the source changes),
  - the new tests **pass with the patch**,
  - every P2P test still passes,
  - no new warnings appear (click treats warnings as errors).
- Output: `solution/feature.patch` (only `src/` paths, enforced) and `tests/test_feature_<id>.py`. F2P = the new test IDs.
- Acceptance uses the same `check_feature` the packager uses. Hard cap: 4 rounds; then the candidate is dropped and the next one is tried. Every round is logged to `runs/<run>/build/<task>/trace.jsonl`.

### S5 — Packager (deterministic)
Renders the Harbor task folder from Jinja templates (§6), writes `fail_to_pass.json` and `pass_to_pass.json`, and stamps `task.toml` metadata.

### S6 — Validation gates → §7

### S7 — Difficulty calibration (local solvers; `stages/calibrate.py`)
- Each solver (any pulled Ollama model, e.g. qwen2.5-coder:3b and :7b) makes k blind attempts with different seeds, seeing only `instruction.md` and the repo source. Each is graded with the hidden tests using the brief's reward formula.
- Label from the best mean reward: ≥ 0.8 easy, ≥ 0.4 medium, else hard. Written into `task.toml [metadata] difficulty`.
- Possible later step (unverified): Harbor's own OSS agents (`terminus-2`, `aider`, `opencode`) pointed at Ollama's OpenAI-compatible endpoint with `harbor run --base-url`.

### S8 — Evidence report + task catalog
- A static HTML dashboard per run (`reports/<run-id>/index.html`): each task's gates, reward values, mutation table, blind-solve diff, calibration chart, cost and timing. Links to raw Harbor job directories (`harbor view` also works on them).
- The OKF **task catalog** bundle (`catalog/`): one concept per task, browsable as a graph.
- Export to SWE-bench JSONL (instance_id, repo, base_commit, patch, test_patch, problem_statement, FAIL_TO_PASS, PASS_TO_PASS), so tasks also plug into SWE-bench-style tools.

---

## 6. Task package specification (Harbor 0.25, aligned with the brief)

### 6.1 Layout
```
tasks/click-duration-type/
├── instruction.md              # the only file the evaluated agent sees
├── task.toml
├── environment/
│   └── Dockerfile              # click @ cf19179…, deps pinned, non-root user
├── solution/
│   ├── solve.sh                # git apply /solution/feature.patch
│   └── feature.patch           # touches only src/click/**
└── tests/
    ├── test.sh                 # entrypoint → python3 /tests/run_tests.py
    ├── run_tests.py            # runs F2P + P2P, computes reward
    ├── test_feature_duration.py
    ├── fail_to_pass.json       # new feature test IDs
    └── pass_to_pass.json       # existing regression test IDs (~2,433)
```

### 6.2 `task.toml`
```toml
schema_version = "1.4"
artifacts = ["/app/src"]                # top-level key: only the agent's source reaches the verifier

[task]
name = "taskwright/click-duration-type"
description = "Add a Duration parameter type that parses '1h30m'-style values into datetime.timedelta."
keywords = ["click", "python", "feature", "param-type"]

[metadata]
repo = "https://github.com/pallets/click"
base_commit = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"   # full 40-char hash (brief requirement)
base_ref = "8.5.1"
license = "BSD-3-Clause"
task_kind = "feature"
variation_axis = "A-param-type"
difficulty_measured = "medium"          # filled in by S7
generator = "taskwright 0.1.0"
run_id = "2026-12-10T14-02-11Z"

[agent]
timeout_sec = 1800.0
user = "agent"                          # non-root (lint: root-agent)

[verifier]
timeout_sec = 600.0
environment_mode = "separate"           # lint: shared-verifier
network_mode = "no-network"             # brief: no network in tests

[environment]
build_timeout_sec = 900.0
cpus = 2
memory_mb = 4096
```
`base_commit` goes under `[metadata]` because unknown top-level keys fail `harbor lint` (unknown-config-field). **[VERIFY with organizers]** that `[metadata].base_commit` satisfies "under base_commit". `artifacts` must stay above the first table header; written lower down, TOML would read it as part of `[environment]`.

### 6.3 `environment/Dockerfile`
```dockerfile
FROM python:3.12-slim-bookworm@sha256:<digest pinned by S0>   # lint: unpinned-image
RUN apt-get update && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*
RUN useradd -m -u 1000 agent
WORKDIR /app
RUN git clone --quiet --branch 8.5.1 --depth 1 https://github.com/pallets/click.git . \
    && test "$(git rev-parse HEAD)" = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
RUN pip install --no-cache-dir -e . "pytest==9.2.0"          # pinned; nothing installed at verify time
RUN chown -R agent:agent /app
```
- Tests are **never** copied into the image (lint: agent-image-test-leak). Harbor uploads `tests/` to `/tests` only for the verifier.
- Test dependencies are baked in (lint: verifier-runtime-install, verifier-network-download).

### 6.4 Verifier logic (`run_tests.py`)
1. Copy `/tests/test_feature_*.py` into `/app/tests/`. The regression tests are the image's pristine copies; any edits the agent made to tests were never collected.
2. Run the **F2P** file: `pytest -p no:randomly --junitxml=f2p.xml /app/tests/test_feature_<id>.py`. An import error counts as all F2P failing.
3. Run the **full suite** separately: `pytest -p no:randomly --junitxml=full.xml`. Check every ID in `pass_to_pass.json` passed. Running it separately means a broken feature file can't hide regressions.
4. Reward, exactly as the brief defines it:
   - any P2P failure → `0.0`
   - otherwise → `passed_F2P / total_F2P` (so all passing gives `1.0`)
5. Write the value to `/logs/verifier/reward.txt`. Write the breakdown to `/logs/verifier/report.json`. **Never** name it `reward.json`, because Harbor would read that instead of `reward.txt`.

### 6.5 Expected matrix (the brief's commands)
```bash
harbor run -p tasks/<id> -a nop    -k 1 -o out/nop    --no-delete -y   # expect 0.0
harbor run -p tasks/<id> -a oracle -k 1 -o out/oracle --no-delete -y   # expect 1.0
```

---

## 7. Validation gates (all must pass; any failure triggers automatic regeneration)

| Gate | What it checks | Pass criterion | Tool |
|---|---|---|---|
| **G1 Static** | Task files and config are valid and secure | 0 findings on default rules plus `unpinned-image` and `root-agent` | `harbor lint` |
| **G2 Baseline** | The feature is truly missing at the base commit | nop reward **= 0.0**, every P2P passes | `harbor run -a nop` |
| **G3 Oracle** | The reference solution works without regressions | oracle reward **= 1.0** | `harbor run -a oracle` |
| **G4 Flake** | Results are deterministic | nop = 0.0 and oracle = 1.0 on 3 Harbor reruns each, plus the feature tests pass in two explicit orders (seeded shuffle and reverse) | harbor + pytest node-id ordering |
| **G5 Mutation** | Tests catch wrong implementations | (a) mutmut-style operators applied one at a time to the lines the patch adds (per file; docstrings, comments and imports skipped), up to 24 mutants: kill rate ≥ 80%, zero infrastructure errors. (b) **5 LLM-written plausible wrong implementations** (off-by-one, missed edge case, wrong precedence, wrong error text, partial feature): at least 3 valid, **all must score < 1.0** | Docker + local model |
| **G6 Blind solve** | The spec alone is enough and tests only check what the spec says | A second solver sees **only** `instruction.md` and the repo source, gets no feedback from hidden tests, and is graded by them. Below 1.0, a judge reads the spec next to the failing tests: spec gap (fail, rewrite spec) or solver error (pass, recorded as harder). Advisory with a 7B-class judge. | local model + judge |
| **G7 Quality** | Harbor's own quality rubric | Harbor's `default-rubric.toml` (all 11 criteria) loaded from the installed package: mechanical criteria checked deterministically, judgement criteria by the local model one at a time. `test_deps_in_image` is an explicit, reported waiver (pytest must be in the image because the verifier has no network). `harbor check` itself defaults to a paid model, so it is not used. | rubric + local model |

**Variation check (whole set):** across the 5 tasks, at most 1 shared variation axis. Pairwise Jaccard overlap of touched symbols ≤ 0.3. No shared test helpers. Reported as a matrix in the deck.

**Mutation testing is "strongly recommended" in the brief.** G5(b) goes further than standard tools: wrong solutions an LLM would plausibly write are exactly what an evaluated agent might produce.

---

## 8. OKF: how and why we use it

**What it is (v0.3):** a bundle is a directory of `.md` files, one concept each. The concept ID is the path without `.md`. YAML front matter must have `type`. Recommended keys: `title`, `description`, `resource`, `tags`. Optional families: `sources`, `generated`, `verified` (trust tiers unverified / machine-confirmed / human-reviewed), `status`, `stale_after`. Concepts link with ordinary Markdown links. `index.md` at the root can carry `okf_version`, `title`, `description` and `license`. Keys starting with `x-` are reserved for producers like us.

**Bundle 1 — repository knowledge (`knowledge/click-8.5.1/`)**, produced by S1:
```
index.md                          okf_version: "0.3", license: BSD-3-Clause
api/core/option.md                type: Python Class    resource: …/blob/cf19179…/src/click/core.py#L…
api/types/param-type.md           type: Extension Point
tests/test_options.md             type: Test Module     (links to the API concepts it covers)
conventions/warnings-are-errors.md type: Convention
design/design-opinions.md         type: Design Guidance (from docs/design-opinions.md)
```
- **Why:** every LLM stage reads the same grounded, linked map instead of raw source dumps. That is cheaper (stable prefix → prompt caching) and more accurate (real symbol names and file:line). The `generated` and `verified` fields record which concepts came from AST extraction (machine-confirmed) and which from LLM summaries.
- **Reusability:** to point the factory at another repo, write a new knowledge compiler. The rest of the pipeline reads OKF, not click internals. That answers PS1's "one reusable strategy" directly.

**Bundle 2 — task catalog (`catalog/`)**, produced by S8: one `type: Benchmark Task` concept per task, linking to the API concepts it touches, with measured difficulty and gate results in `x-taskwright-*` keys. It can be viewed as a graph with OKF's reference viewer (`python -m reference_agent visualize`).

**Optional:** OKF's `okf-consume` and `okf-generate` agent skills can be installed as Claude Code plugins.

**[VERIFY]** in Phase 0: exact `verified` and `sources` field syntax against SPEC.md v0.3. If OKF tooling causes trouble we still emit valid Markdown with front matter, so the risk is close to zero.

---

## 9. Models, cost control and API usage

All models and tools will be declared in the technical document (a brief requirement).

| Stage | Model | Why |
|---|---|---|
| Every LLM stage (S2 ideation, S3 spec, S4 build, G5b wrong implementations, G6 blind solver and judge, G7 rubric judge, S7 solvers) | `qwen2.5-coder:3b` via Ollama (default on this 8 GB Mac) | Fits fully on the GPU (2.2 GB loaded), ~45 s per ideation call. `qwen2.5-coder:7b` (5.4 GB loaded) splits 15%/85% CPU/GPU here and runs at ~2 tokens/s, so it is opt-in via `OLLAMA_MODEL` on bigger machines. |
| Determinism | fixed `seed` (TASKWRIGHT_SEED, default 7), low temperature, explicit `num_ctx` | Same model + seed reproduces a run |

No API usage, no cost, no budget guard needed: everything runs on Ollama locally.
Every call is still logged (model, prompt, options, token usage) into the run manifest
for the evidence report. Nothing leaves the machine and nothing is committed.

---

## 10. Tech stack

| Layer | Choice (version) | Role |
|---|---|---|
| Task interface | Harbor 0.25.0 | Run, lint, check, analyze, view |
| Containers | Docker Desktop (to install) | Required by Harbor |
| Python toolchain | uv + Python 3.12 | Reproducible env; Harbor needs ≥ 3.12 (this Mac only has 3.15) |
| CLI | typer 0.29.3 + rich 15.0.0 | `taskwright` command and progress UI |
| Data models | pydantic 2.14.4 | Typed stage artefacts, task.toml generation |
| Templates | jinja2 3.1.6 | instruction.md, Dockerfile, test.sh, report |
| LLM | Ollama (qwen2.5-coder:3b default, :7b optional) via its native `/api/chat` with structured outputs + httpx | Ideation, spec, builders, judges — all local, no API key |
| Agent | Taskwright's own tool-using agent (read/edit/run_tests) | Builder and blind-solver agents in Docker worktrees |
| Docker control | docker (SDK) 7.2.0 | Sandboxed test runs during building |
| Repo testing | pytest 9.2.0 (inside the task image) | Click's own test runner |
| Mutation testing | Taskwright's own mutmut-style operators (`gates/mutation.py`), run inside the task image | G5(a). mutmut itself needs the project's own layout and a host venv, so it was not used. |
| Property tests (optional) | hypothesis 6.170.28 | Extra feature tests for parsing-type tasks |
| Knowledge | OKF v0.3 | §8 |
| Reports | Static HTML (Jinja) + `harbor view` | Evidence dashboard |
| UI | Streamlit (`src/taskwright/ui.py`) | Dashboard: task browser, factory runner, gate validation, reports viewer |

---

## 11. Our repository layout

```
innodata/                         # this folder (git init it separately; see §15)
├── PLAN.md
├── README.md                     # setup + one-command run, for judges
├── TECHNICAL.md                  # design decisions, assumptions, models, reused components
├── Makefile                      # make setup | factory | validate | calibrate | report
├── pyproject.toml / uv.lock
├── taskwright/
│   ├── cli.py                    # taskwright scan|ideate|build|validate|calibrate|report|factory
│   ├── config.py                 # repo, base commit, budgets, models
│   ├── adapters/click.py         # repo-specific bits (knowledge compiler hooks, test command)
│   ├── stages/{baseline,knowledge,ideate,spec,build,package,validate,calibrate,report}.py
│   ├── gates/{lint,matrix,flake,mutation,blind,quality}.py
│   ├── llm/{client.py,prompts/,schemas.py}
│   ├── okf/{writer.py,reader.py}
│   └── templates/{instruction.md.j2,task.toml.j2,Dockerfile.j2,test.sh.j2,run_tests.py.j2,report.html.j2}
├── knowledge/click-8.5.1/        # OKF bundle (generated)
├── tasks/                        # final task packages (submission sample outputs)
├── catalog/                      # OKF task catalog (generated)
├── runs/<run-id>/                # manifests, Harbor job dirs, logs, rejected candidates
├── reports/<run-id>/index.html
├── docker/factory.Dockerfile     # the factory itself, containerised for judges
└── tests/                        # unit tests for Taskwright (template rendering, reward calc, etc.)
```

---

## 12. Seed task slate (all five checked absent at 8.5.1 and on main today)

The factory generates and chooses its own tasks. These are the targets we expect, one per axis, and the golden examples for Phase 0.

| # | Axis | Feature | Evidence it's new |
|---|---|---|---|
| 1 | A · param type | `click.Duration`: parses `"90s"`, `"1h30m"`, `"2d"` into `datetime.timedelta`, with optional min/max bounds, clear errors, and `to_info_dict` support | 0 matches for `timedelta` / `Duration` in `src/click` |
| 2 | B · cross-parameter rule | Mutually exclusive options (`exclusive_with=[...]` on `Option`, or `@click.mutually_exclusive(...)`), with an error naming both options and correct interaction with defaults and env vars | 0 matches for `exclusive` / `mutually` |
| 3 | C · help rendering | Option help groups (`help_group="Network"`) rendering grouped sections in `--help`, with stable order and an ungrouped "Options" section | No `help_group`; `HelpFormatter.section()` exists to build on. (The third-party `cloup` library has something similar; core click does not.) |
| 4 | D · defaults/config | `click.config_option()`: loads a JSON file into `Context.default_map`, with precedence CLI > env > config > default, and errors for missing or invalid files | 0 matches for `config_option`, `config_file` or `json` in `src/click` |
| 5 | E · interactive I/O | `prompt(..., max_attempts=N)`: stop re-prompting after N invalid inputs and raise `Abort` with a clear message (today `termui.prompt` loops forever with `while True`) | 0 matches for `attempts` / `retries`; loop at `termui.py:260` |

Novelty for each is re-checked at generation time against upstream main and open PRs (S2).

---

## 13. Deliverables (brief) → where they come from

| Brief deliverable | Our artefact |
|---|---|
| Runnable source code with setup instructions | Repo + `README.md` + `make setup && make factory N=5`; factory also runs as a Docker image |
| Sample outputs (task packages tied to starting commits) | `tasks/` (5+ packages, each with `base_commit`) + SWE-bench JSONL export |
| Validation evidence (logs, metrics, failures, manual fixes, mutation testing) | `reports/<run-id>/`, raw Harbor job directories, mutation tables, rejected-candidate log. A **"manual fixes" section that should read "none"**, kept honest. |
| Technical explanation | `TECHNICAL.md`: decisions (§2), assumptions, reused components (Harbor and its default rubric, OKF, Ollama, qwen2.5-coder), models (§9), variation strategy (§5 S2) |
| Walkthrough demo video | Script: `make factory N=5` → live dashboard → open one task → nop 0.0 / oracle 1.0 → mutation table → blind solve → calibration chart (about 4 min) |
| Deck (Innodata template) | Fill each template slide: idea, USP, features, process flow (§1), wireframe (dashboard), architecture, tech (§10), cost (§9), deliverables |

---

## 14. Timeline (4 → 20 Dec)

The brief doesn't give the submission deadline. **Confirm it** and compress these phases to fit.

| Phase | Dates | Exit criterion |
|---|---|---|
| **P0 Setup + golden task** | 4–5 Dec | Docker + uv + Harbor 0.25.0 installed. Task #1 (Duration) **hand-built** to the exact §6 spec: `harbor lint` clean, nop 0.0, oracle 1.0. All [VERIFY] items resolved (separate verifier + artifacts, non-root agent, no-network verifier, OKF fields). This becomes the template and the regression fixture. |
| **P1 Pipeline core** | 6–8 Dec | S0 → S5 automated. One task produced end to end with no human edits. |
| **P2 Gates + 5 tasks** | 9–11 Dec | G1–G7 automated with a regeneration loop. 5 tasks across 5 axes, all gates green. |
| **P3 Calibration + evidence** | 12–13 Dec | S7 calibration results, HTML dashboard, OKF catalog, SWE-bench export. |
| **P4 Repeatability + docs** | 14–15 Dec | Fresh-clone run inside the factory Docker image on a second machine. README, TECHNICAL.md, video, deck. |
| Buffer + finalist prep | 16–20 Dec | Live-demo rehearsal, backup recording |

**Suggested split for a team of 4:** (1) Harbor/Docker packaging and gates G1–G4; (2) LLM stages S2/S3 and prompts; (3) builder agent S4, mutation G5 and blind solve G6; (4) OKF compiler, reports, calibration, docs and video.

---

## 15. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Docker isn't installed on this Mac | First job in P0. Docker Desktop for Apple Silicon. Without it nothing in Harbor runs. |
| Harbor 0.25 differs from online docs (written for 0.28) | Pinned to 0.25.0. Behaviour checked by reading its source (done for config, lint and verifier). The golden task is the regression test. |
| Separate verifier + `artifacts=["/app/src"]` behaves differently than the code suggests (e.g. files the agent deleted remain) | Proven on the golden task in P0. Fallback: shared verifier mode, with `run_tests.py` restoring `tests/` from a pristine copy before running. |
| `claude-code` agent can't install or run as a non-root user | Test in P0. The `root-agent` lint rule is optional (not in the default rules), so we can drop it if needed and document why. |
| Click turns warnings into errors (`filterwarnings = error`) | Builder gate checks there are no new warnings. Specs forbid deprecation warnings unless stated. |
| Local model too slow or too weak on an 8 GB laptop | 3B coder model fits on the GPU; small focused prompts; deterministic checks do the filtering; repair loop with real pytest feedback; 7B or larger opt-in on bigger machines. |
| Spec leaks the solution, or tests assert things the spec doesn't say | G6 blind solve + G7 `behavior_in_task_description` / `hardcoded_solution` checks |
| Feature clashes with upstream work | Novelty guard (S2) checks upstream main and issues/PRs. The post-8.5.1 items (§3) are hard-excluded. |
| Ordering flakiness | Always `-p no:randomly` in the verifier. G4 runs the feature tests in two explicit orders. |
| Python 3.10 compatibility (click 8.5.1 supports it) | Specs avoid 3.11+-only stdlib features (e.g. `tomllib`). That's why the config feature uses JSON. |

---

## 16. Open questions for organizers

1. Submission deadline (only the 20 Dec finals date is given).
2. Is `[metadata] base_commit = "<40 chars>"` in `task.toml` the expected location? (A top-level key fails `harbor lint` with unknown-config-field.)
3. Is a fractional reward in `reward.txt` (e.g. `0.6`) acceptable for partial passes, as the reward formula implies?
4. Which credentials do the event API credits use (Anthropic API key vs. Claude Code subscription), and what are the usage limits?
5. Does the judges' standardised Docker environment allow Docker-in-Docker, or should the factory image use the host Docker socket?

---

## 16b. Progress log

**4 Dec 2026, Phase 0 done.**
- Installed: Colima 0.10.3 (2 CPU / 3 GB VM) + Docker CLI 29.10.1 + compose 5.8.1 + buildx 0.39.1, uv 0.13.10, Python 3.12.16, Harbor 0.25.0. Old Docker Desktop config backed up to `~/.docker/backup-docker-desktop-20261204/`.
- **Baseline in Docker:** 2,434 passed, 24 skipped, 1 xfailed, 0 failed, 0 flaky over 3 runs. The image needs `less` (24 pager tests fail without it).
- **Golden task `click-duration-type`:** 36 feature tests. `harbor lint --select ALL` gives 0 findings. **nop = 0.0** (all 2,434 P2P pass), **oracle = 1.0** (36/36 F2P, 0 broken).
- **Anti-cheat proof:** a fake solution that rigs pytest via conftest scores **0.0**.
- [VERIFY] items resolved:
  - The separate verifier with `artifacts = ["/app/src"]` works.
  - A non-root `agent` user works for nop and oracle (still untested with `claude-code`).
  - The `no-network` verifier works but **needs the buildx plugin** (Harbor builds an egress-control sidecar).
- Gotchas found:
  - Colima only shares `$HOME` with containers, so temp dirs live in `.cache/tmp`.
  - `git apply` inside a subfolder of another git repo silently skips paths, so the patch check runs in its own `git init`.
- **S1 knowledge compiler done:** OKF v0.3 bundle `knowledge/click-8.5.1/` with 120 files (58 API, 43 test modules, 6 extension points, 7 design docs, 5 conventions, index). OKF's official `validate.py --strict` gives 0 errors, 0 warnings.
- Next: ideation → spec → build agent. These need an `ANTHROPIC_API_KEY`.

**5 Dec 2026, free local LLM stack + gates working.**
- Decision: no paid APIs. Every LLM stage runs on Ollama. Default `qwen2.5-coder:3b` (100% GPU on this 8 GB Mac, ~45 s per ideation call); `:7b` splits CPU/GPU here at ~2 tokens/s and is opt-in.
- Rewrote the LLM client (schema-constrained structured outputs, `num_ctx`, seed, real token counts, JSONL call log), ideation (axis-focused grounding, deterministic novelty guard), build agent (propose → verify → repair with sandboxed search/replace edits), and G4–G7, all fail closed.
- Ideation over 6 axes: 3 accepted (`color-code-type`, a Markdown help renderer, an interactive prompter); every rejection has a recorded reason.
- **Golden task, all 7 gates pass:** G1 lint 0 findings · G2 nop 0.0 · G3 oracle 1.0 · G4 3×nop/oracle reruns stable + order check · G5 24/24 mutants killed, 3/3 valid wrong implementations killed · G6 inconclusive (the 3B blind solver could not produce working code) · G7 10/11 Harbor rubric criteria pass + 1 documented waiver (`test_deps_in_image`).
- G5 found a real test gap in the golden fixture (negative `timedelta` passthrough untested, and "negative durations" in Out of scope was ambiguous). Fixed spec + added tests: 38 F2P now.
- Next: run `factory` end to end on a generated idea (`color-code-type`), then more axes.

## 17. Immediate next steps (P0, today)

1. Install Docker Desktop and uv. Run `uv python install 3.12`, then `uv tool install "harbor==0.25.*"`, then `harbor --version`.
2. Run `git init` in `~/Downloads/innodata`. This folder currently sits inside a git repo rooted at your home directory, so the hackathon code would otherwise be committed there.
3. Hand-build `tasks/click-duration-type/` exactly to §6. Run `harbor lint`, then the nop and oracle commands. Resolve every [VERIFY].
4. Freeze that task as the golden template, then start P1.

---

## Sources
- Hackathon brief: *Innodata AI Hackathon — Participant Submission Process and Guidelines* (Google Doc provided by organizers) and the submission deck template
- Harbor: https://www.harborframework.com/ · https://docs.harborframework.com/ · https://github.com/harbor-framework/harbor · PyPI `harbor` (0.25.0 wheel source read directly)
- click: https://github.com/pallets/click (tag 8.5.1, commit cf19179e8e2fd54c601378cec9e0d21bb12b6fb1)
- OKF: https://github.com/open-knowledge-format/open-knowledge-format (SPEC.md v0.3) · background: https://ppc.land/okf/
- Innodata: https://innodata.com/ · https://huggingface.co/innodatalabs · https://innodata.com/innodata-releases-open-source-llm-evaluation-toolkit/
- Claude API model and pricing reference (Claude API docs, cached 2026-11-03) · Claude Agent SDK: https://code.claude.com/docs/en/agent-sdk
