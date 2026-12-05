"""Unit tests for the harness logic that needs neither Docker nor a running model."""

from __future__ import annotations

import json

import httpx
import pytest
from pydantic import BaseModel

from taskwright.config import CLICK
from taskwright.edits import Edit, EditError, apply_edits, normalize_path
from taskwright.gates.mutation import added_lines_by_file, line_mutants
from taskwright.gates.quality import deterministic
from taskwright.llm.client import OllamaClient, read_manifest
from taskwright.stages.calibrate import label_for
from taskwright.stages.ideate import proposed_names
from taskwright.stages.report import gate_cell

# ------------------------------------------------------------------ edits sandbox


@pytest.mark.parametrize("raw,want", [
    ("src/click/types.py", "src/click/types.py"),
    ("click/types.py", "src/click/types.py"),
    ("types.py", "src/click/types.py"),
    ("./src/click/core.py", "src/click/core.py"),
])
def test_normalize_path_accepts_package_files(raw, want):
    assert normalize_path(CLICK, raw) == want


@pytest.mark.parametrize("raw", ["../../etc/passwd", "/etc/passwd", "src/click/../../x.py",
                                 "tests/test_basic.py", "pyproject.toml", "src/click/data.txt"])
def test_normalize_path_refuses_escapes(raw):
    with pytest.raises(EditError):
        normalize_path(CLICK, raw)


def _tree(tmp_path):
    pkg = tmp_path / "src" / "click"
    pkg.mkdir(parents=True)
    (pkg / "types.py").write_text("class A:\n    x = 1   \n\nclass B:\n    y = 2\n")
    return tmp_path


def test_apply_edits_replace_append_create(tmp_path):
    root = _tree(tmp_path)
    problems = apply_edits(CLICK, root, [
        Edit(path="types.py", search="    y = 2", replace="    y = 3"),
        Edit(path="src/click/types.py", search="", replace="class C:\n    pass"),
        Edit(path="click/newmod.py", search="", replace="Z = 1"),
    ])
    assert problems == []
    text = (root / "src/click/types.py").read_text()
    assert "y = 3" in text and text.endswith("class C:\n    pass\n")
    assert (root / "src/click/newmod.py").read_text() == "Z = 1\n"


def test_apply_edits_tolerates_trailing_whitespace(tmp_path):
    root = _tree(tmp_path)
    assert apply_edits(CLICK, root, [Edit(path="types.py", search="class A:\n    x = 1",
                                          replace="class A:\n    x = 9")]) == []
    assert "x = 9" in (root / "src/click/types.py").read_text()


def test_apply_edits_reports_missing_and_ambiguous(tmp_path):
    root = _tree(tmp_path)
    problems = apply_edits(CLICK, root, [
        Edit(path="types.py", search="not there", replace="x"),
        Edit(path="types.py", search="class ", replace="klass "),
        Edit(path="../setup.py", search="", replace="evil"),
    ])
    assert len(problems) == 3
    assert "not found" in problems[0] and "2 times" in problems[1] and "'..'" in problems[2]
    assert not (tmp_path.parent / "setup.py").exists()


# ------------------------------------------------------------------ mutation

PATCH = """diff --git a/src/click/types.py b/src/click/types.py
index 1111111..2222222 100644
--- a/src/click/types.py
+++ b/src/click/types.py
@@ -2,3 +2,5 @@ def f():
 a = 1
+if a == 1:
+    b = "hello"
 c = 3
diff --git a/src/click/__init__.py b/src/click/__init__.py
--- a/src/click/__init__.py
+++ b/src/click/__init__.py
@@ -10,0 +11 @@
+from .types import X as X
"""


def test_added_lines_are_tracked_per_file():
    assert added_lines_by_file(PATCH, "src") == {"src/click/types.py": [3, 4],
                                                 "src/click/__init__.py": [11]}


def test_line_mutants_skip_docstrings_and_imports():
    src = 'def f(a):\n    """a == 1 doc"""\n    if a == 1:\n        return "yes"\n    return None\n'
    muts = line_mutants(src, [2, 3, 4])
    ops = {(n, op) for n, op, _ in muts}
    assert (3, "eq->ne") in ops and (3, "int+1") in ops
    assert (4, "str-change") in ops and (4, "return-none") in ops
    assert not any(n == 2 for n, _, _ in muts)
    assert line_mutants("from x import y\n", [1]) == []


