"""Docker CLI wrapper (no extra Python dependency; works with Colima, Docker Desktop, etc.)."""

from __future__ import annotations

import tempfile
from pathlib import Path

from .shell import run


def build_image(dockerfile_text: str, tag: str, timeout: float = 1800) -> str:
    with tempfile.TemporaryDirectory(prefix="tw-build-") as ctx:
        (Path(ctx) / "Dockerfile").write_text(dockerfile_text)
        run(["docker", "build", "-q", "-t", tag, ctx], timeout=timeout)
    return run(["docker", "image", "inspect", "--format", "{{.Id}}", tag]).stdout.strip()


def image_exists(tag: str) -> bool:
    return run(["docker", "image", "inspect", tag], check=False).returncode == 0


def run_in_image(
    tag: str,
    cmd: list[str],
    mounts: list[tuple[Path, str, str]] | None = None,  # (host, container, "ro"|"rw")
    env: dict[str, str] | None = None,
    workdir: str | None = None,
    network: bool = False,
    timeout: float = 1800,
    check: bool = False,
):
    args = ["docker", "run", "--rm"]
    if not network:
        args += ["--network", "none"]
    for host, ctr, mode in mounts or []:
        args += ["-v", f"{Path(host).resolve()}:{ctr}:{mode}"]
    for k, v in (env or {}).items():
        args += ["-e", f"{k}={v}"]
    if workdir:
        args += ["-w", workdir]
    args += [tag, *cmd]
    return run(args, timeout=timeout, check=check)
