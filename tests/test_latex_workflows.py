"""Policy/resource contract checks; not a substitute for human workflow evaluation."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class LatexWorkflowTests(unittest.TestCase):
    def test_structure_skill_is_diagnostic_and_resource_exists(self):
        directory = ROOT / '.agents/skills/latex-structure-audit'
        text = (directory / 'SKILL.md').read_text()
        for phrase in ('Incremental', 'Full', 'paper-build', 'verification status', 'Do not fix'):
            self.assertIn(phrase, text)
        self.assertTrue((directory / 'references/checklist.md').is_file())

    def test_safe_editing_and_human_gates_remain(self):
        policy = (ROOT / 'AGENTS.md').read_text()
        self.assertIn('LaTeX-safe editing', policy)
        procedure = (ROOT / '.agents/latex-safe-editing.md').read_text()
        self.assertIn('.agents/latex-safe-editing.md', policy)
        self.assertIn('Before editing, inspect', procedure)
        self.assertIn('human to accept, reject, or modify findings', policy)
        self.assertIn('at most one targeted revision', policy)
        self.assertIn('@AGENTS.md', (ROOT / 'CLAUDE.md').read_text())
        for path in ('.agents/agents/writer.md', '.agents/skills/write-to-intent/SKILL.md'):
            text = (ROOT / path).read_text()
            self.assertIn('LaTeX-safe editing', text)
            self.assertIn('protected', text)
            self.assertIn('`.agents/latex-safe-editing.md`', text)
            self.assertIn('one', text)
            self.assertNotIn('Before editing, identify the exact passage', text)
        text = (ROOT / '.agents/skills/diff-review/SKILL.md').read_text()
        self.assertIn('LaTeX Structural Diff', text)
        self.assertIn('unverified', text)

    def test_submission_reuse_requires_scope_currency_and_findings(self):
        text = (ROOT / '.agents/skills/pre-submission/SKILL.md').read_text()
        for phrase in ('Checks 3–5', 'content snapshots/hashes', 'uncommitted work',
                       'If provenance or coverage', 'rerun the check',
                       'Never reuse an unverified result',
                       'Build and full structural checks remain', 'unresolved findings'):
            self.assertIn(phrase, text)
        audit = (ROOT / '.agents/skills/full-manuscript-audit/SKILL.md').read_text()
        for phrase in ('critical and major defects', 'Reusable Check Results',
                       'Coverage and Provenance', 'UNVERIFIED'):
            self.assertIn(phrase, audit)
        self.assertNotIn('critical issues only', audit)

    def test_context_has_single_build_authority(self):
        index = (ROOT / '.agents/context/manuscript-context.md').read_text()
        for placeholder in ('<MAIN_TEX>', '<BUILD_COMMAND>', '<SECTION_FILE_LIST>'):
            self.assertNotIn(placeholder, index)
        model = (ROOT / '.agents/context/paper-model.md').read_text()
        self.assertEqual(model.count('<MAIN_TEX>'), 1)
        self.assertEqual(model.count('<BUILD_COMMAND>'), 1)
        self.assertNotIn('<BIB_FILE>', model)

    def test_prose_review_is_separate_from_scientific_review(self):
        for name in ('section-review', 'diff-review', 'full-manuscript-audit'):
            text = (ROOT / f'.agents/skills/{name}/SKILL.md').read_text()
            self.assertIn('prose-reviewer', text)
            self.assertNotIn('local Codex review agents', text)
        section = (ROOT / '.agents/skills/section-review/SKILL.md').read_text()
        self.assertNotIn('- paragraph flow', section)
        self.assertIn("role's scientific-content mandate", section)

    def test_readme_is_the_only_user_guide_and_lists_current_workflows(self):
        readme = (ROOT / 'README.md').read_text()
        self.assertFalse((ROOT / 'SETUP.md').exists())
        self.assertFalse((ROOT / 'docs').exists())
        for stale in ('bootstrap-memory', 'Adapting to your project',
                      'Each agent maintains a persistent memory', 'SETUP.md', 'docs/'):
            self.assertNotIn(stale, readme)
        for skill in (ROOT / '.agents/skills').iterdir():
            if skill.is_dir():
                self.assertIn(f'`{skill.name}`', readme)
        for role in (ROOT / '.agents/agents').glob('*.md'):
            self.assertIn(f'`{role.stem}`', readme)

    def test_pdf_review_requires_actual_images(self):
        text = (ROOT / '.agents/skills/pdf-layout-review/SKILL.md').read_text()
        for phrase in ('pdfinfo', 'pdftoppm', 'VISUAL INSPECTION NOT PERFORMED', 'visual judgment', 'physical PDF page'):
            self.assertIn(phrase, text)
        text = (ROOT / '.agents/skills/pre-submission/SKILL.md').read_text()
        self.assertIn('latex-structure-audit', text)
        self.assertIn('pdf-layout-review', text)
        self.assertIn('Optional PDF', text)
