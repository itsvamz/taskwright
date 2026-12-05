"""Local clone of the target repository at the pinned commit, plus disposable worktrees."""

from __future__ import annotations

import shutil
from pathlib import Path

from .config import CACHE_DIR, RepoConfig
from .shell import run


def mirror_path(repo: RepoConfig) -> Path:
    return CACHE_DIR / "repos" / repo.slug


def ensure_clone(repo: RepoConfig) -> Path:
    """Clone once (full history, so upstream novelty checks can read main), verify the commit."""
    path = mirror_path(repo)
    if not (path / ".git").exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        run(["git", "clone", "--quiet", repo.url, str(path)])
    else:
        run(["git", "fetch", "--quiet", "--tags", "origin"], cwd=path)
    resolved = run(["git", "rev-parse", f"{repo.ref}^{{commit}}"], cwd=path).stdout.strip()
    if resolved != repo.commit:
        raise RuntimeError(f"{repo.ref} resolves to {resolved}, expected {repo.commit}")
    return path


def make_worktree(repo: RepoConfig, name: str) -> Path:
    """A clean checkout of the base commit that the build stage may edit freely."""
    clone = ensure_clone(repo)
    wt = CACHE_DIR / "worktrees" / repo.slug / name
    if wt.exists():
        remove_worktree(repo, name)
    wt.parent.mkdir(parents=True, exist_ok=True)
    run(["git", "worktree", "add", "--quiet", "--detach", str(wt), repo.commit], cwd=clone)
    return wt


def remove_worktree(repo: RepoConfig, name: str) -> None:
    clone = mirror_path(repo)
    wt = CACHE_DIR / "worktrees" / repo.slug / name
    run(["git", "worktree", "remove", "--force", str(wt)], cwd=clone, check=False)
    shutil.rmtree(wt, ignore_errors=True)
    run(["git", "worktree", "prune"], cwd=clone, check=False)


def diff_against_base(worktree: Path, base_commit: str, paths: list[str]) -> str:
    """Unified diff of the worktree vs the base commit, limited to `paths` (new files included)."""
    run(["git", "add", "-N", "--", *paths], cwd=worktree, check=False)
    return run(
        ["git", "diff", "--binary", base_commit, "--", *paths], cwd=worktree
    ).stdout


def upstream_log(repo: RepoConfig, branch: str = "origin/main") -> str:
    """Commits that landed upstream after the base commit (for the novelty guard)."""
    clone = ensure_clone(repo)
    return run(["git", "log", "--oneline", f"{repo.commit}..{branch}"], cwd=clone).stdout
