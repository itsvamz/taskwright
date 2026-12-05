"""Fast unit tests (no Docker, no network) for task rendering."""

import json
import tomllib

import pytest

from taskwright.config import CLICK
from taskwright.models import TaskDraft
from taskwright.package import render_task

PATCH = """diff --git a/src/click/types.py b/src/click/types.py
--- a/src/click/types.py
+++ b/src/click/types.py
@@ -1 +1,2 @@
 x
+y
"""


def _draft(**kw):
    base = dict(
        task_id="click-demo",
        title="Add 'demo' support",
        keywords=["click", "demo"],
        axis="A-param-type",
        instruction_md="# Demo\n",
        feature_patch=PATCH,
        feature_test_name="test_feature_demo.py",
        feature_test_code="def test_x():\n    assert True\n",
        fail_to_pass=["tests/test_feature_demo.py::test_x"],
        pass_to_pass=["tests/test_basic.py::test_a"],
    )
    base.update(kw)
    return TaskDraft(**base)


def test_renders_harbor_layout(tmp_path):
    task = render_task(_draft(), CLICK, tmp_path)
    expected = {
        "instruction.md", "task.toml", "environment/Dockerfile", "solution/solve.sh",
        "solution/feature.patch", "tests/test.sh", "tests/run_tests.py", "tests/tw_report.py",
        "tests/test_feature_demo.py", "tests/fail_to_pass.json", "tests/pass_to_pass.json",
        "tests/verifier_config.json",
    }
    found = {str(p.relative_to(task)) for p in task.rglob("*") if p.is_file()}
    assert found == expected


def test_task_toml_has_base_commit_and_hardening(tmp_path):
    task = render_task(_draft(), CLICK, tmp_path)
    cfg = tomllib.loads((task / "task.toml").read_text())
    assert cfg["metadata"]["base_commit"] == CLICK.commit
    assert len(cfg["metadata"]["base_commit"]) == 40
    assert cfg["task"]["description"] == "Add 'demo' support"
    assert cfg["artifacts"] == ["/app/src"]
    assert cfg["verifier"]["environment_mode"] == "separate"
    assert cfg["verifier"]["network_mode"] == "no-network"
    assert cfg["agent"]["user"] == "agent"


def test_dockerfile_pins_commit_and_never_copies_tests(tmp_path):
    task = render_task(_draft(), CLICK, tmp_path)
    dockerfile = (task / "environment" / "Dockerfile").read_text()
    assert CLICK.commit in dockerfile
    assert "@sha256:" in dockerfile
    assert "COPY" not in dockerfile


def test_test_lists_written(tmp_path):
    task = render_task(_draft(), CLICK, tmp_path)
    assert json.loads((task / "tests/fail_to_pass.json").read_text()) == [
        "tests/test_feature_demo.py::test_x"
    ]
    cfg = json.loads((task / "tests/verifier_config.json").read_text())
    assert cfg["feature_test_files"] == ["tests/test_feature_demo.py"]


def test_patch_outside_src_rejected(tmp_path):
    bad = PATCH.replace("src/click/types.py", "tests/test_basic.py")
    with pytest.raises(ValueError, match="only src/"):
        render_task(_draft(feature_patch=bad), CLICK, tmp_path)


def test_empty_test_lists_rejected(tmp_path):
    with pytest.raises(ValueError):
        render_task(_draft(fail_to_pass=[]), CLICK, tmp_path)
    with pytest.raises(ValueError):
        render_task(_draft(pass_to_pass=[]), CLICK, tmp_path)
