"""S2: feature ideation plus a deterministic novelty guard (local LLM via Ollama).

For each variation axis the model proposes one feature, grounded in an excerpt of the OKF bundle.
Every candidate then goes through checks that need no LLM, so a rejection is explainable:

  1. new-name check: the public names it introduces must not exist in the base commit
     (`git grep -w`, exact word match). An idea that adds no new name is rejected.
  2. upstream check: the same names must not exist on upstream `main` either (already shipped).
  3. duplicate check: names and slug must not collide with existing tasks or golden fixtures.
  4. concept check: the idea's key concept word (e.g. "enum") must not already appear in the
     axis module, which catches renamed re-implementations of existing features.
  5. specificity check: concrete rules, edge cases with example values, real signatures.
  6. scope check: proposed files must be under src/click/, and the API must not involve network,
     credentials, subprocesses or deletion.

A rejected candidate is retried once with the rejection reason in the prompt. Every candidate and
its verdict is saved under runs/<run>/ideate/ as evidence. Runs are reproducible for a given model
because the client uses a fixed seed (attempt n uses seed + n).
"""

from __future__ import annotations

import json
import keyword
import re
from pathlib import Path

from ..config import FIXTURES_DIR, LLM, TASKS_DIR, RepoConfig
from ..llm import LLMError, OllamaClient
from ..llm.prompts import ideation_prompt
from ..llm.schemas import IdeaDraft
from ..models import FeatureIdea
from ..repo import ensure_clone
from ..shell import run
from .knowledge import (EXTENSION_POINTS, api_excerpt, conventions_excerpt, exported_names)

SECURITY_TERMS = re.compile(
    r"\b(socket|https?|urllib|requests|subprocess|os\.system|eval|exec|pickle|password|"
    r"secret|credential|api[_ ]?key|download|upload|rmtree|unlink|delete)\b", re.I)

# Words that look like identifiers in a signature but are not names a feature "adds".
_IGNORE = {"self", "cls", "None", "True", "False", "str", "int", "float", "bool", "list", "dict",
           "tuple", "set", "Any", "Optional", "Union", "Sequence", "Callable", "type", "object",
           "bytes", "click", "ctx", "param", "value", "default", "args", "kwargs", "t", "typing",
           "datetime", "timedelta", "Path", "os", "re", "class", "def", "return", "raise"}


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-").removeprefix("click-")[:48]


def proposed_names(public_api: str) -> list[str]:
    """Identifiers the API text declares: class names, function names, keyword arguments."""
    names: list[str] = []
    for pat in (r"\bclass\s+([A-Za-z_]\w*)", r"\bdef\s+([A-Za-z_]\w*)",
                r"\b([A-Z][A-Za-z0-9]+)\s*\(",           # Duration(...)
                r"\b([a-z_][a-z0-9_]*)\s*\(",             # format_duration(...)
                r"[(,]\s*([a-z_][a-z0-9_]*)\s*[:=]"):     # keyword args
        names += re.findall(pat, public_api)
    seen, out = set(), []
    for n in names:
        if n not in seen and n not in _IGNORE and not keyword.iskeyword(n) and len(n) > 2:
            seen.add(n)
            out.append(n)
    return out


GENERIC = {"param", "params", "parameter", "parameters", "type", "types", "option", "options",
           "command", "commands", "click", "value", "values", "add", "adds", "support", "new",
           "custom", "argument", "arguments", "input", "output", "the", "for", "and", "with",
           "from", "into", "help", "text", "string", "based", "style", "aware", "check",
           "validation", "validate", "rule", "rules", "feature", "allow", "allows", "variation",
           "axis", "conversion", "convert", "class", "name", "click",
           # each axis's own theme words describe the axis, not a specific capability
           "range", "ranges", "cross", "completion", "complete", "introspection", "info",
           "render", "rendering", "formatter", "formatting", "format", "section", "prompt",
           "prompts", "confirm", "interactive", "config", "configurable", "defaults",
           "default", "envvar", "environment", "source", "sources", "shell"}


