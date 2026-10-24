#!/usr/bin/env python3
"""Install bundled scientific-writing files with optional initial build settings."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path
from typing import Any


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Set up or refresh scientific-writing repository configuration "
            "from .scientific-writing.json."
        )
    )
    parser.add_argument(
        "--repo-root",
        default=".",
        help="Repository root where .scientific-writing.json is read and managed files are written.",
    )
    parser.add_argument(
        "--config",
        default=".scientific-writing.json",
        help="Config path relative to --repo-root (or absolute path).",
    )
    return parser


def resolve_template_root() -> Path:
    script_path = Path(__file__).resolve()
    plugin_root = script_path.parent.parent
    return plugin_root / "assets" / "templates" / "root"


def resolve_config_path(repo_root: Path, config_arg: str) -> Path:
    config_path = Path(config_arg)
    if config_path.is_absolute():
        return config_path
    return repo_root / config_path


def validate_repo_root(repo_root: Path) -> None:
    if not repo_root.exists():
        raise FileNotFoundError(f"Repository root does not exist: {repo_root}")
    if not repo_root.is_dir():
        raise NotADirectoryError(f"Repository root is not a directory: {repo_root}")


def validate_template_root(template_root: Path) -> None:
    if not template_root.exists():
        raise FileNotFoundError(f"Template root does not exist: {template_root}")
    if not template_root.is_dir():
        raise NotADirectoryError(f"Template root is not a directory: {template_root}")
    config_template = template_root / ".scientific-writing.json.tmpl"
    if not config_template.is_file():
        raise FileNotFoundError(f"Missing config template: {config_template}")


def ensure_config(repo_root: Path, template_root: Path, config_arg: str = ".scientific-writing.json") -> Path:
    config_path = resolve_config_path(repo_root, config_arg)
    if config_path.exists():
        if not config_path.is_file():
            raise IsADirectoryError(f"Config path is not a file: {config_path}")
        return config_path

    source = template_root / ".scientific-writing.json.tmpl"
    if not source.is_file():
        raise FileNotFoundError(f"Missing config template: {source}")

    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
    return config_path


def load_config(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Config root must be a JSON object: {path}")
    return data


def validate_config(config: dict[str, Any]) -> None:
    # Only installation settings are consumed. Legacy paper facts are ignored;
    # the author-owned .agents/context files are their authoritative home.
    for section, fields in {
        "paper": ("entrypoint",),
        "build": ("pdf_command", "lint_command", "output_pdf"),
        "implementation": (),
    }.items():
        values = config.get(section, {})
        if not isinstance(values, dict):
            raise ValueError(f"{section} must be an object")
        for field in fields:
            if field in values and not isinstance(values[field], str):
                raise ValueError(f"{section}.{field} must be a string")
    enabled = config.get("implementation", {}).get("enabled", False)
    if not isinstance(enabled, bool):
        raise ValueError("implementation.enabled must be a boolean")


def remove_path(path: Path) -> None:
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def write_adapter_mirrors(repo_root: Path) -> list[Path]:
    mirrors = {
        Path(".claude/agents"): Path(".agents/agents"),
        Path(".claude/skills"): Path(".agents/skills"),
        Path(".codex/agents"): Path(".agents/agents"),
        Path(".codex/skills"): Path(".agents/skills"),
        Path(".codex/context"): Path(".agents/context"),
    }
    written: list[Path] = []
    for rel, source_rel in mirrors.items():
        path = repo_root / rel
        source = repo_root / source_rel
        if not source.exists():
            continue
        if path.exists() or path.is_symlink():
            remove_path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(source, path, symlinks=False)
        written.append(path)
    return written


def write_outputs(repo_root: Path, template_root: Path, config: dict[str, Any]) -> list[Path]:
    written: list[Path] = []
    manifest = repo_root / '.agents/latex-tools.json'
    hashes = json.loads(manifest.read_text()) if manifest.is_file() else {}
    if not isinstance(hashes, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in hashes.items()):
        raise ValueError(f'invalid supporting-script manifest: {manifest}')
    for template_path in sorted(template_root.rglob("*.tmpl")):
        rel = template_path.relative_to(template_root)
        if rel.name == ".scientific-writing.json.tmpl":
            continue

        output_rel = Path(str(rel)[:-5])
        if (output_rel == Path('.agents/agents/paper-implementation-checker.md')
                and not config.get('implementation', {}).get('enabled', False)):
            output_path = repo_root / output_rel
            if output_path.exists() and output_path.is_file():
                output_path.unlink()
            continue

        output_path = repo_root / output_rel
        # All manuscript context is project-owned: seed once, preserve on refresh.
        if (output_rel.as_posix().startswith('.agents/context/') or output_rel.as_posix() in ('AGENTS.md', 'CLAUDE.md')) and output_path.exists():
            if not output_path.is_file():
                raise IsADirectoryError(f"Project-owned path is not a file: {output_path}")
            continue
        if output_path.exists() and output_path.is_dir():
            raise IsADirectoryError(f"Output path is a directory: {output_path}")
        rendered = template_path.read_text(encoding="utf-8")
        if output_rel == Path('.agents/context/paper-model.md'):
            # Seed build facts in canonical context, not harness policies. Missing
            # fields remain placeholders; existing context was already preserved.
            values = {'<MAIN_TEX>': config.get('paper', {}).get('entrypoint'),
                      '<BUILD_COMMAND>': config.get('build', {}).get('pdf_command'),
                      '<LINT_COMMAND>': config.get('build', {}).get('lint_command'),
                      '<PDF_OR_ARTIFACT_PATH>': config.get('build', {}).get('output_pdf')}
            for placeholder, value in values.items():
                if isinstance(value, str) and value:
                    rendered = rendered.replace(placeholder, value)
        if output_rel.as_posix().startswith('scripts/latex_'):
            data = rendered.encode('utf-8')
            if output_path.exists() and output_path.read_bytes() != data:
                current = hashlib.sha256(output_path.read_bytes()).hexdigest()
                if current != hashes.get(output_rel.name):
                    print(f'Warning: preserved modified/unowned script {output_rel}; merge manually', file=sys.stderr)
                    continue
            hashes[output_rel.name] = hashlib.sha256(data).hexdigest()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(rendered, encoding="utf-8")
        written.append(output_path)
    if hashes:
        manifest.parent.mkdir(parents=True, exist_ok=True)
        manifest.write_text(json.dumps(hashes, indent=2, sort_keys=True) + '\n')
    # Remove the retired framework skill in existing installations too.
    retired = repo_root / '.agents/skills/bootstrap-memory'
    if retired.exists() or retired.is_symlink():
        remove_path(retired)
    written.extend(write_adapter_mirrors(repo_root))
    return written


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        repo_root = Path(args.repo_root).resolve()
        validate_repo_root(repo_root)

        template_root = resolve_template_root()
        validate_template_root(template_root)

        config_path = ensure_config(repo_root, template_root, args.config)
        config = load_config(config_path)
        validate_config(config)

        written = write_outputs(repo_root, template_root, config)
    except (OSError, ValueError, TypeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Wrote {len(written)} managed files")
    for path in written:
        try:
            display_path = path.relative_to(repo_root)
        except ValueError:
            display_path = path
        print(display_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
