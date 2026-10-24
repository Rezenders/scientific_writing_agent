# LaTeX support

The existing author-controlled writing methodology is unchanged. Structural and
layout reviews diagnose problems; they do not authorize manuscript repairs.

## Tools

- **Python 3.10+**: runs the dependency-free discovery and diagnostics utilities.
- **Project TeX toolchain**: required for a compilation result, not for discovery
  or parsing captured logs. The configured build command is authoritative.
- **latexmk**: fallback only when no project build command exists; confirm engine
  and bibliography configuration first. It manages repeated passes and BibTeX/Biber.
- **ChkTeX**: optional lint, not a replacement for compilation. Project lint
  commands and local suppressions take precedence.
- **TexLab/LSP**: optional definitions, references, symbols and diagnostics through
  existing harness integrations. No new global extension or client is installed.
- **pdfinfo/pdftoppm**: optional PDF metadata/rendering. Actual image-capable tools
  are additionally needed for visual review; no MCP dependency.

## Configuration and discovery

Keep paper-specific settings in `.agents/context/paper-model.md`: entry point,
working directory, active files/dependencies, document class, engine, bibliography
backend/files, macro files, custom reference/citation argument semantics, build and
lint commands, log paths, output PDF, figures/tables directories. Existing projects
can add these fields incrementally. The utilities do not parse arbitrary Markdown
or execute discovered recipes; the skill reads configuration and passes explicit
arguments. Plugin JSON seeds initial build facts only; it does not override an
existing paper model.

```bash
python3 scripts/latex_project_map.py --root . --output /tmp/project-map.json
python3 scripts/latex_project_map.py --entry paper.tex --fls build/paper.fls
```

A unique source entry candidate may be selected; multiple candidates remain
unresolved until confirmed. A recorder containing the selected entry and no missing
or newer listed local inputs is preferred as an active-file snapshot. Otherwise a
conservative source walk follows literal inputs. Neither mode expands arbitrary
TeX, resolves all packages/graphics or proves build provenance. Read `limitations`.
Class/engine/backend observations are evidence, not authoritative overrides of
build configuration. Null fields mean unknown. Exit 0 means discovery completed,
not that the project is complete; exit 2 reports invalid input or I/O errors as
JSON on stderr. Use `--help` for every option.

## Build diagnostics

```bash
python3 scripts/latex_diagnostics.py --build --entry paper.tex \
  --build-command 'make paper' --log build/paper.log --pdf build/paper.pdf \
  --chktex paper.tex --output /tmp/build-report.json --summary
# Without a configured build command, with a confirmed engine:
python3 scripts/latex_diagnostics.py --build --entry paper.tex --engine xelatex
# Parse existing logs without claiming a build was executed:
python3 scripts/latex_diagnostics.py --log build/paper.log
```

Paths for source/log/PDF arguments are relative to `--root` (the build working
directory); report/baseline paths are relative to the invocation directory. Build
commands are trusted shell commands, executed only with `--build`; inspect first.
Project commands retain their own engine/backend flags. For fallback, latexmk
reads project configuration and detects the bibliography backend; the recorded
`--backend` must agree with that configuration, not force a conflicting tool.
For fallback only, `--backend none` disables bibliography-tool runs.

JSON schema 1 separates build status/return code, lint status, PDF presence,
categorized findings and limitations. A finding's `file`/`line` are null when the
source location is unknown; `source`/`source_line` identify log evidence instead.
Build output is retained and may contain resolved intermediate-pass warnings;
consult the verified final log before reporting an unresolved issue. The `logs`
array records read/missing status, freshness, and diagnostic count (including zero).
Explicit logs may duplicate output findings. The skill
must inspect wrapped messages and consolidate findings rather than count them as
unique defects. Missing/unchanged logs and mere PDF presence do not prove currency.
Exit codes: 0 processing completed (possibly with warnings or no build); 1 build
failed; 2 input/tool/timeout error (JSON stderr). Do not equate exit 0 with a clean
manuscript. Configured lint commands are run separately by `paper-build`.

`--baseline previous.json` compares identical diagnostic scope only. Without a
compatible report the comparison is NOT COMPARED or fails explicitly; no automatic
baseline updates. Exact evidence/location matching is conservative: line movement
can appear new. Author approval is needed to adopt a baseline. Historical
`lint_diff.py` and lint-baseline.json references are optional project facilities.

## Workflows and harnesses

| Need | Pi | Claude Code project skill |
|---|---|---|
| Discover and record project facts | `/skill:bootstrap-project-context` | `/bootstrap-project-context` |
| Compile and collect diagnostics | `/skill:paper-build` | `/paper-build` |
| Changed-file structure checks | `/skill:latex-structure-audit incremental` | `/latex-structure-audit incremental` |
| Full structural checks | `/skill:latex-structure-audit full` | `/latex-structure-audit full` |
| Selected-page layout review | `/skill:pdf-layout-review pages 2–4` | `/pdf-layout-review pages 2–4` |
| Submission checks | `/skill:pre-submission` | `/pre-submission` |

`diff-review` separates semantic and LaTeX changes. `pre-submission` reuses build
results for full structural validation and offers optional PDF inspection. Neither
adds automatic critique/rewrite loops. Reviewers remain diagnostic-only. Read
[HARNESS.md](../.agents/HARNESS.md) for discovery, tool and delegation fallbacks.

## Install, update, and verify

Both installers distribute the scripts and nested skill resources. Pi uses
canonical `.agents/skills`; Claude/Codex receive real-file mirrors. No symlinks.
Follow [SETUP.md](../SETUP.md) or [plugin setup](plugin-setup.md). Refresh preserves
project context and modified/unowned supporting scripts, reporting conflicts.
Reusable workflow directories remain framework-owned and are replaced on update.

```bash
python3 /path/to/scientific_writing_agent/scripts/scientific_writing_agent.py update --repo-root .
python3 /path/to/scientific_writing_agent/scripts/scientific_writing_agent.py doctor --repo-root .
# Framework developer checks:
python3 -m unittest discover -s tests -v
```

Doctor checks supporting tools, expected nested resources, generated mirror
content, literal workflow/bundled-reference/tool paths, and template consistency when
plugin templates are present. It does not validate arbitrary Markdown links or
paper placeholders. Optional tools are not installation failures. Reload your
harness after updates; interactive skill availability can depend on trust/settings.
