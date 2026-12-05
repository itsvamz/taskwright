"""Thin subprocess helpers. Every external command goes through here so it is logged."""

from __future__ import annotations

import logging
import subprocess
from pathlib import Path

log = logging.getLogger("taskwright")


class CommandError(RuntimeError):
    def __init__(self, cmd: list[str], code: int, output: str):
        self.cmd, self.code, self.output = cmd, code, output
        tail = "\n".join(output.splitlines()[-30:])
        super().__init__(f"command failed ({code}): {' '.join(cmd)}\n{tail}")


def run(
    cmd: list[str],
    cwd: Path | None = None,
    check: bool = True,
    timeout: float | None = None,
    env: dict[str, str] | None = None,
    input_text: str | None = None,
) -> subprocess.CompletedProcess[str]:
    log.debug("$ %s", " ".join(cmd))
    proc = subprocess.run(
        cmd,
        cwd=cwd,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=timeout,
        env=env,
        input=input_text,
    )
    if check and proc.returncode != 0:
        raise CommandError(cmd, proc.returncode, proc.stdout)
    return proc
