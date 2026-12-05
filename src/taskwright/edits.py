"""Sandboxed source editing for the LLM stages (build agent, blind solver, wrong implementations).

Local 7B models are unreliable at writing unified diffs, so the model returns search/replace
edits instead (the format popularised by aider) and the harness turns them into a real patch:

  1. export the base commit into a fresh scratch tree (its own git repo, one commit),
  2. apply each edit, confined to the repo's package dir (no `..`, no absolute paths, no symlinks),
  3. `git diff` the tree -> a unified diff that `git apply` accepts at the base commit.
"""

from __future__ import annotations

import ast
import shutil
import subprocess
import tempfile
from pathlib import Path, PurePosixPath

from pydantic import BaseModel, Field

from .config import RepoConfig, scratch_dir
from .repo import ensure_clone
from .shell import run


class Edit(BaseModel):
    path: str = Field(description="file path relative to the repo root, e.g. src/click/types.py")
    search: str = Field(description="exact existing text to replace (copied verbatim from the "
                                    "file, unique in it); empty string = append to the end of "
                                    "the file, or create the file if it does not exist")
    replace: str = Field(description="the new text that replaces `search`")


class EditError(ValueError):
    pass


def package_prefix(repo: RepoConfig) -> str:
    return f"{repo.src_dir}/{repo.slug}/"


def normalize_path(repo: RepoConfig, raw: str) -> str:
    """Map what a model writes (types.py, click/types.py, ./src/click/types.py) to
    `src/click/types.py`, and refuse anything outside the package directory."""
    text = raw.strip().strip("`'\"").replace("\\", "/")
    if text.startswith("/") or not text:
        raise EditError(f"path must be relative to the repo root: {raw!r}")
    parts = PurePosixPath(text).parts
    if any(p in ("..", "") for p in parts):
        raise EditError(f"path may not contain '..': {raw!r}")
    parts = tuple(p for p in parts if p != ".")
    prefix = package_prefix(repo)
    rel = "/".join(parts)
    if not rel.startswith(prefix):
        if rel.startswith(f"{repo.slug}/"):
            rel = f"{repo.src_dir}/{rel}"
        elif len(parts) == 1:
            rel = prefix + rel
    if not rel.startswith(prefix) or not rel.endswith(".py"):
        raise EditError(f"only .py files under {prefix} may be edited: {raw!r}")
    return rel


def _confined(root: Path, rel: str) -> Path:
    target = (root / rel).resolve()
    if not target.is_relative_to(root.resolve()) or (root / rel).is_symlink():
        raise EditError(f"path escapes the sandbox: {rel}")
    return target


def apply_edits(repo: RepoConfig, root: Path, edits: list[Edit]) -> list[str]:
    """Apply edits under `root` (a repo checkout). Returns a list of human-readable problems;
    an empty list means every edit applied."""
    problems: list[str] = []
    for i, e in enumerate(edits, 1):
        try:
            rel = normalize_path(repo, e.path)
            path = _confined(root, rel)
        except EditError as exc:
            problems.append(f"edit {i}: {exc}")
            continue
        if not e.search:
            if path.exists():
                text = path.read_text()
                sep = "" if text.endswith("\n") else "\n"
                path.write_text(text + sep + "\n" + e.replace.rstrip("\n") + "\n")
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(e.replace.rstrip("\n") + "\n")
            continue
        if not path.exists():
            problems.append(f"edit {i}: {rel} does not exist (use an empty search to create it)")
            continue
        text = path.read_text()
        count = text.count(e.search)
        if count == 1:
            path.write_text(text.replace(e.search, e.replace, 1))
            continue
        # Tolerate trailing-whitespace differences, the most common small-model slip.
        loose = _loose_replace(text, e.search, e.replace)
        if loose is not None:
            path.write_text(loose)
        elif count == 0:
            problems.append(f"edit {i}: search text not found in {rel}; copy it verbatim "
                            f"from the file, including indentation")
        else:
            problems.append(f"edit {i}: search text occurs {count} times in {rel}; include "
                            f"more surrounding lines so it is unique")
    return problems


def _loose_replace(text: str, search: str, replace: str) -> str | None:
    lines = text.splitlines(keepends=True)
    want = [s.rstrip() for s in search.strip("\n").splitlines()]
    if not want:
        return None
    hits = [i for i in range(len(lines) - len(want) + 1)
            if [x.rstrip() for x in lines[i:i + len(want)]] == want]
    if len(hits) != 1:
        return None
    i = hits[0]
    return "".join(lines[:i]) + replace.rstrip("\n") + "\n" + "".join(lines[i + len(want):])


