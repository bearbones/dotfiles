#!/usr/bin/env python3
"""Discover and display standing autonomous task protocols across local repos.

Zero external dependencies (Python 3.10+ stdlib only).

Usage:
    discover.py [menu] [--by category|repo] [--repo NAME] [--category CAT]
                       [--scope SCOPE] [--tier TIER] [--search TEXT]
                       [--roots DIR ...] [--no-git]
    discover.py --show <protocol-id>
    discover.py --json [filters...]
    discover.py --validate
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
REFERENCES_DIR = SKILL_DIR / "references"
GLOBAL_PROTOCOLS = REFERENCES_DIR / "global-protocols.md"

CANDIDATE_REL_PATHS = (
    Path("docs/standing-protocols.md"),
    Path(".agents/standing-protocols.md"),
    Path("STANDING_PROTOCOLS.md"),
)

VALID_CATEGORIES = (
    "perf",
    "fuzzing",
    "mutation",
    "sanitizers",
    "bakeoff",
    "warnings",
    "research",
)

VALID_TIERS = (
    "pr-ready",
    "draft-pr",
    "issue-only",
    "research-doc",
    "scratch-ledger",
)

REQUIRED_KEYS = (
    "id",
    "category",
    "scope",
    "metric",
    "default_stop",
    "tier",
    "oracle",
    "summary",
)

CATEGORY_PLAYBOOK = {
    "perf": "perf-and-bakeoffs.md",
    "bakeoff": "perf-and-bakeoffs.md",
    "fuzzing": "fuzzing-upstream-and-own.md",
    "mutation": "adversarial-mutation.md",
    "sanitizers": "sanitizer-and-warning-ratchets.md",
    "warnings": "sanitizer-and-warning-ratchets.md",
    "research": "theory-research-pulls.md",
}

CATEGORY_LABELS = {
    "perf": "Performance Optimization",
    "fuzzing": "Fuzzing (Own Code & Upstream Deps)",
    "mutation": "Mutation Testing (AST & Adversarial Blind)",
    "sanitizers": "Sanitizer & Miri Sweeps",
    "bakeoff": "Algorithm Exploration Bake-Offs",
    "warnings": "Stricter Static Warning Compliance",
    "research": "Theory Research Pulls & Write-Ups",
}

EPHEMERAL_PATTERNS = (
    "docs/plans/*",
    "docs/handoffs/*",
    "docs/tasks/*",
    "docs/issues/*",
    "docs/superpowers/*",
    "docs/investigations/*",
    "docs/diagnoses/*",
    "docs/design-*.md",
    "docs/*-review.md",
    "docs/*-todos.md",
    "docs/*-proposal.md",
    "dev/NOTES-*.md",
    "tasks/*",
    "roadmap/*",
    "ROADMAP.md",
    "CHARTER.md",
    "milestone-notes.md",
)

META_LINE_RE = re.compile(r"^\s*-\s+\*\*([a-zA-Z0-9_]+)\*\*:\s*(.+?)\s*$")
PROTOCOL_HEADING_RE = re.compile(r"^##\s+Protocol:\s+(.+?)\s*$")


@dataclass
class RepoInfo:
    repo: str
    path: str
    doc_path: str
    domain: str = ""
    languages: list[str] = field(default_factory=list)
    primary_oracle: str = ""
    branch: str = ""
    dirty: int = 0


@dataclass
class Protocol:
    id: str
    title: str
    repo: str
    repo_path: str
    doc_path: str
    domain: str
    languages: list[str]
    category: str
    scope: str
    metric: str
    default_stop: str
    tier: str
    oracle: str
    summary: str
    body: str
    branch: str = ""
    dirty: int = 0
    playbook: str = ""


def strip_wrapping(val: str) -> str:
    s = val.strip()
    if len(s) >= 2 and s[0] == "`" and s[-1] == "`":
        return s[1:-1].strip()
    if len(s) >= 2 and ((s[0] == '"' and s[-1] == '"') or (s[0] == "'" and s[-1] == "'")):
        return s[1:-1].strip()
    return s


def parse_frontmatter(text: str) -> tuple[dict[str, object], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return {}, text

    meta: dict[str, object] = {}
    for line in lines[1:end_idx]:
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or ":" not in stripped:
            continue
        k, v = stripped.split(":", 1)
        key = k.strip()
        raw = v.strip()
        if raw.startswith("[") and raw.endswith("]"):
            items = [strip_wrapping(x) for x in raw[1:-1].split(",") if x.strip()]
            meta[key] = items
        else:
            meta[key] = strip_wrapping(raw)

    rest = "\n".join(lines[end_idx + 1 :])
    return meta, rest


def get_git_state(repo_dir: Path) -> tuple[str, int]:
    if not (repo_dir / ".git").exists():
        return "", 0
    try:
        branch = subprocess.check_output(
            ["git", "-C", str(repo_dir), "branch", "--show-current"],
            stderr=subprocess.DEVNULL,
            timeout=5,
            text=True,
        ).strip()
        status = subprocess.check_output(
            ["git", "-C", str(repo_dir), "status", "--porcelain"],
            stderr=subprocess.DEVNULL,
            timeout=5,
            text=True,
        )
        dirty = sum(1 for line in status.splitlines() if line.strip())
        return branch or "detached", dirty
    except Exception:
        return "", 0


def parse_protocol_file(
    doc_path: Path,
    repo_dir: Path | None,
    check_git: bool,
) -> tuple[RepoInfo, list[Protocol], list[str]]:
    errors: list[str] = []
    text = doc_path.read_text(encoding="utf-8", errors="replace")
    fm, rest = parse_frontmatter(text)

    repo_name = str(fm.get("repo") or (repo_dir.name if repo_dir else doc_path.stem))
    domain = str(fm.get("domain") or "")
    langs_raw = fm.get("languages") or []
    languages = [str(x) for x in langs_raw] if isinstance(langs_raw, list) else [str(langs_raw)]
    primary_oracle = str(fm.get("primary_oracle") or "")

    branch, dirty = ("", 0)
    if check_git and repo_dir is not None:
        branch, dirty = get_git_state(repo_dir)

    repo_info = RepoInfo(
        repo=repo_name,
        path=str(repo_dir) if repo_dir else str(SKILL_DIR),
        doc_path=str(doc_path),
        domain=domain,
        languages=languages,
        primary_oracle=primary_oracle,
        branch=branch,
        dirty=dirty,
    )

    if not fm:
        errors.append(f"{doc_path}: missing YAML frontmatter")
    for req_fm in ("repo", "domain", "languages"):
        if not fm.get(req_fm):
            errors.append(f"{doc_path}: frontmatter missing '{req_fm}'")

    if repo_dir is not None:
        rel_str = str(doc_path.relative_to(repo_dir))
        for pat in EPHEMERAL_PATTERNS:
            if fnmatch.fnmatch(rel_str, pat):
                errors.append(f"{doc_path}: path '{rel_str}' matches blocked ephemeral pattern '{pat}'")

    lines = rest.splitlines()
    sections: list[tuple[str, list[str]]] = []
    cur_title: str | None = None
    cur_lines: list[str] = []

    for line in lines:
        m = PROTOCOL_HEADING_RE.match(line)
        if m:
            if cur_title is not None:
                sections.append((cur_title, cur_lines))
            cur_title = m.group(1).strip()
            cur_lines = []
        elif line.startswith("## ") and cur_title is not None:
            sections.append((cur_title, cur_lines))
            cur_title = None
            cur_lines = []
        elif cur_title is not None:
            cur_lines.append(line)

    if cur_title is not None:
        sections.append((cur_title, cur_lines))

    if not sections:
        errors.append(f"{doc_path}: no '## Protocol: <Title>' sections found")

    protocols: list[Protocol] = []
    for title, sec_lines in sections:
        meta: dict[str, str] = {}
        body_start = 0
        for idx, line in enumerate(sec_lines):
            if not line.strip():
                if meta:
                    body_start = idx + 1
                    break
                continue
            mm = META_LINE_RE.match(line)
            if mm:
                meta[mm.group(1).strip().lower()] = strip_wrapping(mm.group(2))
                body_start = idx + 1
            else:
                body_start = idx
                break

        body = "\n".join(sec_lines[body_start:]).strip()
        pid = meta.get("id", "")
        for key in REQUIRED_KEYS:
            if not meta.get(key):
                errors.append(f"{doc_path} [{title}]: missing required metadata field '{key}'")

        cat = meta.get("category", "")
        if cat and cat not in VALID_CATEGORIES:
            errors.append(f"{doc_path} [{pid or title}]: invalid category '{cat}' (valid: {', '.join(VALID_CATEGORIES)})")

        tier = meta.get("tier", "")
        if tier and tier not in VALID_TIERS:
            errors.append(f"{doc_path} [{pid or title}]: invalid tier '{tier}' (valid: {', '.join(VALID_TIERS)})")

        if not body:
            errors.append(f"{doc_path} [{pid or title}]: empty protocol body")

        playbook_name = CATEGORY_PLAYBOOK.get(cat, "execution-contract.md")
        protocols.append(
            Protocol(
                id=pid,
                title=title,
                repo=repo_name,
                repo_path=repo_info.path,
                doc_path=str(doc_path),
                domain=domain,
                languages=languages,
                category=cat,
                scope=meta.get("scope", ""),
                metric=meta.get("metric", ""),
                default_stop=meta.get("default_stop", ""),
                tier=tier,
                oracle=meta.get("oracle", primary_oracle),
                summary=meta.get("summary", ""),
                body=body,
                branch=branch,
                dirty=dirty,
                playbook=str(REFERENCES_DIR / playbook_name),
            )
        )

    return repo_info, protocols, errors


def discover_all(roots: list[Path], check_git: bool = True) -> tuple[list[RepoInfo], list[Protocol], list[str]]:
    repos: list[RepoInfo] = []
    protocols: list[Protocol] = []
    errors: list[str] = []
    seen_docs: set[Path] = set()

    if GLOBAL_PROTOCOLS.is_file():
        rinfo, protos, errs = parse_protocol_file(GLOBAL_PROTOCOLS, None, check_git=False)
        repos.append(rinfo)
        protocols.extend(protos)
        errors.extend(errs)
        seen_docs.add(GLOBAL_PROTOCOLS.resolve())

    for root in roots:
        if not root.is_dir():
            continue
        for entry in sorted(root.iterdir(), key=lambda p: p.name.lower()):
            if entry.is_symlink() or not entry.is_dir() or entry.name.startswith("."):
                continue
            git_marker = entry / ".git"
            # Skip linked git worktrees (.git is a file) to avoid duplicate protocol listings.
            if git_marker.is_file():
                continue
            for rel in CANDIDATE_REL_PATHS:
                candidate = entry / rel
                if candidate.is_file():
                    resolved = candidate.resolve()
                    if resolved in seen_docs:
                        break
                    seen_docs.add(resolved)
                    rinfo, protos, errs = parse_protocol_file(candidate, entry, check_git=check_git)
                    repos.append(rinfo)
                    protocols.extend(protos)
                    errors.extend(errs)
                    break

    # Validate global ID uniqueness
    seen_ids: dict[str, str] = {}
    for p in protocols:
        if not p.id:
            continue
        if p.id in seen_ids:
            errors.append(f"Duplicate protocol id '{p.id}' in {p.doc_path} and {seen_ids[p.id]}")
        else:
            seen_ids[p.id] = p.doc_path

    return repos, protocols, errors


def filter_protocols(
    protocols: list[Protocol],
    repo: str | None = None,
    category: str | None = None,
    scope: str | None = None,
    tier: str | None = None,
    search: str | None = None,
) -> list[Protocol]:
    out = protocols
    if repo:
        rl = repo.lower()
        out = [p for p in out if p.repo.lower() == rl or rl in p.repo.lower()]
    if category:
        cl = category.lower()
        out = [p for p in out if p.category.lower() == cl]
    if scope:
        sl = scope.lower()
        out = [p for p in out if p.scope.lower() == sl]
    if tier:
        tl = tier.lower()
        out = [p for p in out if p.tier.lower() == tl]
    if search:
        ql = search.lower()
        out = [
            p
            for p in out
            if ql in p.id.lower()
            or ql in p.title.lower()
            or ql in p.summary.lower()
            or ql in p.domain.lower()
            or ql in p.metric.lower()
        ]
    return out


def md_cell(text: str, replace_sep: bool = False) -> str:
    s = text.replace("\n", " ").strip()
    if replace_sep:
        s = s.replace(" | ", " / ")
    return s.replace("|", "\\|")


def render_menu(repos: list[RepoInfo], protocols: list[Protocol], group_by: str) -> str:
    if not protocols:
        return "No standing protocols matched the given filters."

    repo_count = len({p.repo for p in protocols})
    lines: list[str] = [
        f"Standing Autonomous Task Menu — {len(protocols)} protocols across {repo_count} targets",
        f"Shared contract: {REFERENCES_DIR / 'execution-contract.md'}",
        "",
    ]

    if group_by == "repo":
        repo_meta = {r.repo: r for r in repos}
        groups: dict[str, list[Protocol]] = {}
        for p in protocols:
            groups.setdefault(p.repo, []).append(p)
        ordered_keys = sorted(groups.keys(), key=lambda k: (k == "global", k.lower()))
        for rname in ordered_keys:
            r = repo_meta.get(rname)
            extra = []
            if r and r.domain:
                extra.append(r.domain)
            if r and r.languages:
                extra.append("/".join(r.languages))
            if r and r.branch:
                git_tag = f"{r.branch}" + (f", {r.dirty} dirty" if r.dirty else "")
                extra.append(git_tag)
            header = f"### {rname}" + (f" ({' · '.join(extra)})" if extra else "")
            lines.append(header)
            lines.append("| ID | Category | Scope | Metric | Default Stop | Tier | Summary |")
            lines.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
            for p in groups[rname]:
                lines.append(
                    f"| `{md_cell(p.id)}` | `{md_cell(p.category)}` | `{md_cell(p.scope)}` "
                    f"| `{md_cell(p.metric, replace_sep=True)}` | `{md_cell(p.default_stop, replace_sep=True)}` "
                    f"| `{md_cell(p.tier)}` | {md_cell(p.summary)} |"
                )
            lines.append("")
    else:
        groups = {}
        for p in protocols:
            groups.setdefault(p.category, []).append(p)
        ordered_cats = [c for c in VALID_CATEGORIES if c in groups] + [
            c for c in sorted(groups.keys()) if c not in VALID_CATEGORIES
        ]
        for cat in ordered_cats:
            label = CATEGORY_LABELS.get(cat, cat)
            playbook = CATEGORY_PLAYBOOK.get(cat, "execution-contract.md")
            lines.append(f"### {label} (`{cat}` · playbook: `references/{playbook}`)")
            lines.append("| ID | Repo | Scope | Metric | Default Stop | Tier | Summary |")
            lines.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
            for p in sorted(groups[cat], key=lambda x: (x.repo == "global", x.id.lower())):
                dirty_mark = " ⚠" if p.dirty else ""
                lines.append(
                    f"| `{md_cell(p.id)}` | `{md_cell(p.repo)}`{dirty_mark} | `{md_cell(p.scope)}` "
                    f"| `{md_cell(p.metric, replace_sep=True)}` | `{md_cell(p.default_stop, replace_sep=True)}` "
                    f"| `{md_cell(p.tier)}` | {md_cell(p.summary)} |"
                )
            lines.append("")

    dirty_repos = sorted({f"{p.repo} ({p.branch}, {p.dirty} dirty)" for p in protocols if p.dirty})
    if dirty_repos:
        lines.append("⚠ Repos with active local modifications (always launch in a fresh git worktree): " + ", ".join(dirty_repos))
        lines.append("")

    lines.append("Inspect any protocol in full: discover.py --show <id>")
    return "\n".join(lines)


def render_show(proto: Protocol) -> str:
    git_line = f"{proto.branch} ({proto.dirty} uncommitted changes)" if proto.branch else "n/a"
    lines = [
        f"# {proto.id} — {proto.title}",
        "",
        f"- **Repo:** `{proto.repo}` (`{proto.repo_path}`)",
        f"- **Protocol Doc:** `{proto.doc_path}`",
        f"- **Domain / Languages:** `{proto.domain}` / `{', '.join(proto.languages)}`",
        f"- **Git State:** {git_line}",
        f"- **Category / Scope:** `{proto.category}` / `{proto.scope}`",
        f"- **Metric:** `{proto.metric}`",
        f"- **Default Stop:** `{proto.default_stop}`",
        f"- **Autonomy Tier:** `{proto.tier}`",
        f"- **Oracle:** `{proto.oracle}`",
        f"- **Execution Contract:** `{REFERENCES_DIR / 'execution-contract.md'}`",
        f"- **Category Playbook:** `{proto.playbook}`",
        "",
        "---",
        "",
        proto.body,
    ]
    return "\n".join(lines)


def default_roots() -> list[Path]:
    env = os.environ.get("STANDING_TASKS_ROOTS")
    if env:
        return [Path(p).expanduser() for p in env.split(os.pathsep) if p.strip()]
    return [Path.home() / "git"]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Discover standing autonomous task protocols.")
    parser.add_argument("mode", nargs="?", default="menu", choices=["menu"], help="Display mode (default: menu)")
    parser.add_argument("--roots", nargs="+", type=Path, help="Directories containing git repos (default: ~/git)")
    parser.add_argument("--by", choices=["category", "repo"], default="category", help="Grouping for menu")
    parser.add_argument("--repo", help="Filter by repo name")
    parser.add_argument("--category", help="Filter by category")
    parser.add_argument("--scope", help="Filter by scope (own-code, upstream-deps, cross-repo, theory)")
    parser.add_argument("--tier", help="Filter by autonomy tier")
    parser.add_argument("--search", help="Substring search across id, title, summary, domain, metric")
    parser.add_argument("--show", metavar="ID", help="Print full details for one protocol ID")
    parser.add_argument("--json", action="store_true", help="Output JSON catalog")
    parser.add_argument("--validate", action="store_true", help="Validate all discovered protocol docs")
    parser.add_argument("--no-git", action="store_true", help="Skip git branch/dirty probing")
    args = parser.parse_args(argv)

    roots = [p.expanduser() for p in args.roots] if args.roots else default_roots()
    repos, protocols, errors = discover_all(roots, check_git=not args.no_git)

    if args.validate:
        if errors:
            for err in errors:
                print(f"ERROR: {err}", file=sys.stderr)
            print(f"\nValidation FAILED: {len(errors)} error(s) across {len(repos)} doc(s), {len(protocols)} protocol(s).", file=sys.stderr)
            return 1
        print(f"Validation OK: {len(repos)} doc(s), {len(protocols)} protocol(s), 0 errors.")
        return 0

    if args.show:
        matches = [p for p in protocols if p.id == args.show]
        if not matches:
            matches = [p for p in protocols if p.id.lower() == args.show.lower()]
        if not matches:
            print(f"Protocol '{args.show}' not found.", file=sys.stderr)
            similar = [p.id for p in protocols if args.show.lower() in p.id.lower()]
            if similar:
                print("Did you mean: " + ", ".join(similar[:10]), file=sys.stderr)
            return 2
        print(render_show(matches[0]))
        return 0

    filtered = filter_protocols(
        protocols,
        repo=args.repo,
        category=args.category,
        scope=args.scope,
        tier=args.tier,
        search=args.search,
    )

    if args.json:
        payload = {
            "repos": [asdict(r) for r in repos],
            "protocols": [asdict(p) for p in filtered],
            "validation_errors": errors,
        }
        print(json.dumps(payload, indent=2))
        return 0

    print(render_menu(repos, filtered, group_by=args.by))
    if errors:
        print(f"\n[!] {len(errors)} validation warning(s); run with --validate for details.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
