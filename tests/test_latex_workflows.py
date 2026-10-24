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
        for path in ('AGENTS.md', 'CLAUDE.md', '.agents/agents/writer.md', '.agents/skills/write-to-intent/SKILL.md'):
            text = (ROOT / path).read_text()
            self.assertIn('LaTeX-safe editing', text)
            self.assertIn('protected', text)
            self.assertIn('one', text)
        text = (ROOT / '.agents/skills/diff-review/SKILL.md').read_text()
        self.assertIn('LaTeX Structural Diff', text)
        self.assertIn('unverified', text)

    def test_pdf_review_requires_actual_images(self):
        text = (ROOT / '.agents/skills/pdf-layout-review/SKILL.md').read_text()
        for phrase in ('pdfinfo', 'pdftoppm', 'VISUAL INSPECTION NOT PERFORMED', 'visual judgment', 'physical PDF page'):
            self.assertIn(phrase, text)
        text = (ROOT / '.agents/skills/pre-submission/SKILL.md').read_text()
        self.assertIn('latex-structure-audit', text)
        self.assertIn('pdf-layout-review', text)
        self.assertIn('Optional PDF', text)
