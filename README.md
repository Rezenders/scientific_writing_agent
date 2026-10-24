# scientific-writing-agent

Shared scientific-writing workflows for LaTeX manuscripts in Pi, Claude Code,
and Codex. The canonical instructions live in `.agents/`; harness adapters are
generated copies, not independent workflows.

Drafting uses an author-approved passage contract, one primary draft, diagnostic
review, human-selected findings, and at most one controlled revision. Reviewers
diagnose rather than rewrite. Manuscript edits require author approval.

## Install and update

Requires Python 3.10+. From a local checkout of this repository:

```bash
python3 /path/to/scientific_writing_agent/scripts/scientific_writing_agent.py install --repo-root /path/to/paper
python3 /path/to/scientific_writing_agent/scripts/scientific_writing_agent.py doctor --repo-root /path/to/paper
# Later:
python3 /path/to/scientific_writing_agent/scripts/scientific_writing_agent.py update --repo-root /path/to/paper
```

Installation seeds project context under `.agents/context/` and appends a short
policy block to existing `AGENTS.md` and `CLAUDE.md`. Run `bootstrap-project-context`
after installation to inspect the manuscript and propose project facts for approval.

Updates replace reusable workflows and regenerate Claude/Codex adapters, preserving
existing context and root policies. Review local workflow edits before updating.
Supporting LaTeX scripts update only if unmodified since installation; modified or
unowned collisions are preserved with warnings for manual merging. The
`.agents/latex-tools.json` hash manifest tracks these scripts, not manuscript state.
Do not edit it to bypass a conflict.

Adapters use real files for Overleaf portability. Pi and current Codex discover
`.agents/skills/` directly; no Pi skill mirror is needed. Reload or restart your
harness after updates. Discovery can depend on version, trust, and resource settings.

### Optional plugin installation

The plugin is an alternative setup entry point, not a requirement for the workflows.
In Claude Code:

```text
/plugin marketplace add https://github.com/Rezenders/scientific_writing_agent.git
/plugin install scientific-writing@scientific-writing-agent
```

Invoke the installed plugin's `setup-paper-project` skill. The repository also
includes Codex plugin metadata and a local marketplace registration under
`.agents/plugins/marketplace.json`.

The bundled setup script can be run directly from a checkout:

```bash
python3 plugins/scientific-writing/scripts/setup_paper_project.py --repo-root /path/to/paper
```

It uses `.scientific-writing.json` only for optional initial entry/build/PDF values
and `implementation.enabled`. Paper facts belong in `.agents/context/`, not JSON.
Existing context and root policies are seed-only and preserved on reruns; changing
JSON does not regenerate them. Reusable workflows and adapters are refreshed.
Legacy unused JSON fields are ignored. Disabling implementation support removes
the generated implementation-checker role, not the implementation-related skills.

## Use

| Harness | Invocation | Skill source |
|---|---|---|
| Pi | `/skill:section-review` | `.agents/skills/` |
| Claude Code | `/section-review` | `.claude/skills/` |
| Codex | `$section-review` | `.agents/skills/` |

Supply the target file/passage, neighboring context, and any specific concern.
For example, in Claude Code:

```text
/section-review
Target: method.tex — Section 3
Neighboring sections: background.tex, evaluation.tex
Focus: claim support and terminology consistency
```

Role files are instructions, not proof of registered executable subagents.
Workflows use supported, authorized delegation or sequential role-based review;
the latter is not presented as independent review.

### Skills

| Skill | Purpose |
|---|---|
| `bootstrap-project-context` | Establish author-approved project context after installation. |
| `argument-plan` | Plan a passage's argument without drafting prose. |
| `write-to-intent` | Draft or substantially rewrite from a passage contract. |
| `address-reviewer-comment` | Develop one controlled revision for a targeted comment. |
| `technical-paragraph-rewrite` | Verify implementation-dependent claims before drafting. |
| `scientific-claim-tightening` | Bound high-risk claims to the available evidence. |
| `scientific-grammar-review` | Diagnose grammar and syntactic ambiguity; optional detailed explanations. |
| `diff-review` | Review introduced or worsened issues in changed passages. |
| `section-review` | Review a section's science and manuscript consistency. |
| `full-manuscript-audit` | Audit scientific content across the active manuscript. |
| `paper-build` | Run configured build/lint checks, with documented fallbacks and unavailable-check reporting. |
| `latex-structure-audit` | Diagnose structural risks in incremental or full mode. |
| `pdf-layout-review` | Inspect selected rendered pages when image viewing is available. |
| `find-annotations` | Inventory open manuscript annotations. |
| `pre-submission` | Run final submission checks, reusing verified current audit results where appropriate. |
| `response-to-reviewers` | Propose a response letter and per-comment manuscript edits. |
| `sync-remote` | Synchronize with a remote using explicit staging and conflict checks. |

Grammar diagnosis distinguishes grammatical errors, clarity problems, and style
preferences. It does not add a mandatory review pass or automatically rewrite text.
Author preferences in `.agents/context/style-preferences.md` cannot override
scientific precision.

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

## LaTeX tools

The project TeX toolchain is needed for compilation, but not for source discovery
or parsing captured logs. `paper-build` runs the configured build and lint commands;
`latexmk` is a fallback only when no build command exists and the engine is confirmed.
ChkTeX, TexLab/LSP, and Poppler's `pdfinfo`/`pdftoppm` are optional. Visual review
additionally requires actually viewing images; rendering alone is not inspection.
No global LSP client or MCP dependency is installed.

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

Discovery cannot expand arbitrary TeX or prove complete build provenance. Ambiguous
entries and dynamic dependencies remain unresolved. Recorder snapshots require
freshness/provenance checks; inspect each report's limitations. Discovery exits
0 on completion and 2 on invalid input or I/O errors.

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

## Maintenance and verification

Edit canonical `.agents/` instructions first, then regenerate adapters and plugin
assets. Root policies and operational skills are executable instructions, not
separate user guides. `README.md` is the user documentation.

```bash
python3 -m unittest discover -s tests -v
python3 scripts/scientific_writing_agent.py doctor --repo-root .
```

Doctor checks installed resources, supporting scripts, adapter content, literal
workflow paths, and packaged-template consistency. It does not validate arbitrary
Markdown links, manuscript placeholders, or model review quality. Unavailable
optional tools and interactive harness behavior must be reported separately.
