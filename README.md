# scientific-writing-agent

Reusable AI-assisted workflows for writing, reviewing, and revising LaTeX research
papers in Pi, Claude Code, and Codex. Install them into an existing manuscript
repository to add structured scientific-writing assistance without replacing its
LaTeX template or build system.

Use the workflows to:

- **Write and revise:** plan arguments and draft evidence-bounded passages.
- **Review:** check scientific support, terminology, grammar, and
  implementation-dependent claims.
- **Validate:** check LaTeX structure, builds, and selected rendered pages.
- **Prepare submissions:** audit the manuscript and develop responses to reviewers.

Authors control substantive revisions. Reviewers diagnose rather than rewrite,
and manuscript edits require author approval.

## Contents

- [Installation and setup](#installation-and-setup)
- [Usage](#usage)
- [Available workflows](#available-workflows)
- [How the workflows operate](#how-the-workflows-operate)
- [Repository structure](#repository-structure)
- [Advanced: LaTeX tools](#advanced-latex-tools)
- [Maintenance and verification](#maintenance-and-verification)

## Installation and setup

### Prerequisites

- Python 3.10+.
- A local checkout of this repository.
- A target LaTeX manuscript repository.
- Pi, Claude Code, or Codex to run the workflows.

A TeX toolchain is needed for manuscript compilation, not for installing the
workflows. Other validation tools are optional, see [LaTeX tools](#advanced-latex-tools).

### Install and verify

Run the installer from your local checkout, specifying the target paper repository:

```bash
python3 /path/to/scientific_writing_agent/scripts/scientific_writing_agent.py install --repo-root /path/to/paper
python3 /path/to/scientific_writing_agent/scripts/scientific_writing_agent.py doctor --repo-root /path/to/paper
```

Installation copies the reusable workflows and supporting LaTeX scripts, seeds
project context under `.agents/context/`, and generates harness adapters. It
creates `AGENTS.md` and `CLAUDE.md` policy files if needed, or appends a short policy
block to existing files.

### Initialize project context

Run `bootstrap-project-context` before writing or review work. It inspects the
manuscript and proposes project-specific facts for your approval, including
terminology, contribution scope, evidence boundaries, and validation commands.
See [Usage](#usage) for each harness's invocation syntax.

### Update

After updating your local checkout of this repository, run:

```bash
python3 /path/to/scientific_writing_agent/scripts/scientific_writing_agent.py update --repo-root /path/to/paper
python3 /path/to/scientific_writing_agent/scripts/scientific_writing_agent.py doctor --repo-root /path/to/paper
```

Updates replace reusable workflows and regenerate Claude/Codex adapters, preserving
existing context and root policies. Review local workflow edits before updating.
Supporting LaTeX scripts update only if unmodified since installation; modified or
unowned collisions are preserved with warnings for manual merging. The
`.agents/latex-tools.json` hash manifest tracks these scripts, not manuscript state.
Do not edit it to bypass a conflict.

## Usage

Invoke a skill from the paper repository using your harness's syntax:

| Harness | Invocation | Skill source |
|---|---|---|
| Pi | `/skill:section-review` | `.agents/skills/` |
| Claude Code | `/section-review` | `.claude/skills/` |
| Codex | `$section-review` | `.agents/skills/` |

Replace `section-review` with the desired skill name. Start with
`bootstrap-project-context` for a newly installed project, then choose a task from
[Available workflows](#available-workflows).

Supply the target file or passage, relevant neighboring context, and the desired
outcome or specific concern. For example, in Claude Code:

```text
/section-review
Target: method.tex — Section 3
Neighboring sections: background.tex, evaluation.tex
Focus: claim support and terminology consistency
```

Review workflows return diagnostic findings rather than rewriting the manuscript.
Decide which findings to accept before requesting edits.

For drafting or substantive rewriting, use `write-to-intent` to establish an
explicit passage contract before producing a draft. Review the proposed scope and
constraints, approve any findings selected for revision, and approve manuscript
edits before they are applied. Finish with the relevant consistency and build
checks. See [How the workflows operate](#how-the-workflows-operate) for the
controlled drafting sequence.

## Available workflows

### Project setup

| Skill | Purpose |
|---|---|
| `bootstrap-project-context` | Establish author-approved project context after installation. |

### Planning and drafting

| Skill | Purpose |
|---|---|
| `argument-plan` | Plan a passage's argument without drafting prose. |
| `write-to-intent` | Draft or substantially rewrite from a passage contract. |
| `technical-paragraph-rewrite` | Verify implementation-dependent claims before drafting. |

### Focused revision and review

| Skill | Purpose |
|---|---|
| `address-reviewer-comment` | Develop one controlled revision for a targeted comment. |
| `scientific-claim-tightening` | Bound high-risk claims to the available evidence. |
| `scientific-grammar-review` | Diagnose grammar and syntactic ambiguity; optional detailed explanations. |
| `diff-review` | Review introduced or worsened issues in changed passages. |
| `section-review` | Review a section's science and manuscript consistency. |

Grammar diagnosis distinguishes grammatical errors, clarity problems, and style
preferences. It does not add a mandatory review pass or automatically rewrite text.
Author preferences in `.agents/context/style-preferences.md` cannot override
scientific precision.

### Manuscript validation

| Skill | Purpose |
|---|---|
| `full-manuscript-audit` | Audit scientific content across the active manuscript. |
| `paper-build` | Run configured build/lint checks, with documented fallbacks and unavailable-check reporting. |
| `latex-structure-audit` | Diagnose structural risks in incremental or full mode. |
| `pdf-layout-review` | Inspect selected rendered pages when image viewing is available. |
| `find-annotations` | Inventory open manuscript annotations. |

### Submission and collaboration

| Skill | Purpose |
|---|---|
| `pre-submission` | Run final submission checks, reusing verified current audit results where appropriate. |
| `response-to-reviewers` | Propose a response letter and per-comment manuscript edits. |
| `sync-remote` | Synchronize with a remote using explicit staging and conflict checks. |

## How the workflows operate

Substantive drafting and rewriting follow an author-controlled sequence:

1. Establish an explicit passage contract defining intent, scope, and constraints.
2. Optionally plan the argument for complex passages.
3. Produce one primary draft.
4. Run read-only diagnostic review when needed.
5. Ask the author to accept, reject, or modify findings.
6. Perform at most one targeted revision from accepted findings.
7. Run final diff, consistency, and build checks.

Reviewer findings are not automatically fed into a rewrite loop. Reviewers and
critics diagnose only; the author decides which findings should lead to changes.

### Roles

Role mandates and report requirements are defined in `.agents/agents/`:

| Role | Mandate |
|---|---|
| `writer` | One evidence-bounded draft or author-controlled revision. |
| `scientific-paper-reviewer` | Scientific support, scope, and technical correctness. |
| `consistency-auditor` | Alignment with established manuscript definitions and claims. |
| `argument-reviewer` | Inferential structure and passage-contract satisfaction. |
| `prose-reviewer` | Expression-level clarity and economy after scientific content is settled. |
| `paper-implementation-checker` | Read-only verification against associated implementation evidence. |

Role files are instructions, not proof of registered executable subagents.
Workflows use supported, authorized delegation or sequential role-based review;
the latter is not presented as independent review.

## Repository structure

```text
.agents/
  skills/              Canonical manuscript workflows
  agents/              Shared role instructions
  context/             Manuscript-specific context and guardrails
  latex-safe-editing.md Protected constructs and editing rules
.claude/               Generated Claude adapters and harness settings
.codex/                Generated Codex adapters and harness settings
scripts/               Installer and supporting LaTeX tools
tests/                 Automated checks
```

The canonical instructions live in `.agents/`. Harness adapters are generated
copies, not independent workflows. Adapters use real files for Overleaf
portability. Pi and current Codex discover `.agents/skills/` directly; no Pi skill
mirror is needed. Keep harness-specific settings in the appropriate harness
directory rather than duplicating workflow instructions.

## Advanced: LaTeX tools

`paper-build` runs the project's configured build and lint commands. Supporting
scripts also provide source discovery and structured diagnostics:

```bash
# Discover entry candidates and conservative dependencies:
python3 scripts/latex_project_map.py --root . --output /tmp/project-map.json

# Run an inspected project recipe and collect diagnostics:
python3 scripts/latex_diagnostics.py --build --entry paper.tex \
  --build-command 'make paper' --log build/paper.log --pdf build/paper.pdf \
  --chktex paper.tex --output /tmp/build-report.json --summary
```

Compilation requires the project's TeX toolchain. ChkTeX, TexLab/LSP, and Poppler's
`pdfinfo`/`pdftoppm` are optional. No global LSP client or MCP dependency is installed.

Inspect build recipes before executing them. A completed diagnostic report does
not necessarily mean a successful build or a clean manuscript, and an existing
PDF does not prove a current build. Visual review requires actually viewing
rendered pages, not merely generating images.

<details>
<summary>Detailed LaTeX tool reference</summary>

The project TeX toolchain is needed for compilation, but not for source discovery
or parsing captured logs. `paper-build` runs the configured build and lint commands;
`latexmk` is a fallback only when no build command exists and the engine is confirmed.
ChkTeX, TexLab/LSP, and Poppler's `pdfinfo`/`pdftoppm` are optional. Visual review
additionally requires actually viewing images; rendering alone is not inspection.
No global LSP client or MCP dependency is installed.

### Commands

Run these commands from the manuscript repository after installation:

```bash
# Discover entry candidates and conservative dependencies:
python3 scripts/latex_project_map.py --root . --output /tmp/project-map.json
# Use a confirmed entry and a recent recorder snapshot:
python3 scripts/latex_project_map.py --entry paper.tex --fls build/paper.fls

# Run an inspected project recipe and collect diagnostics:
python3 scripts/latex_diagnostics.py --build --entry paper.tex \
  --build-command 'make paper' --log build/paper.log --pdf build/paper.pdf \
  --chktex paper.tex --output /tmp/build-report.json --summary
# Fallback with a confirmed engine:
python3 scripts/latex_diagnostics.py --build --entry paper.tex --engine xelatex
# Parse existing logs without claiming a build was executed:
python3 scripts/latex_diagnostics.py --log build/paper.log
```

Use `--help` for all options. Source/log/PDF paths are relative to `--root` (the
build working directory); report/baseline paths are relative to the invocation
directory. Build recipes are trusted shell commands, executed only with `--build`;
inspect them first. Project engine/backend flags remain authoritative. For the
fallback, the declared bibliography backend must agree with latexmk configuration;
`--backend none` disables bibliography-tool runs.

### Discovery limitations and exit codes

Discovery cannot expand arbitrary TeX or prove complete build provenance. Ambiguous
entries and dynamic dependencies remain unresolved. Recorder snapshots require
freshness/provenance checks; inspect each report's limitations. Discovery exits
0 on completion and 2 on invalid input or I/O errors.

### Interpreting diagnostics

Diagnostics JSON separates build, lint, PDF presence, and findings. Exit 0 means
processing completed, not that the manuscript is clean; 1 means build failure;
2 means input/tool/timeout error. Configured lint recipes run separately through
`paper-build`. Missing source locations remain null. Raw output may include resolved
intermediate-pass warnings or duplicate log findings: inspect the current final
log and consolidate evidence. An existing PDF does not prove a current build.

`--baseline previous.json` compares identical diagnostic scopes without updating
the baseline. Line movement can appear new. Adopting a baseline requires author
approval. Structural review supplements compiler/LSP evidence; it is not a complete
TeX parser. Layout findings apply only to pages actually viewed.

</details>

## Maintenance and verification

For workflow development, edit canonical `.agents/` instructions first, then
regenerate adapters. Preserve harness-specific settings, trust files, and model
configuration. Root policies and operational skills are executable instructions,
not separate user guides; `README.md` is the user documentation.

Run the repository checks:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/scientific_writing_agent.py doctor --repo-root .
```

Doctor checks installed resources, supporting scripts, adapter content,
and literal workflow paths. It does not validate arbitrary
Markdown links, manuscript placeholders, or model review quality. Unavailable
optional tools and interactive harness behavior must be reported separately.
