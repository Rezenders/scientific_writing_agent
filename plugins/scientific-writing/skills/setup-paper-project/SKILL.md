---
name: setup-paper-project
description: Set up or refresh the scientific-writing configuration for the current repository from `.scientific-writing.json`.
---

# Setup Paper Project

Use this workflow when the current repository should be configured or refreshed for a specific scientific paper.

## Steps

1. Inspect `.scientific-writing.json` in the current repository root.
2. If it does not exist, run:

```bash
python3 plugins/scientific-writing/scripts/setup_paper_project.py --repo-root .
```

3. Inspect installation settings before rerunning: optional `paper.entrypoint`,
   `build.pdf_command`, `build.lint_command`, `build.output_pdf`, and
   `implementation.enabled`. Legacy scientific-content fields are ignored.
   Existing `.agents/context/` and root policies are preserved. Establish paper
   facts with `bootstrap-project-context`, not JSON regeneration.
4. Report which managed files were created or refreshed.
5. Highlight remaining placeholders and note that implementation-checker outputs are skipped when `implementation.enabled` is `false`.

## Constraints

- This workflow updates the current repository in place.
- Treat `.scientific-writing.json` as user-owned.
- Seed `AGENTS.md`, `CLAUDE.md`, and `.agents/context/*` only when missing; preserve existing project facts and policies.
- Reusable `.agents/agents`, `.agents/skills`, `.agents/HARNESS.md`,
  `.agents/latex-safe-editing.md`, and generated Claude/Codex mirrors are framework-managed.
- Supporting LaTeX scripts update only if unmodified since installation; report preserved collisions for manual merging.
- No `.pi/skills` mirror is needed: Pi discovers canonical skills directly.
