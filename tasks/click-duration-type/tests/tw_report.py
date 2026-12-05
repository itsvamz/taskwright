"""Pytest plugin: write {nodeid: outcome} as JSON to $TW_REPORT.

Outcomes: passed, failed, error (setup/teardown failure), skipped, xfailed, xpassed.
Collection errors are recorded under the key "collect::<path>" with outcome "error".
Standard library only, so it runs in any environment that has pytest.
"""

import json
import os

_results = {}


def pytest_runtest_logreport(report):
    nodeid = report.nodeid
    if report.when == "call":
        if hasattr(report, "wasxfail"):
            _results[nodeid] = "xpassed" if report.passed else "xfailed"
        else:
            _results[nodeid] = report.outcome
    elif report.when == "setup":
        if report.skipped:
            _results[nodeid] = "xfailed" if hasattr(report, "wasxfail") else "skipped"
        elif report.failed:
            _results[nodeid] = "error"
    elif report.when == "teardown" and report.failed:
        _results[nodeid] = "error"


def pytest_collectreport(report):
    if report.failed:
        _results[f"collect::{report.nodeid}"] = "error"


def pytest_sessionfinish(session, exitstatus):
    path = os.environ.get("TW_REPORT")
    if path:
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(_results, fh, indent=0, sort_keys=True)