def syntax_problems(root: Path, rels: list[str], extra: dict[str, str] | None = None) -> list[str]:
    """Python syntax check of changed files (and extra {name: code}) before spending a Docker run."""
    out = []
    for rel in rels:
        p = root / rel
        if p.exists() and p.suffix == ".py":
            try:
                ast.parse(p.read_text(), filename=rel)
            except SyntaxError as exc:
                out.append(f"{rel}:{exc.lineno}: SyntaxError: {exc.msg}")
    for name, code in (extra or {}).items():
        try:
            ast.parse(code, filename=name)
        except SyntaxError as exc:
            out.append(f"{name}:{exc.lineno}: SyntaxError: {exc.msg}")
    return out


# ------------------------------------------------------------------ scratch trees


def _base_export(repo: RepoConfig) -> Path:
    """One cached export of the base commit (a git repo with a single commit)."""
    dest = scratch_dir() / f"base-{repo.slug}-{repo.commit[:12]}"
    if (dest / ".git").exists():
        return dest
    tmp = Path(tempfile.mkdtemp(prefix="tw-base-", dir=scratch_dir()))
    clone = ensure_clone(repo)
    archive = subprocess.Popen(["git", "archive", "--format=tar", repo.commit], cwd=clone,
                               stdout=subprocess.PIPE)
    subprocess.run(["tar", "-x", "-C", str(tmp)], stdin=archive.stdout, check=True)
    if archive.wait() != 0:
        raise RuntimeError("git archive failed")
    git = ["git", "-c", "user.name=taskwright", "-c", "user.email=taskwright@localhost"]
    run(["git", "init", "-q"], cwd=tmp)
    run(["git", "add", "-A"], cwd=tmp)
    run([*git, "commit", "-q", "-m", f"base {repo.commit}"], cwd=tmp)
    if dest.exists():
        shutil.rmtree(dest)
    tmp.rename(dest)
    return dest


def fresh_tree(repo: RepoConfig, prefix: str = "tw-tree-") -> Path:
    """A disposable copy of the base commit under the project scratch dir (visible to Colima)."""
    dest = Path(tempfile.mkdtemp(prefix=prefix, dir=scratch_dir())) / "repo"
    shutil.copytree(_base_export(repo), dest, symlinks=True)
    return dest


def tree_diff(repo: RepoConfig, root: Path) -> tuple[str, list[str]]:
    """Unified diff of `root` vs the base commit (src dir only) and the changed paths."""
    run(["git", "add", "-A", "--", repo.src_dir], cwd=root)
    changed = run(["git", "diff", "--cached", "--name-only", "--", repo.src_dir],
                  cwd=root).stdout.split()
    patch = run(["git", "diff", "--cached", "--", repo.src_dir], cwd=root).stdout
    return patch, changed


def discard_tree(root: Path) -> None:
    shutil.rmtree(root.parent, ignore_errors=True)


# ------------------------------------------------------------------ prompt context


def file_context(path: Path, rel: str, max_chars: int = 9000, tail_lines: int = 40) -> str:
    """The file itself if small; otherwise an outline (every class/def with its signature and
    first docstring line, plus line numbers) followed by the last lines, which is where new
    classes are usually appended."""
    text = path.read_text()
    if len(text) <= max_chars:
        return f"### {rel}\n```python\n{text}```\n"
    tree = ast.parse(text)
    outline: list[str] = []

    def visit(nodes, indent=""):
        for n in nodes:
            if isinstance(n, ast.ClassDef):
                bases = ", ".join(ast.unparse(b) for b in n.bases)
                outline.append(f"{n.lineno:5}: {indent}class {n.name}({bases}):"
                               + _doc1(n))
                visit(n.body, indent + "    ")
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                ret = f" -> {ast.unparse(n.returns)}" if n.returns else ""
                outline.append(f"{n.lineno:5}: {indent}def {n.name}({ast.unparse(n.args)}){ret}"
                               + _doc1(n))

    visit(tree.body)
    lines = text.splitlines()
    tail = "\n".join(lines[-tail_lines:])
    return (f"### {rel} ({len(lines)} lines; outline, then the last {tail_lines} lines)\n"
            + "```text\n" + "\n".join(outline) + "\n```\n"
            + f"```python\n# ... last lines of {rel}:\n{tail}\n```\n")


def _doc1(node) -> str:
    doc = ast.get_docstring(node)
    return f"  # {doc.strip().splitlines()[0][:90]}" if doc else ""


def class_source(path: Path, name: str) -> str | None:
    """Full source of one top-level class, used as an in-repo example for the model."""
    text = path.read_text()
    for n in ast.parse(text).body:
        if isinstance(n, ast.ClassDef) and n.name == name:
            return ast.get_source_segment(text, n)
    return None
