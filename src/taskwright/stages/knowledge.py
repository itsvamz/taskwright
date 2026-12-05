"""S1: compile the repository at the base commit into an Open Knowledge Format (OKF v0.3) bundle.

Deterministic (no LLM). Every concept is one Markdown file with YAML front matter (`type` is the
only required key in OKF). Concepts link to each other with ordinary Markdown links, resolved from
the bundle root. Producer-specific keys use the reserved `x-` prefix.

Bundle layout:
  index.md                      bundle metadata + table of contents
  api/<module>/<Name>.md        public classes and functions exported by the package
  extension-points/<id>.md      hooks a feature would plug into (one per variation axis)
  tests/<module>.md             test modules and the public API they exercise
  docs/<name>.md                maintainers' design guidance (verbatim from the repo's docs)
  conventions/<id>.md           repo rules a generated feature must respect
"""

from __future__ import annotations

import ast
import json
import re
import shutil
import tomllib
from datetime import datetime, timezone
from pathlib import Path

from .. import __version__
from ..config import KNOWLEDGE_DIR, RepoConfig
from ..repo import ensure_clone
from ..shell import run

# Variation axes -> the real extension points in click 8.5.1 (PLAN.md §5, S2).
EXTENSION_POINTS = [
    ("A-param-type", "New parameter type", "types.py", ["ParamType"],
     "Subclass ParamType and implement convert(); optionally shell_complete(), get_metavar(), "
     "to_info_dict(). Export from click/__init__.py."),
    ("B-cross-parameter-rule", "Cross-parameter validation rule", "core.py",
     ["Command", "Parameter", "Option"],
     "Command.parse_args() and Parameter.handle_parse_result() see every parameter's value and "
     "source; rules that relate several parameters hook in here."),
    ("C-help-rendering", "Help output rendering", "formatting.py",
     ["HelpFormatter", "Command"],
     "Command.format_help()/format_options() drive HelpFormatter.section() and write_dl()."),
    ("D-defaults-and-config", "Defaults, env vars and config sources", "core.py",
     ["Context", "Parameter"],
     "Context.default_map and auto_envvar_prefix, Parameter.consume_value() and "
     "ParameterSource decide where a value comes from and in what precedence."),
    ("E-interactive-io", "Interactive input and terminal UI", "termui.py",
     ["prompt", "confirm"],
     "termui.prompt()/confirm() loop on user input; Option(prompt=...) routes through them."),
    ("F-completion-introspection", "Shell completion and introspection", "shell_completion.py",
     ["ParamType", "Command"],
     "shell_complete() hooks and to_info_dict() expose machine-readable structure."),
]

DESIGN_DOCS = ["design-opinions.md", "extending-click.md", "parameter-types.md", "options.md",
               "prompts.md", "testing.md", "commands-and-groups.md"]


def _front_matter(meta: dict) -> str:
    # JSON is a subset of YAML 1.2, so json.dumps keeps every value unambiguous.
    lines = [f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in meta.items() if v is not None]
    return "---\n" + "\n".join(lines) + "\n---\n"


def _write(root: Path, concept_id: str, meta: dict, body: str) -> None:
    path = root / f"{concept_id}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_front_matter(meta) + "\n" + body.rstrip() + "\n")


def _first_line(doc: str | None) -> str:
    return (doc or "").strip().split("\n\n")[0].replace("\n", " ").strip()