def specificity_problems(idea: IdeaDraft) -> list[str]:
    """A spec writer needs concrete material; vague ideas produce vague tasks."""
    out = []
    rules = [r for r in idea.behaviour_rules if r.strip()]
    if len(rules) < 3:
        out.append("give at least 3 concrete behaviour rules")
    if any(r.lower().lstrip("- ").startswith(("optional", "optionally")) for r in rules):
        out.append("behaviour rules must be requirements, not 'optional' suggestions")
    if len([e for e in idea.edge_cases if e.strip()]) < 2:
        out.append("give at least 2 edge cases")
    concrete = re.compile(r"[\"'`]|\d")
    if not any(concrete.search(x) for x in rules + idea.edge_cases):
        out.append("rules and edge cases need concrete example inputs and outputs "
                   "(quoted values, numbers, exact error messages)")
    if re.search(r"<\w+>", idea.public_api + " ".join(rules)):
        out.append("replace every <placeholder> with real names and values")
    if "(" not in idea.public_api or re.search(r":\s*pass\s*$", idea.public_api.strip()):
        out.append("public_api must give real signatures with parameters")
    return out


def concept_words(idea: IdeaDraft) -> list[str]:
    words = re.findall(r"[a-z]{4,}", re.sub(r"([a-z])([A-Z])", r"\1 \2",
                                            idea.slug).replace("-", " ").replace("_", " ").lower())
    return sorted({w for w in words if w not in GENERIC})


def module_identifiers(repo: RepoConfig, clone: Path, module_file: str) -> set[str]:
    """Top-level class/function names and imported names of a module at the base commit."""
    import ast
    src = run(["git", "show", f"{repo.commit}:{repo.src_dir}/{repo.slug}/{module_file}"],
              cwd=clone).stdout
    out = set()
    for n in ast.parse(src).body:
        if isinstance(n, (ast.ClassDef, ast.FunctionDef)):
            out.add(n.name)
        elif isinstance(n, ast.Import):
            out.update((a.asname or a.name).split(".")[0] for a in n.names)
        elif isinstance(n, ast.ImportFrom):
            out.update(a.asname or a.name for a in n.names)
    return {i for i in out if len(i) >= 4}


def _grep_word(clone: Path, rev: str, name: str, path: str) -> bool:
    return run(["git", "grep", "-q", "-w", "-e", name, rev, "--", path], cwd=clone,
               check=False).returncode == 0


def _existing_feature_text() -> tuple[set[str], str]:
    """Slugs and patch text of tasks and golden fixtures that already exist."""
    slugs, text = set(), []
    for root in (TASKS_DIR, FIXTURES_DIR / "golden"):
        if not root.exists():
            continue
        for d in root.iterdir():
            if d.is_dir():
                slugs.add(d.name.removeprefix("click-"))
                for patch in list(d.glob("feature.patch")) + list(d.glob("solution/*.patch")):
                    text.append(patch.read_text())
    return slugs, "\n".join(text)


