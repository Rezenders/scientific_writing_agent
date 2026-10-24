# Setup Checklist

Follow these steps when adding the scientific-writing workflow to an existing paper project.

## Recommended install

From anywhere, run the conservative installer against your paper repository:

```bash
python3 /path/to/scientific_writing_agent/scripts/scientific_writing_agent.py install \
  --repo-root /path/to/your-paper-repo
```

Then validate the installation:

```bash
python3 /path/to/scientific_writing_agent/scripts/scientific_writing_agent.py doctor \
  --repo-root /path/to/your-paper-repo
```

What this does:

- installs `.agents/` as the canonical workflow layer;
- copies `.agents/agents` and `.agents/skills` into the paper repository by default;
- creates local starter templates under `.agents/context/` without overwriting existing context files;
- creates Claude/Codex adapter directories as generated file mirrors;
- appends a short `.agents/` policy block to `AGENTS.md` and `CLAUDE.md` instead of replacing existing project policy.

Symlinks are not used because Overleaf does not support them. The installer creates real files for both `.agents/` and harness adapter directories.

To refresh reusable workflows later without overwriting project-specific context:

```bash
python3 /path/to/scientific_writing_agent/scripts/scientific_writing_agent.py update \
  --repo-root /path/to/your-paper-repo
```

## Harness layout

- `.agents/` is canonical.
- `.claude/`, `.codex/`, and `.pi/` are adapters only.
- Prefer generated mirrors; do not maintain divergent hand-edited copies of agent and skill instructions.
- Keep plugin and marketplace metadata if your harness uses it.

## Project-specific customization

After installation, either run the `bootstrap-project-context` skill or manually fill in the context templates under `.agents/context/`.

Use `bootstrap-project-context` when you want the agent to inspect the repository, ask a minimal questionnaire, and propose context-file updates for approval.

Manual checklist:

1. `manuscript-context.md` — compact index and active manuscript entry point.
2. `paper-model.md` — section map, build commands, validation commands, implementation references.
3. `terminology.md` — canonical terms, acronyms, macros, and distinctions.
4. `contributions.md` — approved contribution statements and narrative commitments.
5. `evaluation-claims.md` — evidence-backed result claims and limits.
6. `claim-ledger.md` — high-risk claims with evidence and qualifications.
7. `do-not-say.md` — prohibited overclaims and fragile phrasings.
8. `reviewer-contracts.md` and `open-findings.md` — active review-response and diagnostic state.

Use placeholders such as `<PROJECT_NAME>`, `<MAIN_TEX>`, `<SECTION_FILE>`, `<KEY_MACRO>`, `<IMPLEMENTATION_REFERENCE>`, and `<EVALUATION_CLAIM>` until paper-specific facts are known.

## Optional grammar preferences

`scientific-grammar-review` and its nested reference are installed with the other
skills and mirrored into Claude/Codex adapter directories. Configure author choices
in `.agents/context/style-preferences.md`; these are separate from grammatical
rules. For example, change semicolons from `allowed` to `avoid` for proposed prose.
The conservative installer and plugin setup seed this file only when missing;
updates and regeneration preserve an existing copy. All existing `.agents/context/`
files and root policies are now preserved by plugin refresh too. Explicit task instructions
and technical precision take precedence over preferences.

Run `/scientific-grammar-review` (Codex: `$scientific-grammar-review`) with a target,
line range, and optional `Mode: detailed`. Findings remain proposals until the
author accepts them through the existing writing workflow.

## Build and validation setup

Record the project commands in `.agents/context/paper-model.md`:

```bash
<BUILD_COMMAND>
<LINT_COMMAND>
<OPTIONAL_DIFF_LINT_COMMAND>
```

Examples only, when the project actually provides these targets:

```bash
make pdf
make lint
make lint-diff
```

The `paper-build`, `pre-submission`, and review skills read this context rather than assuming a fixed LaTeX layout.

## Optional memory bootstrap

After the `.agents/context/` files are populated, you may run `bootstrap-memory` if your harness uses agent memory files. Do not use `bootstrap-memory` as the initial questionnaire; it assumes the core project context is already known or inferable.

## Writing workflow rule

For substantive drafting or rewriting, preserve this sequence:

1. explicit passage contract;
2. optional argument plan;
3. one main draft;
4. read-only diagnostic review;
5. human approval of findings;
6. one targeted revision;
7. final diff, consistency, and build check.

Reviewer and critic agents diagnose only. They do not rewrite, and their findings should not be passed to the writer until a human accepts them.

## Plugin bootstrap alternative

The repo-local plugin script remains available for projects that want generated files from `.scientific-writing.json`:

```bash
python3 plugins/scientific-writing/scripts/setup_paper_project.py --repo-root .
```

Plugin refresh updates reusable workflows and regenerates adapters, preserving
existing context and root policies. Edit paper facts in `.agents/context/`; JSON
build settings seed `paper-model.md` only on first installation. Existing projects
need not regenerate configuration. Add optional LaTeX fields from the current
paper-model template as needed. Review local changes before updating reusable
workflows, which are still replaced by the established update mechanism.

## LaTeX tools and updates

See [LaTeX support](docs/latex-support.md) for CLI examples and tool requirements.
The installers supply `scripts/latex_diagnostics.py` and `scripts/latex_project_map.py`.
Modified or unowned scripts are preserved with a warning; merge them manually,
then rerun doctor. The `.agents/latex-tools.json` hash manifest tracks only these
framework scripts, not manuscript state. Do not edit it to bypass a conflict.
Pi discovers `.agents/skills` directly; no `.pi/skills` copy is generated. Reload
skills after updates. Claude Code uses the generated `.claude/skills` mirrors.
