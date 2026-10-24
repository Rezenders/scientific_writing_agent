#!/usr/bin/env python3
"""Conservative installer for the scientific-writing agent workflow.

The installer is intended for existing paper repositories. It keeps `.agents/`
as the canonical workflow layer, preserves project-specific context by default,
and creates real-file Claude/Codex adapters for portable distribution.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

SUPPORT_SCRIPTS = ('latex_diagnostics.py', 'latex_project_map.py')
AGENT_DIRS = ("agents", "skills")
SHARED_FILES = ("HARNESS.md", "latex-safe-editing.md")
CONTEXT_FILES = (
    "passage-contract.md",
    "manuscript-context.md",
    "paper-model.md",
    "terminology.md",
    "contributions.md",
    "evaluation-claims.md",
    "claim-ledger.md",
    "do-not-say.md",
    "open-findings.md",
    "reviewer-contracts.md",
    "style-preferences.md",
)
ADAPTER_SOURCES = {
    Path(".claude/agents"): Path(".agents/agents"),
    Path(".claude/skills"): Path(".agents/skills"),
    Path(".codex/agents"): Path(".agents/agents"),
    Path(".codex/skills"): Path(".agents/skills"),
    Path(".codex/context"): Path(".agents/context"),
}
POLICY_MARKER = "<!-- scientific-writing-agent canonical-workflow -->"
POLICY_BLOCK = f"""\n{POLICY_MARKER}\n\n## Scientific-Writing Agent Workflow\n\nThis project uses `.agents/` as the canonical shared workflow layer:\n\n- `.agents/agents/` contains reusable agent role instructions.\n- `.agents/skills/` contains reusable manuscript workflows.\n- `.agents/context/` contains project-specific scientific context and guardrails.\n\nHarness-specific directories such as `.claude/`, `.codex/`, and `.pi/` are adapters only. Prefer generated mirrors rather than divergent hand-maintained copies, especially for Overleaf-compatible repositories where symlinks are not supported. Reviewer and critic agents diagnose only; the writer uses an author-approved passage contract, human-approved findings, and at most one targeted revision. Follow `.agents/latex-safe-editing.md` for protected constructs, minimal diffs, and validation of approved edits.\n"""


def repo_default_source() -> Path:
    return Path(__file__).resolve().parents[1]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Install, update, or validate scientific-writing agent workflows.")
    parser.add_argument("command", choices=("install", "update", "doctor"), nargs="?", default="install")
    parser.add_argument("--repo-root", default=".", help="Target paper repository root.")
    parser.add_argument("--source-root", default=None, help="Source scientific_writing_agent repository root.")
    parser.add_argument("--mode", choices=("copy",), default="copy", help="Compatibility option; reusable workflows are installed as real files.")
    parser.add_argument("--force", action="store_true", help="Replace existing reusable workflow paths when needed.")
    parser.add_argument("--force-adapters", action="store_true", help="Replace existing Claude/Codex adapter directories with generated mirrors.")
    parser.add_argument("--no-policy-block", action="store_true", help="Do not create or append AGENTS.md / CLAUDE.md policy blocks.")
    return parser


def validate_source(source_root: Path) -> None:
    required = [source_root / ".agents" / name for name in SHARED_FILES]
    required += [source_root / 'scripts' / name for name in SUPPORT_SCRIPTS]
    required += [source_root / ".agents" / name for name in AGENT_DIRS]
    required += [source_root / ".agents" / "context" / name for name in CONTEXT_FILES]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise FileNotFoundError("source root is missing required workflow files:\n" + "\n".join(missing))


def remove_path(path: Path) -> None:
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def same_target(path: Path, target: Path) -> bool:
    try:
        return path.resolve() == target.resolve()
    except FileNotFoundError:
        return False


def install_dir(source: Path, dest: Path, force: bool, actions: list[str]) -> None:
    if same_target(dest, source):
        actions.append(f"kept existing source path {dest}")
        return
    if dest.exists() or dest.is_symlink():
        if not force:
            actions.append(f"kept existing {dest} (use --force to replace)")
            return
        remove_path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source, dest, symlinks=False)
    actions.append(f"copied {source} -> {dest}")

def copy_file_if_missing(source: Path, dest: Path, force: bool, actions: list[str]) -> None:
    if same_target(dest, source):
        actions.append(f"kept existing source file {dest}")
        return
    if dest.exists() or dest.is_symlink():
        if not force:
            actions.append(f"kept existing {dest} (project-owned)")
            return
        remove_path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, dest)
    actions.append(f"copied {source} -> {dest}")