def _signature(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    return f"{node.name}({ast.unparse(node.args)})" + (
        f" -> {ast.unparse(node.returns)}" if node.returns else "")


class _Source:
    def __init__(self, repo: RepoConfig):
        self.repo = repo
        self.clone = ensure_clone(repo)

    def read(self, rel: str) -> str:
        return run(["git", "show", f"{self.repo.commit}:{rel}"], cwd=self.clone).stdout

    def ls(self, rel_dir: str) -> list[str]:
        out = run(["git", "ls-tree", "-r", "--name-only", self.repo.commit, rel_dir],
                  cwd=self.clone).stdout
        return [line for line in out.splitlines() if line]

    def url(self, rel: str, line: int | None = None) -> str:
        base = self.repo.url.removesuffix(".git")
        return f"{base}/blob/{self.repo.commit}/{rel}" + (f"#L{line}" if line else "")


def _public_exports(src: _Source, pkg: str) -> dict[str, str]:
    """{public name: module} from the package's __init__ re-exports."""
    init = src.read(f"{src.repo.src_dir}/{pkg}/__init__.py")
    exports = {}
    for m in re.finditer(r"^from \.(\w+) import (\w+) as \2$", init, re.M):
        exports[m.group(2)] = m.group(1)
    return exports


def compile_bundle(repo: RepoConfig, pkg: str = "click") -> Path:
    src = _Source(repo)
    root = KNOWLEDGE_DIR / f"{repo.slug}-{repo.ref}"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    generated = {"by": f"taskwright/{__version__}",
                 "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    provenance = {"x-taskwright-provenance": "ast", "x-taskwright-commit": repo.commit}

    exports = _public_exports(src, pkg)
    modules = sorted(set(exports.values()))
    api_ids: dict[str, str] = {}

    # --- API concepts -------------------------------------------------------------------
    parsed = {}
    for module in modules:
        rel = f"{repo.src_dir}/{pkg}/{module}.py"
        tree = ast.parse(src.read(rel))
        top = {n.name: n for n in tree.body
               if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))}
        parsed[module] = (rel, top)
        for name, mod in exports.items():
            if mod == module and name in top:
                api_ids[name] = f"api/{module}/{name}"

    def link_base(expr: str) -> str:
        head = re.match(r"[\w.]+", expr)
        name = head.group(0).split(".")[-1] if head else ""
        return f"[`{expr}`](/{api_ids[name]}.md)" if name in api_ids else f"`{expr}`"

    for module, (rel, top) in parsed.items():
        for name, mod in sorted(exports.items()):
            if mod != module or name not in top:
                continue
            node = top[name]
            cid = api_ids[name]
            doc = ast.get_docstring(node) or ""
            if isinstance(node, ast.ClassDef):
                bases = [ast.unparse(b) for b in node.bases]
                methods = [n for n in node.body
                           if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                           and (not n.name.startswith("_") or n.name == "__init__")]
                body = [f"# {pkg}.{name}", "", f"Class in `{rel}` (line {node.lineno}).", ""]
                if bases:
                    body += ["Bases: " + ", ".join(link_base(b) for b in bases), ""]
                body += ["## Docstring", "", doc or "_(none)_", "", "## Methods", ""]
                body += [f"- `{_signature(m)}` (line {m.lineno})" for m in methods] or ["_(none)_"]
                ctype = "Python Class"
            else:
                body = [f"# {pkg}.{name}", "", f"Function in `{rel}` (line {node.lineno}).", "",
                        f"```python\ndef {_signature(node)}\n```", "", "## Docstring", "",
                        doc or "_(none)_"]
                ctype = "Python Function"
            _write(root, cid, {
                "type": ctype, "title": f"{pkg}.{name}", "description": _first_line(doc)[:240],
                "resource": src.url(rel, node.lineno), "tags": ["api", module],
                "generated": generated, **provenance,
            }, "\n".join(body))

    # --- Tests ----------------------------------------------------------------------------
    test_files = [p for p in src.ls(repo.tests_dir) if p.endswith(".py")
                  and Path(p).name.startswith("test_")]
    for rel in test_files:
        code = src.read(rel)
        used = sorted({m for m in re.findall(rf"\b{pkg}\.(\w+)", code) if m in api_ids})
        n_tests = len(re.findall(r"^\s*def test_", code, re.M))
        cid = "tests/" + rel.removeprefix(repo.tests_dir + "/").removesuffix(".py")
        links = [f"- [{pkg}.{u}](/{api_ids[u]}.md)" for u in used]
        _write(root, cid, {
            "type": "Test Module", "title": rel,
            "description": f"{n_tests} test functions; exercises {len(used)} public names.",
            "resource": src.url(rel), "tags": ["tests"], "generated": generated, **provenance,
        }, "\n".join([f"# {rel}", "", "## Public API exercised", "", *(links or ["_(none)_"])]))

    # --- Extension points -----------------------------------------------------------------
    for axis, title, module_file, names, how in EXTENSION_POINTS:
        rel = f"{repo.src_dir}/{pkg}/{module_file}"
        links = [f"- [{pkg}.{n}](/{api_ids[n]}.md)" for n in names if n in api_ids]
        _write(root, f"extension-points/{axis}", {
            "type": "Extension Point", "title": title, "description": how,
            "resource": src.url(rel), "tags": ["extension-point", axis],
            "generated": generated, "x-taskwright-provenance": "curated",
        }, "\n".join([f"# {title} ({axis})", "", how, "", "## Related API", "", *links]))

    # --- Design docs (verbatim) -----------------------------------------------------------
    for name in DESIGN_DOCS:
        rel = f"docs/{name}"
        try:
            text = src.read(rel)
        except Exception:
            continue
        heading = next((ln.lstrip("# ").strip() for ln in text.splitlines() if ln.startswith("#")),
                       name)
        _write(root, f"docs/{name.removesuffix('.md')}", {
            "type": "Design Guidance", "title": heading,
            "description": f"Click documentation page {rel}, verbatim at the base commit.",
            "resource": src.url(rel), "tags": ["docs"], "generated": generated,
            "x-taskwright-provenance": "verbatim",
        }, text)

    # --- Conventions ------------------------------------------------------------------------
    pyproject = tomllib.loads(src.read("pyproject.toml"))
    pytest_cfg = pyproject.get("tool", {}).get("pytest", {}).get("ini_options", {})
    conventions = [
        ("warnings-are-errors", "Warnings fail the test suite",
         f"pytest filterwarnings = {pytest_cfg.get('filterwarnings')}. New code must not emit "
         "warnings (including DeprecationWarning) unless a test expects them."),
        ("python-support", "Supported Python versions",
         f"requires-python = {pyproject['project'].get('requires-python')!r}. Do not use stdlib "
         "features newer than the minimum version (for example tomllib needs 3.11)."),
        ("typed-package", "Public API is fully type-annotated",
         "The package ships py.typed; new public functions and classes need type hints."),
        ("public-exports", "Public names are re-exported",
         f"Public classes and functions are re-exported from {pkg}/__init__.py with "
         "`from .module import Name as Name`."),
        ("error-reporting", "User errors go through Click exceptions",
         "Invalid user input raises BadParameter / UsageError (ParamType.fail for types); "
         "messages are wrapped in gettext `_()`."),
    ]
    for cid, title, text in conventions:
        _write(root, f"conventions/{cid}", {
            "type": "Convention", "title": title, "description": text,
            "resource": src.url("pyproject.toml"), "tags": ["convention"],
            "generated": generated, "x-taskwright-provenance": "pyproject+curated",
        }, f"# {title}\n\n{text}")

    # --- Bundle index -------------------------------------------------------------------------
    sections = {}
    for p in sorted(root.rglob("*.md")):
        cid = str(p.relative_to(root)).removesuffix(".md")
        sections.setdefault(cid.split("/")[0], []).append(cid)
    toc = []
    for section, ids in sections.items():
        toc += [f"## {section}", ""] + [f"- [{i}](/{i}.md)" for i in ids] + [""]
    (root / "index.md").write_text(_front_matter({
        "okf_version": "0.3",
        "title": f"{repo.url.removesuffix('.git').split('github.com/')[-1]} @ {repo.ref}",
        "description": f"Knowledge bundle for {pkg} at commit {repo.commit}, compiled by Taskwright.",
        "license": repo.license,
    }) + f"\n# {pkg} {repo.ref} knowledge bundle\n\n" + "\n".join(toc))
    return root


