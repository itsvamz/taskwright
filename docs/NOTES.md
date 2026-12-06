# Run notes

These are the failure cases and manual fixes the brief asks for, plus a hardware note.

**Hardware:** the build step needs a 7B or larger model, so a machine with 16 GB of RAM or more. Run:

```bash
ollama pull qwen2.5-coder:7b
OLLAMA_MODEL=qwen2.5-coder:7b uv run taskwright factory 5 --lite
```

The task packages in `tasks/` and all evidence in `runs/` were produced on an 8 GB development laptop with the 3B model.

**Failure cases** (kept on purpose):

- *Spec truncation:* the first spec attempt for `color-code-type` hit the model's output limit and returned invalid JSON. The fix was the schema length caps.
- *Build did not converge:* the first factory build for `color-code-type` failed. The 3B model wrote the same test file, with a newline inside a string literal, in all 4 repair rounds. The fix was a targeted repair hint for that error. A 7B model would also help, but it is too heavy for the development laptop.

- *End-to-end factory run on an 8 GB laptop* (`runs/factory-20261206-162535`, `--lite`):
  - **invent:** 3 of 16 ideas accepted;
  - **specify:** 3 of 3 specs written;
  - **build:** 0 of 3 built, after two rounds of pipeline fixes.

  The three build failures:

  | Idea | What went wrong |
  |---|---|
  | `help-renderer` | Only 3 tests written, and they expected help text that Click doesn't print |
  | `color-code-type` | `from click import ParamType` inside `click/types.py`, a circular import, repeated even after a targeted hint |
  | `interactive-prompter` | Exported a class that its own edit never defined |

  Every failure was caught and fed back to the model. None reached a task package. The fix that remains is model capacity, not more pipeline code.

**Pipeline hardening added after these runs:**

- Pytest start-up errors, such as a broken `import click`, are fed back to the model instead of ending the build. Circular imports get a specific hint.
- The test file is tidied before it runs: a line break inside a string is rejoined, a function with broken syntax is removed, and missing imports are added.
- Test pruning, as used in SWE-smith-style factories: tests that the reference implementation fails are dropped, if at least 5 remain. Every remaining test must still fail on unmodified Click and pass with the feature (`check_feature`), and then pass nop/oracle.
- `taskwright factory N --lite` runs only the brief's required checks (G1–G3) and skips calibration, for machines with 8 GB of RAM. G4–G7 can be run later with `taskwright gates`.

## Manual fixes (declared)

- The golden task `click-duration-type` was written by hand. It is the reference used to prove the packager and the gates end to end. It was not produced by the factory.
- Status at submission: the factory works end to end up to the build step, and its ideation and spec stages produced the logged ideas and specs. With the 3B model on an 8 GB laptop it has not yet built a task that passes every gate on its own. Run `uv run taskwright factory 5` on a machine that can serve a 7B or larger model to produce the five tasks. The gates decide automatically what is kept.

