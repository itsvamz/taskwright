"""Static configuration: which repository, which commit, which images, which local model."""

from __future__ import annotations

import os
from pathlib import Path

from pydantic import BaseModel

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CACHE_DIR = PROJECT_ROOT / ".cache"
RUNS_DIR = PROJECT_ROOT / "runs"
TASKS_DIR = PROJECT_ROOT / "tasks"
KNOWLEDGE_DIR = PROJECT_ROOT / "knowledge"
FIXTURES_DIR = PROJECT_ROOT / "fixtures"


def scratch_dir() -> Path:
    """Temp space inside the project: VM-based engines (Colima, Docker Desktop) only share
    the user's home folder with containers, so /var/folders temp dirs are invisible to them."""
    path = CACHE_DIR / "tmp"
    path.mkdir(parents=True, exist_ok=True)
    return path


class RepoConfig(BaseModel):
    """Everything repo-specific lives here, so another repo means another RepoConfig."""

    slug: str  # short id used in task names, e.g. "click"
    url: str
    ref: str  # release tag
    commit: str  # full 40-char hash the tag must resolve to
    license: str
    src_dir: str  # package source, relative to repo root (only this reaches the verifier)
    tests_dir: str
    base_image: str  # pinned by digest
    workdir: str = "/app"
    pip_install: str  # what the image installs (repo + pinned test runner)
    pytest_args: list[str]  # always-on flags for deterministic runs


CLICK = RepoConfig(
    slug="click",
    url="https://github.com/pallets/click.git",
    ref="8.5.1",
    commit="cf19179e8e2fd54c601378cec9e0d21bb12b6fb1",
    license="BSD-3-Clause",
    src_dir="src",
    tests_dir="tests",
    # Multi-arch index digest, so the image builds on arm64 and amd64 hosts alike.
    base_image="python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64",
    pip_install='-e . "pytest==9.2.0"',
    # click's pyproject already adds -m 'not stress'; we add determinism + no cache writes.
    pytest_args=["-p", "no:randomly", "-p", "no:cacheprovider", "-q"],
)


class LLMSettings(BaseModel):
    """Local LLM served by Ollama (free, open weights, no API key). Override with env vars."""

    base_url: str = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
    model: str = os.environ.get("OLLAMA_MODEL", "qwen2.5-coder:3b")
    num_ctx: int = int(os.environ.get("OLLAMA_NUM_CTX", "8192"))
    seed: int = int(os.environ.get("TASKWRIGHT_SEED", "7"))
    timeout: float = float(os.environ.get("OLLAMA_TIMEOUT", "600"))


LLM = LLMSettings()
