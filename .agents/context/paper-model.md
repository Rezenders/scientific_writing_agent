# Paper Model Template

## Repository Layout

- Entry point: `<MAIN_TEX>`
- Sections directory: `<SECTIONS_DIR>`
- Bibliography: `<BIB_FILE>`
- Macros/configuration: `<MACROS_OR_CONFIG_FILE>`
- Figures/tables: `<FIGURE_DIR>`, `<TABLE_DIR>`
- Editorial/review material: `<EDITORIAL_DIR>`

## Section Map

| File | Role |
|---|---|
| `<SECTION_FILE>` | `<SECTION_ROLE>` |
| `<SECTION_FILE>` | `<SECTION_ROLE>` |

## LaTeX Configuration (optional; confirm from repository evidence)

- Build working directory: repository root unless documented otherwise.
- Entry-point candidates and selected entry: `<MAIN_TEX>`; do not choose by filename alone.
- Document class: `<DOCUMENT_CLASS>`
- TeX engine: `<TEX_ENGINE>` (unknown until confirmed; do not assume pdfLaTeX).
- Bibliography backend: `<BIBLIOGRAPHY_BACKEND>` (BibTeX / Biber / none).
- Bibliography files: `<BIB_FILES>`
- Active files and dependency evidence: `<PROJECT_MAP_OR_FILE_LIST>`
- Recorder path and build provenance, if available: `<FLS_PATH>`
- Macro definition files and important commands: `<MACRO_FILES_AND_COMMANDS>`
- Custom citation/reference commands and argument meanings: `<CUSTOM_COMMANDS>`
- Protected constructs for prose edits: equations, labels, citation/reference keys,
  macro names/arguments, environments, input/include paths unless authorized.
- Actual build log paths: `<LOG_PATHS>` (including custom output directories).
- Optional diagnostic baseline: none until explicitly established by the author.

`scripts/latex_project_map.py` produces evidence, not a complete TeX dependency
parser. Record unresolved dynamic inputs and ambiguous candidates explicitly.
These fields may be added incrementally to existing paper models; they need not
be regenerated. Commands below are authoritative, including engine/backend flags.

## Validation Commands

```bash
<BUILD_COMMAND>
<LINT_COMMAND>
<OPTIONAL_DIFF_LINT_COMMAND>
```

Expected output: `<PDF_OR_ARTIFACT_PATH>`

## Implementation References

Use implementation files as read-only ground truth when manuscript claims depend on them.

| What to verify | Where to look |
|---|---|
| `<TYPE_OR_API>` | `<IMPLEMENTATION_REFERENCE>` |
| `<RUNTIME_BEHAVIOR>` | `<IMPLEMENTATION_REFERENCE>` |
| `<EXPERIMENT_SCRIPT_OR_DATA>` | `<IMPLEMENTATION_REFERENCE>` |

## High-Risk Interfaces

- `<INTERFACE_OR_DATA_STRUCTURE>` — easy to misstate because `<REASON>`.
- `<RUNTIME_BEHAVIOR>` — verify before rewriting implementation-dependent prose.
