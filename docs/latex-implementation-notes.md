# LaTeX implementation working notes

## Plan and inspection

Canonical workflows remain in `.agents/`; no new agent roles, LSP client, global
configuration, or scientific-writing loop. Reuse recursive copying and existing
build commands. Add two standard-library CLIs, focused diagnostic skills, and
installer checks. Existing untracked user files are out of scope.

Inspection: no generic lint_diff.py or lint-baseline.json exists. Plugin setup
currently regenerates context; this will become seed-only to preserve paper facts.
Adapter existence checks need content checks. Pi has no local mirror here.

## Phase 1 — build diagnostics

Implemented explicit authoritative project command execution and confirmed-engine
latexmk fallback; JSON log extraction, separate ChkTeX status, scoped optional
baseline comparison and CLI error handling. Replaced Makefile assumptions in
paper-build. Three utility tests passed; syntax diagnostics passed (syntax-only).
Actual TeX fixture builds are reserved for final integration.

## Phase 2 — project discovery

Added conservative JSON entry/dependency/macro/bibliography discovery, comment and
verbatim masking, ambiguity reporting, and freshness-checked recorder snapshots.
Extended bootstrap and context fields; no parsing of arbitrary Markdown commands
or silent engine selection. Five utility tests passed, including multi-entry and
recorder cases. Workspace LSP reported no cached diagnostics (not a Python type
check). Source scans explicitly remain incomplete for dynamic TeX.

## Phases 3–5 — structure, safe editing, PDF review

Added a diagnostic-only structure skill with incremental/full modes and a nested
checklist. It reuses compiler diagnostics and available LSP/search rather than
inventing a TeX parser. Added before/after protected-construct inventories and a
separate structural diff ledger to existing writer/review policies. Added optional
PDF inspection using pdfinfo/pdftoppm and actual image tools, with explicit
unavailable/partial-coverage reporting; integrated submission checks.

Phase 3 frontmatter/resource checks passed. Phase 4 diff checks found trailing
blank lines, corrected before continuing; utility tests passed. Phase 5 brings
combined utility/workflow tests to eight passing tests; diff whitespace checks
passed. Workflow tests check contracts/resources, not model review quality.

## Phase 6 — cross-harness execution

Read installed Pi skill/resource documentation: canonical `.agents/skills` is
natively discovered, so no Pi mirror was introduced. Documented existing Claude
project-skill mirrors and portable role execution: supported/authorized subagents
or sequential current-agent role review, honestly labelled. Linked role-using
skills to the shared convention. Eight focused tests and diff checks passed.
Interactive Claude execution remains unverified; no global settings were changed.

## Phase 7 — distribution and ownership

Both installers distribute nested skill resources and the two supporting tools.
Small hash manifests permit upgrades of unmodified installed scripts while
preserving unknown/local modifications with warnings. Plugin context and root
policies are now seed-only; initial build facts are placed in paper-model rather
than duplicated in harness policy. Legacy plugin policies were aligned with the
canonical human-controlled methodology. Doctor checks missing resources/scripts,
stale mirrors, literal tool/resource references, and canonical/template equality.
Regenerated real-file adapters; no symlinks or Pi copies. All 29 tests passed,
including both temporary installation mechanisms, ownership preservation, script
collision/upgrade handling, and intentionally corrupted doctor cases. Doctor OK
on the template repository. Python syntax checks passed; no type checker claimed.

## Phase 8 — documentation and final integration

Added a single LaTeX support guide; linked README/SETUP and updated plugin
ownership instructions and its setup skill. New plugin configuration leaves
entry/build/PDF settings unset rather than assuming main.tex or make targets.

Real-tool tests cover pdfLaTeX multi-file compilation, XeLaTeX + BibTeX,
LuaLaTeX + Biber, undefined citations/references, duplicate labels, fatal errors,
ChkTeX, recorder discovery, and PDF rendering. These exposed file-line-formatted
undefined-command diagnostics, fixed with a regression test. Final-log metadata
now distinguishes a clean final log from transient earlier-pass warnings in raw
build output. ChkTeX return codes and Error-level diagnostics are tracked
separately from compilation, with a regression test. Doctor's expanded literal-path checking initially misclassified a
directory reference; corrected to check existence rather than file-only status.

An end-to-end temporary paper installation successfully ran the installed tools,
compiled the clean fixture, discovered all three active files, passed doctor,
and rendered physical PDF page 1 at 120 dpi. The image was actually viewed: text,
reference and equation were visible without clipping on that page. This is only
a simple one-page smoke test, not evidence of general layout defect detection.

Final validation: complete unittest suite (37 tests), doctor, canonical/template
and generated-adapter equality, and diff whitespace checks. Interactive Pi/Claude
command execution was not launched; Pi discovery was confirmed from installed
documentation and this session's existing canonical skill paths, and generated
Claude skill files/frontmatter were verified. TexLab reported the intended bad
fixture diagnostics; Python checks were syntax-only. No Git commits, global tool
configuration, or changes to the two pre-existing untracked user files.

Remaining limits: conservative source scanning cannot expand arbitrary TeX;
log extraction does not fully reconstruct TeX's file stack or wrapped diagnostics;
structural checks use existing tools plus agent inspection, not a complete parser;
visual findings require actual image viewing. Configured build/lint recipes and
backend agreement still require project evidence. Exact baseline matching may
classify moved warnings as new. Supporting-script conflicts require manual merge.