# ------------------------------------------------------------------ ideation novelty


def test_proposed_names_extracts_new_api():
    assert proposed_names("class Duration(ParamType)") == ["Duration"]
    assert "deprecated_alias" in proposed_names("Option(..., deprecated_alias: str = None)")
    assert proposed_names("def format_size(n: int) -> str") == ["format_size"]


# ------------------------------------------------------------------ report + gates


def test_gate_cell_states():
    assert "pass" in gate_cell({"passed": True})
    assert "FAIL" in gate_cell({"passed": False})
    assert "FAIL" in gate_cell({"passed": "fail"})  # a truthy string is NOT a pass
    assert "not run" in gate_cell(None)


def test_quality_deterministic_checks():
    files = {"dockerfile": 'FROM x\nRUN pip install --no-cache-dir -e . "pytest==9.2.0"\n'}
    assert deterministic("pinned_dependencies", files)[0] == "PASS"
    assert deterministic("tests_or_solution_in_image", files)[0] == "PASS"
    files = {"dockerfile": "FROM x\nCOPY tests /tests\nRUN pip install requests\n"}
    assert deterministic("pinned_dependencies", files)[0] == "FAIL"
    assert deterministic("tests_or_solution_in_image", files)[0] == "FAIL"


def test_difficulty_labels():
    assert [label_for(x) for x in (1.0, 0.8, 0.5, 0.1)] == ["easy", "easy", "medium", "hard"]


# ------------------------------------------------------------------ Ollama client


class Pair(BaseModel):
    a: int
    b: str


def _client(tmp_path, replies):
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(json.loads(request.content))
        return httpx.Response(200, json={"message": {"content": replies.pop(0)},
                                         "prompt_eval_count": 11, "eval_count": 7,
                                         "done_reason": "stop"})

    c = OllamaClient(manifest=tmp_path / "calls.jsonl", stage="t")
    c._client = httpx.Client(base_url="http://x", transport=httpx.MockTransport(handler))
    return c, seen


def test_structured_sends_schema_and_records_tokens(tmp_path):
    c, seen = _client(tmp_path, ['{"a": 1, "b": "x"}'])
    assert c.structured("sys", "user", Pair) == Pair(a=1, b="x")
    assert seen[0]["format"]["properties"].keys() == {"a", "b"}
    assert {"num_ctx", "seed", "temperature"} <= seen[0]["options"].keys()
    rec = read_manifest(tmp_path / "calls.jsonl")
    assert rec[0]["input_tokens"] == 11 and rec[0]["output_tokens"] == 7


def test_structured_retries_with_validation_error(tmp_path):
    c, seen = _client(tmp_path, ['{"a": "nope"}', '{"a": 2, "b": "y"}'])
    assert c.structured("sys", "user", Pair).a == 2
    assert "did not validate" in seen[1]["messages"][-1]["content"]


def test_str_mutant_changes_text_inside_the_message():
    src = 'def f():\n    return "is shorter than the minimum"\n'
    muts = [m for _, op, m in line_mutants(src, [2]) if op == "str-change"]
    assert muts and "is shorter than the minimum" not in muts[0]


def test_spec_class_names_reads_public_api_section():
    from taskwright.gates.blind import spec_class_names
    spec = "# T\n\n## Public API\n\n- `click.Duration(min=None)`\n- class Helper(ParamType)\n\n" \
           "## Required behaviour\n\nclick.NotThis is mentioned elsewhere.\n"
    assert spec_class_names(CLICK, spec) == ["Duration", "Helper"]


def test_suite_error_separates_load_failures_from_infrastructure():
    from taskwright.stages.baseline import SuiteError
    assert SuiteError("x", 4, "ImportError while loading conftest").code_failed_to_load
    assert not SuiteError("x", 125, "docker: Error response from daemon").code_failed_to_load
    assert not SuiteError("x", -1, "").code_failed_to_load


def test_factory_graph_structure():
    from taskwright.graph import build_graph, graph_dot
    gr = build_graph().get_graph()
    assert {"learn", "invent", "specify", "build", "package", "prove", "calibrate",
            "record"} <= set(gr.nodes)
    edges = {(e.source, e.target) for e in gr.edges}
    assert ("build", "record") in edges and ("prove", "record") in edges
    assert ("record", "specify") in edges  # failed/finished ideas move on to the next one
    assert "repair loop" in graph_dot()
