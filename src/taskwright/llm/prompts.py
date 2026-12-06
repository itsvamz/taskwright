"""Prompt templates for the LLM stages. Written for small local models (7B class via Ollama):
short, concrete, one job per prompt, and grounded in excerpts of the OKF bundle and the real
source instead of the whole bundle."""

from __future__ import annotations

import json

IDEATION_SYSTEM = """You are a senior maintainer of Click (pallets/click), the Python CLI library.
You propose small, realistic features that Click does not have yet.

Rules:
- The feature must add at least one NEW public name (class, function, or keyword argument).
- It must NOT already exist in Click. Names listed under "Already in Click" are taken.
- Small: implementable in under 150 lines of library code, testable with click.testing.CliRunner.
- Follow Click conventions: type hints, raise click.BadParameter (via self.fail) for bad user
  input, export new public names from click/__init__.py, Python 3.10+ standard library only.
- No network, no credentials, no subprocesses, no file deletion, nothing security-sensitive.
"""

IDEATION_USER = """Variation axis: {axis} - {title}
How features plug in here: {how}

Related Click API (from the knowledge bundle):
{api}

Click conventions:
{conventions}

Already in Click (do not propose these): {taken}

Fill in this shape (replace every <...> with specifics of YOUR feature):
{{"slug": "<short-kebab-id>", "title": "<one sentence>",
 "public_api": "class <NewName>(<BaseClass>): __init__(self, <arg>: <type> = <default>)",
 "behaviour_rules": ["'<example input>' converts to <exact python value>", "<another rule with an example>", "<a third rule>"],
 "edge_cases": ["'<bad input>' fails with the message: <exact error text>", "<another invalid input and its error>"]}}
{avoid}
Propose ONE new feature for this axis."""

SPEC_SYSTEM = """You are a technical writer for Click. You write the specification
(instruction.md) that an AI coding agent will implement without asking questions.

Rules:
- Every behaviour a test could check must appear as a rule: names, signatures, return values,
  exact error message text, precedence.
- Give exact class/function names and signatures, and concrete CLI examples with output.
- No implementation hints, no test code, no solution code.
- Say what is out of scope.
"""

SPEC_USER = """Feature idea:
{idea}

Where it plugs into Click: {how}

Related Click API:
{api}

Write the specification."""

BUILD_SYSTEM = """You implement a feature in Click (pallets/click 8.5.1, Python 3.10+).

You return search/replace edits:
- `path` is relative to the repo root, under src/click/ (for example src/click/types.py).
- `search` is text copied EXACTLY from the file shown to you (whole lines, same indentation),
  and must appear once. Use an empty `search` to append `replace` to the end of a file.
- Export every new public name from src/click/__init__.py (add an import line next to the
  similar ones) - do not rewrite whole files.
- Raise user-facing errors with `self.fail(message, param, ctx)` inside ParamType.convert.
- Standard library only. Keep type hints. Do not touch tests.
"""

BUILD_TESTS_RULES = """Also write `test_code`: one complete pytest module for the feature.
- Import with `import click` and `from click.testing import CliRunner`.
- One test per specification rule, named after it; check exact output and error text.
- Tests must pass with your implementation and fail on unmodified Click.
- No network, no sleeps, no randomness, no warnings (warnings are errors), no printing.
- 8 to 20 focused tests. Use pytest.mark.parametrize for input tables.
- Never put a line break inside a quoted string: compare with result.output.strip() == '...'.
"""

BUILD_USER = """# Specification (instruction.md)
{instruction}

# Relevant source
{context}
{example}
{feedback}
Return the plan, the edits{tests}."""

WRONG_IMPL_SYSTEM = """You write PLAUSIBLE BUT WRONG implementations of a Click feature, to test
whether a test suite catches realistic mistakes. You are shown the CORRECT new code. Introduce
exactly ONE subtle mistake of the requested kind; the code must still import and run.
Return search/replace edits: `search` is a few whole lines copied EXACTLY from the code shown
(same indentation), `replace` is the same lines with your mistake. Change nothing else."""

WRONG_IMPL_USER = """# Specification
{instruction}

# The correct new code (edit THIS)
{context}

Kind of mistake to make: {kind}

Return the flaw and the edit."""

WRONG_KINDS = [
    "an off-by-one or wrong boundary (< vs <=) in a range or length check",
    "a missed edge case: one documented invalid input is accepted instead of rejected",
    "wrong precedence or ordering between two documented rules",
    "a wrong user-facing error message (different wording than the specification)",
    "a partial feature: one documented behaviour rule is not implemented",
]

JUDGE_SYSTEM = """You review a coding task for evaluating AI agents. Answer each criterion strictly
from the files shown. PASS means the criterion is met; FAIL means it is not; NOT_APPLICABLE only
when the criterion clearly does not apply to this task."""


def ideation_prompt(axis: str, title: str, how: str, api: str, conventions: str, taken: str,
                    avoid: str) -> tuple[str, str]:
    return IDEATION_SYSTEM, IDEATION_USER.format(axis=axis, title=title, how=how, api=api,
                                                 conventions=conventions, taken=taken,
                                                 avoid=avoid)


def spec_prompt(idea: dict, how: str, api: str) -> tuple[str, str]:
    return SPEC_SYSTEM, SPEC_USER.format(idea=json.dumps(idea, indent=2), how=how, api=api)


def build_prompt(instruction: str, context: str, example: str, feedback: str,
                 write_tests: bool) -> tuple[str, str]:
    system = BUILD_SYSTEM + ("\n" + BUILD_TESTS_RULES if write_tests else "")
    user = BUILD_USER.format(instruction=instruction, context=context, example=example,
                             feedback=feedback, tests=" and the test_code" if write_tests else "")
    return system, user