def novelty_verdict(repo: RepoConfig, clone: Path, idea: IdeaDraft,
                    accepted: list[FeatureIdea], module_file: str = "") -> tuple[bool, str, list[str]]:
    """(ok, reason, new_names). Deterministic: git + string checks only."""
    slug = slugify(idea.slug or idea.title)
    vague = specificity_problems(idea)
    if vague:
        return False, "too vague: " + "; ".join(vague), []
    names = proposed_names(idea.public_api)
    new = [n for n in names if not _grep_word(clone, repo.commit, n, repo.src_dir)]
    if not new:
        taken = ", ".join(names) or "none found"
        return False, (f"adds no new public name (names in the API text already exist in click: "
                       f"{taken}); propose a feature that adds a new class, function or keyword "
                       f"argument"), []
    upstream = [n for n in new if _grep_word(clone, "origin/main", n, repo.src_dir)]
    if upstream:
        return False, f"already on upstream main: {', '.join(upstream)}", new
    slugs, existing = _existing_feature_text()
    slugs |= {a.slug for a in accepted}
    if slug in slugs:
        return False, f"a task with slug '{slug}' already exists", new
    defined = set(re.findall(r"^\+\s*(?:class|def)\s+(\w+)", existing, re.M))
    defined |= set(re.findall(r"^\+from \.\w+ import (\w+)", existing, re.M))
    clash = [n for n in new if n in defined]
    clash += [n for a in accepted for n in new if n in proposed_names(a.public_api)]
    if clash:
        return False, f"duplicates an existing task (names: {', '.join(sorted(set(clash)))})", new
    if not concept_words(idea):
        return False, ("the slug must name the capability (e.g. 'duration-type', not "
                       "'param-type')"), new
    if module_file:
        idents = module_identifiers(repo, clone, module_file)
        for word in concept_words(idea):
            hit = sorted(i for i in idents if word in i.lower())
            if hit:
                return False, (f"click already has {', '.join(hit[:4])} in {module_file} "
                               f"(concept '{word}'); pick a capability Click lacks"), new
    # Test files are expected; anything else outside the package is out of scope.
    idea.files_likely_touched = [f for f in idea.files_likely_touched
                                 if not f.replace("\\", "/").lstrip("./").startswith("tests/")]
    bad_files = [f for f in idea.files_likely_touched
                 if not f.replace("\\", "/").lstrip("./").removeprefix("src/").startswith("click/")
                 and "/" in f]
    if bad_files:
        return False, f"touches files outside src/click/: {bad_files}", new
    hit = SECURITY_TERMS.search(" ".join([idea.title, idea.public_api, *idea.behaviour_rules]))
    if hit:
        return False, f"out of scope for safety (mentions '{hit.group(0)}')", new
    if idea.difficulty_guess not in ("easy", "medium", "hard"):
        idea.difficulty_guess = "medium"
    return True, "novel", new


def ideate(repo: RepoConfig, bundle: Path, run_dir: Path, client: OllamaClient | None = None,
           axes: list[str] | None = None, attempts: int = 4) -> list[FeatureIdea]:
    """Propose and filter one feature per axis. Returns the accepted ideas."""
    client = client or OllamaClient(stage="s2-ideate", manifest=run_dir / "llm_calls.jsonl")
    client.ping()
    out_dir = run_dir / "ideate"
    out_dir.mkdir(parents=True, exist_ok=True)
    clone = ensure_clone(repo)
    conventions = conventions_excerpt(bundle)
    taken = ", ".join(exported_names(repo))
    existing_slugs, _ = _existing_feature_text()

    accepted: list[FeatureIdea] = []
    log: list[dict] = []
    for axis, title, module_file, _names, how in EXTENSION_POINTS:
        if axes and axis not in axes:
            continue
        avoid = ""
        if existing_slugs:
            avoid = "Existing tasks (do not repeat): " + ", ".join(sorted(existing_slugs)) + "\n"
        for attempt in range(attempts):  # retries carry the rejection reason
            system, user = ideation_prompt(axis, title, how, api_excerpt(bundle, module_file),
                                           conventions, taken, avoid)
            try:
                idea = client.structured(system, user, IdeaDraft, stage="s2-ideate", num_ctx=4096,
                                         temperature=0.7, seed=LLM.seed + attempt)
            except LLMError as exc:
                log.append({"axis": axis, "attempt": attempt, "error": str(exc)})
                break
            ok, reason, new = novelty_verdict(repo, clone, idea, accepted, module_file)
            log.append({"axis": axis, "attempt": attempt, "accepted": ok, "reason": reason,
                        "new_names": new, "idea": idea.model_dump()})
            if ok:
                accepted.append(FeatureIdea(axis=axis, new_names=new, **{
                    **idea.model_dump(), "slug": slugify(idea.slug or idea.title)}))
                break
            avoid += f"A previous proposal was rejected: {reason}. Propose something different.\n"

    (out_dir / "candidates.json").write_text(json.dumps(log, indent=2))
    (out_dir / "ideas.json").write_text(json.dumps([i.model_dump() for i in accepted], indent=2))
    return accepted


def load_ideas(run_dir: Path) -> list[FeatureIdea]:
    path = run_dir / "ideate" / "ideas.json"
    if not path.exists():
        raise FileNotFoundError(f"no ideas at {path}: run `taskwright ideate` first")
    return [FeatureIdea(**d) for d in json.loads(path.read_text())]
