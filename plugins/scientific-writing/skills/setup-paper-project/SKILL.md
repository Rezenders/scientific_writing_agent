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

3. Inspect configuration before rerunning the command. Existing `.agents/context/`
   and root policies are preserved: update paper facts there explicitly rather
   than expecting JSON changes to regenerate existing context.
4. Report which managed files were created or refreshed.
5. Highlight remaining placeholders and note that implementation-checker outputs are skipped when `implementation.enabled` is `false`.

## Constraints

- This workflow updates the current repository in place.
- Treat `.scientific-writing.json` as user-owned.
- Seed `AGENTS.md`, `CLAUDE.md`, and `.agents/context/*` only when missing; preserve existing project facts and policies.
- Reusable `.agents/agents`, `.agents/skills`, `.agents/HARNESS.md` and generated Claude/Codex mirrors are framework-managed.
- Supporting LaTeX scripts update only if unmodified since installation; report preserved collisions for manual merging.
- No `.pi/skills` mirror is needed: Pi discovers canonical skills directly.