def digest(bundle: Path) -> str:
    """Compact, deterministic text view of the bundle for LLM prompts (stable -> cacheable)."""
    parts = []
    for p in sorted(bundle.rglob("*.md")):
        if p.name == "index.md" or p.parts[-2] == "docs":
            continue
        text = p.read_text()
        meta, _, body = text.partition("\n---\n")
        title = re.search(r'^title: "(.*)"$', meta, re.M)
        desc = re.search(r'^description: "(.*)"$', meta, re.M)
        parts.append(f"[{p.relative_to(bundle).with_suffix('')}] "
                     f"{title.group(1) if title else ''}: {desc.group(1) if desc else ''}")
    return "\n".join(parts)


# ------------------------------------------------------------------ focused grounding
# Small local models do far better with a few relevant concepts than with the whole bundle
# (the full digest is ~21k characters), so each LLM stage reads only what its axis needs.


def axis_info(axis: str) -> tuple[str, str, str, list[str], str]:
    """(axis, title, module_file, names, how) for a variation axis id like 'A-param-type'."""
    for row in EXTENSION_POINTS:
        if row[0] == axis:
            return row
    raise KeyError(f"unknown axis {axis!r}; known: {[r[0] for r in EXTENSION_POINTS]}")


def _meta(text: str, key: str) -> str:
    m = re.search(rf'^{key}: "(.*)"$', text.partition("\n---\n")[0], re.M)
    return m.group(1).encode().decode("unicode_escape", "ignore") if m else ""


def api_excerpt(bundle: Path, module_file: str, limit: int = 30) -> str:
    """One line per public API concept of the axis's module: '- click.X: summary'."""
    module = module_file.removesuffix(".py")
    lines = []
    for p in sorted((bundle / "api" / module).glob("*.md"))[:limit]:
        text = p.read_text()
        lines.append(f"- {_meta(text, 'title')}: {_meta(text, 'description')[:160]}")
    return "\n".join(lines) or "(none)"


def conventions_excerpt(bundle: Path) -> str:
    lines = []
    for p in sorted((bundle / "conventions").glob("*.md")):
        text = p.read_text()
        lines.append(f"- {_meta(text, 'title')}: {_meta(text, 'description')[:200]}")
    return "\n".join(lines)


def exported_names(repo: RepoConfig) -> list[str]:
    """Public names exported by the package's __init__.py at the base commit."""
    clone = ensure_clone(repo)
    src = run(["git", "show", f"{repo.commit}:{repo.src_dir}/{repo.slug}/__init__.py"],
              cwd=clone).stdout
    names = set()
    for node in ast.parse(src).body:
        if isinstance(node, ast.ImportFrom):
            names.update(a.asname or a.name for a in node.names)
    return sorted(n for n in names if not n.startswith("_"))