def ensure_adapter_mirror(repo_root: Path, rel: Path, source_rel: Path, force: bool, actions: list[str], warnings: list[str]) -> None:
    path = repo_root / rel
    source = repo_root / source_rel
    if not source.exists():
        warnings.append(f"cannot create adapter {rel}; missing source {source_rel}")
        return
    if path.exists() or path.is_symlink():
        if not force:
            warnings.append(f"kept existing adapter {rel}; use --force-adapters to regenerate from {source_rel}")
            return
        remove_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source, path, symlinks=False)
    actions.append(f"generated adapter mirror {rel} from {source_rel}")


def append_policy_block(repo_root: Path, filename: str, actions: list[str]) -> None:
    path = repo_root / filename
    if path.exists():
        text = path.read_text(encoding="utf-8")
        if POLICY_MARKER in text:
            actions.append(f"policy block already present in {filename}")
            return
        path.write_text(text.rstrip() + "\n" + POLICY_BLOCK + "\n", encoding="utf-8")
        actions.append(f"appended policy block to {filename}")
    else:
        title = f"# {filename}\n"
        path.write_text(title + POLICY_BLOCK.lstrip() + "\n", encoding="utf-8")
        actions.append(f"created {filename} with policy block")


def install_support_scripts(source_root: Path, repo_root: Path, actions: list[str], warnings: list[str]) -> None:
    """Refresh only previously installed, unmodified tools; preserve collisions."""
    manifest = repo_root / '.agents/latex-tools.json'
    hashes = json.loads(manifest.read_text()) if manifest.is_file() else {}
    if not isinstance(hashes, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in hashes.items()):
        raise ValueError(f'invalid supporting-script manifest: {manifest}')
    for name in SUPPORT_SCRIPTS:
        source, dest = source_root / 'scripts' / name, repo_root / 'scripts' / name
        data = source.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if dest.exists() and dest.read_bytes() != data:
            current = hashlib.sha256(dest.read_bytes()).hexdigest()
            if current != hashes.get(name):
                warnings.append(f'preserved modified/unowned script {dest}; merge manually')
                continue
        if not same_target(source, dest):
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        hashes[name] = digest
        actions.append(f'installed supporting script {name}')
    manifest.write_text(json.dumps(hashes, indent=2, sort_keys=True) + '\n')


def install_or_update(args: argparse.Namespace, update_only: bool = False) -> tuple[list[str], list[str]]:
    repo_root = Path(args.repo_root).resolve()
    source_root = Path(args.source_root).resolve() if args.source_root else repo_default_source()
    validate_source(source_root)
    actions: list[str] = []
    warnings: list[str] = []

    target_agents = repo_root / ".agents"
    target_agents.mkdir(parents=True, exist_ok=True)
    install_support_scripts(source_root, repo_root, actions, warnings)

    force_reusable = args.force or update_only
    for name in AGENT_DIRS:
        install_dir(source_root / ".agents" / name, target_agents / name, force_reusable, actions)

    for name in SHARED_FILES:
        copy_file_if_missing(source_root / ".agents" / name, target_agents / name, force_reusable, actions)

    context_dest = target_agents / "context"
    context_dest.mkdir(parents=True, exist_ok=True)
    if not update_only:
        for name in CONTEXT_FILES:
            copy_file_if_missing(source_root / ".agents" / "context" / name, context_dest / name, False, actions)
    else:
        # New preference defaults are safe to add on upgrades, never to overwrite.
        copy_file_if_missing(source_root / ".agents/context/style-preferences.md",
                             context_dest / "style-preferences.md", False, actions)
        actions.append("left .agents/context project-specific files unchanged")

    force_adapters = args.force_adapters or update_only
    for rel, source_rel in ADAPTER_SOURCES.items():
        ensure_adapter_mirror(repo_root, rel, source_rel, force_adapters, actions, warnings)

    if not args.no_policy_block and not update_only:
        append_policy_block(repo_root, "AGENTS.md", actions)
        append_policy_block(repo_root, "CLAUDE.md", actions)
    elif update_only:
        actions.append("left AGENTS.md and CLAUDE.md unchanged")

    return actions, warnings


def check_skill_frontmatter(skills_dir: Path) -> list[str]:
    errors: list[str] = []
    for path in sorted(skills_dir.glob("*/SKILL.md")):
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---\n"):
            errors.append(f"{path}: missing frontmatter")
            continue
        end = text.find("\n---\n", 4)
        if end == -1:
            errors.append(f"{path}: missing closing frontmatter delimiter")
            continue
        frontmatter = text[4:end].splitlines()
        fields = {line.split(":", 1)[0]: line.split(":", 1)[1].strip() for line in frontmatter if ":" in line}
        if not fields.get("name"):
            errors.append(f"{path}: missing name")
        if not fields.get("description"):
            errors.append(f"{path}: missing description")
    return errors


