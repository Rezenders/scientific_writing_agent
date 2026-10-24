"""Optional real-tool integration; all generated artifacts stay in temp directories."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / 'tests/fixtures/latex'


@unittest.skipUnless(shutil.which('latexmk') and shutil.which('pdflatex'), 'TeX toolchain unavailable')
class LatexIntegrationTests(unittest.TestCase):
    def build(self, root, fixture, engine='pdflatex', backend='auto'):
        shutil.copytree(FIXTURES / fixture, root, dirs_exist_ok=True)
        command = [sys.executable, str(ROOT / 'scripts/latex_diagnostics.py'), '--root', str(root),
                   '--build', '--entry', 'main.tex', '--engine', engine, '--backend', backend,
                   '--log', 'main.log', '--pdf', 'main.pdf']
        if shutil.which('chktex'):
            command += ['--chktex', 'main.tex']
        result = subprocess.run(command, text=True, capture_output=True, timeout=90)
        self.assertIn(result.returncode, (0, 1), result.stderr)
        return result.returncode, json.loads(result.stdout)

    def test_clean_multifile_build_discovery_and_pdf_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            code, report = self.build(root, 'clean')
            self.assertEqual(code, 0)
            self.assertEqual(report['build_status'], 'pass')
            self.assertEqual(report['pdf_status'], 'present')
            self.assertEqual(report['logs'][0]['diagnostic_count'], 0)
            self.assertEqual(report['logs'][0]['freshness'], 'updated')
            result = subprocess.run([sys.executable, str(ROOT / 'scripts/latex_project_map.py'), '--root', tmp,
                                     '--entry', 'main.tex', '--fls', 'main.fls'], text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            project = json.loads(result.stdout)
            self.assertEqual(project['recorder_status'], 'accepted_snapshot')
            self.assertEqual(project['active_files'], ['macros.tex', 'main.tex', 'section.tex'])
            if shutil.which('pdfinfo') and shutil.which('pdftoppm'):
                info = subprocess.run(['pdfinfo', str(root / 'main.pdf')], capture_output=True, text=True)
                self.assertEqual(info.returncode, 0)
                image = subprocess.run(['pdftoppm', '-f', '1', '-l', '1', '-r', '75', '-png', str(root / 'main.pdf'), str(root / 'page')], capture_output=True)
                self.assertEqual(image.returncode, 0, image.stderr)
                self.assertTrue(list(root.glob('page*.png')))

    @unittest.skipUnless(shutil.which('xelatex') and shutil.which('bibtex'), 'XeLaTeX/BibTeX unavailable')
    def test_xelatex_bibtex(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            code, report = self.build(root, 'bibtex', 'xelatex', 'bibtex')
            self.assertEqual(code, 0, report['build_output'])
            self.assertTrue((root / 'main.bbl').is_file())
            # Earlier build passes may warn; the final log must resolve the key.
            self.assertNotIn('undefined', (root / 'main.log').read_text().lower())

    @unittest.skipUnless(shutil.which('lualatex') and shutil.which('biber'), 'LuaLaTeX/Biber unavailable')
    def test_lualatex_biber(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            code, report = self.build(root, 'biber', 'lualatex', 'biber')
            self.assertEqual(code, 0, report['build_output'])
            self.assertTrue((root / 'main.bbl').is_file())
            self.assertNotIn('undefined', (root / 'main.log').read_text().lower())

    def test_warning_and_fatal_diagnostics(self):
        for fixture in ('warnings', 'fatal'):
            with self.subTest(fixture=fixture), tempfile.TemporaryDirectory() as tmp:
                code, report = self.build(Path(tmp), fixture)
                categories = {d['category'] for d in report['diagnostics']}
                if fixture == 'fatal':
                    self.assertEqual(code, 1)
                    self.assertIn('fatal', categories)
                else:
                    self.assertTrue({'undefined_citation', 'undefined_reference', 'duplicate_label'} <= categories, categories)