def tree_files(path: Path) -> dict:
    return {p.relative_to(path).as_posix(): p.read_bytes() for p in path.rglob('*')
            if p.is_file() and '__pycache__' not in p.parts}


def doctor(repo_root: Path, source_root: Path | None = None) -> tuple[list[str], list[str]]:
    checks: list[str] = []
    errors: list[str] = []
    agents_root = repo_root / ".agents"
    source_root = source_root or repo_default_source()
    for name in SUPPORT_SCRIPTS:
        path = repo_root / 'scripts' / name
        if not path.is_file():
            errors.append(f'missing supporting script scripts/{name}')
        elif (source_root / 'scripts' / name).is_file() and path.read_bytes() != (source_root / 'scripts' / name).read_bytes():
            errors.append(f'stale or customized supporting script scripts/{name}; inspect before replacing')
    expected = tree_files(source_root / '.agents/skills')
    for rel in expected:
        if not (agents_root / 'skills' / rel).is_file():
            errors.append(f'missing skill resource .agents/skills/{rel}')
    # Check literal bundled-resource and supporting-tool references, not manuscript placeholders.
    for skill in (agents_root / 'skills').glob('*/SKILL.md'):
        for rel in re.findall(r'`((?:references/|scripts/latex_|\.agents/(?:skills/|agents/|HARNESS\.md|latex-safe-editing\.md))[^`\s]*)`', skill.read_text()):
            if rel == '.agents/agents/paper-implementation-checker.md' and not (repo_root / rel).exists():
                continue  # Intentionally optional in plugin installs.
            target = skill.parent / rel if rel.startswith('references/') else repo_root / rel
            if not target.exists():
                errors.append(f'broken referenced path {rel} in {skill.relative_to(repo_root)}')
    templates = repo_root / 'plugins/scientific-writing/assets/templates/root'
    if templates.is_dir():
        canonical = list((source_root / '.agents').rglob('*.md')) + [source_root / 'scripts' / n for n in SUPPORT_SCRIPTS]
        canonical += [source_root / name for name in ('AGENTS.md', 'CLAUDE.md')]
        for path in canonical:
            if '.agents/plugins' in path.as_posix():
                continue
            template = templates / (path.relative_to(source_root).as_posix() + '.tmpl')
            if not template.is_file() or template.read_bytes() != path.read_bytes():
                errors.append(f'inconsistent template {template.relative_to(repo_root)}')
    for rel in [Path(".agents") / name for name in (*SHARED_FILES, *AGENT_DIRS, "context")]:
        if (repo_root / rel).exists():
            checks.append(f"OK {rel}")
        else:
            errors.append(f"missing {rel}")
    skills = agents_root / "skills"
    if skills.exists():
        fm_errors = check_skill_frontmatter(skills)
        if fm_errors:
            errors.extend(fm_errors)
        else:
            checks.append("OK skill frontmatter")
    for rel, source_rel in ADAPTER_SOURCES.items():
        path = repo_root / rel
        source = repo_root / source_rel
        if path.is_symlink():
            errors.append(f"adapter must be a generated directory, not a symlink: {rel}")
        elif path.exists() and path.is_dir() and source.exists():
            if tree_files(path) != tree_files(source):
                errors.append(f'stale generated adapter {rel}')
            else:
                checks.append(f"OK generated adapter {rel}")
        else:
            errors.append(f"missing adapter {rel}")
    for filename in ("AGENTS.md", "CLAUDE.md"):
        path = repo_root / filename
        if path.exists() and ".agents/" in path.read_text(encoding="utf-8"):
            checks.append(f"OK {filename} mentions .agents/")
        else:
            errors.append(f"{filename} missing .agents/ policy reference")
    return checks, errors


def print_results(title: str, actions: list[str], warnings: list[str]) -> int:
    print(title)
    for action in actions:
        print(f"- {action}")
    if warnings:
        print("\nWarnings:")
        for warning in warnings:
            print(f"- {warning}")
    return 1 if title.endswith("FAILED") else 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        repo_root = Path(args.repo_root).resolve()
        if args.command == "doctor":
            checks, errors = doctor(repo_root, Path(args.source_root).resolve() if args.source_root else None)
            if errors:
                return print_results("Doctor FAILED", checks, errors)
            return print_results("Doctor OK", checks, [])
        actions, warnings = install_or_update(args, update_only=args.command == "update")
        title = "Update complete" if args.command == "update" else "Install complete"
        return print_results(title, actions, warnings)
    except Exception as exc:  # noqa: BLE001 - CLI should fail cleanly.
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
