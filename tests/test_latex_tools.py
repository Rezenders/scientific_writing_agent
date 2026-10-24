import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class DiagnosticsTests(unittest.TestCase):
    def test_categories_and_unknown_locations(self):
        tool = load('latex_diagnostics')
        text = """! Undefined control sequence.
LaTeX Warning: Citation `absent' on page 1 undefined on input line 5.
LaTeX Warning: Reference `missing' on page 1 undefined on input line 6.
LaTeX Warning: Label `repeat' multiply defined.
Package hyperref Warning: Token not allowed
Overfull \\hbox (10pt too wide)
Underfull \\vbox (badness 10000)
main.tex:9: LaTeX Error: Missing document.
"""
        result = tool.extract(text, 'main.log')
        self.assertEqual(len(result), 8)
        self.assertIsNone(result[0]['file'])
        self.assertEqual(result[-1]['line'], 9)
        self.assertEqual(tool.extract('./main.tex:3: Undefined control sequence.', 'build')[0]['category'], 'fatal')
        self.assertEqual(len({r['category'] for r in result}), 7)

    def test_baseline_requires_same_scope(self):
        tool = load('latex_diagnostics')
        report = dict(scope={'entry': 'a.tex'}, diagnostics=tool.extract('! Error', 'a.log'))
        tool.compare(report, None)
        self.assertEqual(report['baseline_status'], 'not_compared')
        with self.assertRaises(ValueError):
            tool.compare(report, dict(schema_version=1, scope={}, diagnostics=[]))
        tool.compare(report, dict(schema_version=1, scope=report['scope'], diagnostics=report['diagnostics']))
        self.assertEqual(report['diagnostics'][0]['baseline'], 'existing')

    def test_cli_build_and_parse(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            log = root / 'main.log'
            log.write_text("LaTeX Warning: Reference `x' undefined\n")
            command = [sys.executable, str(ROOT / 'scripts/latex_diagnostics.py'), '--root', tmp, '--log', 'main.log']
            parsed = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(parsed.returncode, 0)
            self.assertEqual(json.loads(parsed.stdout)['build_status'], 'not_run')
            result = subprocess.run(command + ['--build', '--build-command', 'exit 1'], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(json.loads(result.stdout)['build_status'], 'fail')
            invalid = subprocess.run(command + ['--baseline', str(root / 'missing')], capture_output=True, text=True)
            self.assertEqual(invalid.returncode, 2)


class FailureAndFallbackTests(unittest.TestCase):
    def test_fallback_backend_and_missing_linter(self):
        tool = load('latex_diagnostics')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'main.tex').write_text('example')
            output = root / 'report.json'
            with patch.object(tool, 'run', return_value=(0, '')) as run, patch.object(tool.shutil, 'which', return_value=None):
                result = tool.main(['--root', tmp, '--build', '--entry', 'main.tex', '--engine', 'xelatex',
                                    '--backend', 'none', '--chktex', 'main.tex', '--output', str(output)])
                self.assertEqual(result, 0)
                self.assertIn('-xelatex', run.call_args.args[0])
                self.assertIn('-bibtex-', run.call_args.args[0])
                self.assertEqual(json.loads(output.read_text())['lint_status'], 'unavailable')

    def test_lint_errors_do_not_become_compilation_failures(self):
        tool = load('latex_diagnostics')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'main.tex').write_text('example')
            (root / 'main.log').write_text('')
            output = root / 'report.json'
            with patch.object(tool, 'run', return_value=(3, 'main.tex:1:1:Error:1:Lint error\n')), patch.object(tool.shutil, 'which', return_value='chktex'):
                result = tool.main(['--root', tmp, '--log', 'main.log', '--chktex', 'main.tex', '--output', str(output)])
                self.assertEqual(result, 0)
                report = json.loads(output.read_text())
                self.assertEqual(report['build_status'], 'not_run')
                self.assertEqual(report['lint_status'], 'error')
                self.assertEqual(report['diagnostics'][0]['severity'], 'error')

    def test_missing_tool_and_invalid_baseline_fail_cleanly(self):
        tool = load('latex_diagnostics')
        import io
        from contextlib import redirect_stderr
        with tempfile.TemporaryDirectory() as tmp, redirect_stderr(io.StringIO()) as error:
            root = Path(tmp)
            (root / 'main.tex').write_text('example')
            with patch.object(tool, 'run', side_effect=FileNotFoundError('latexmk unavailable')):
                self.assertEqual(tool.main(['--root', tmp, '--build', '--entry', 'main.tex', '--engine', 'pdflatex']), 2)
            self.assertEqual(json.loads(error.getvalue())['build_status'], 'unverified')
        with self.assertRaises(ValueError):
            tool.compare({'scope': {}, 'diagnostics': []}, [])


class ProjectMapTests(unittest.TestCase):
    def test_ambiguity_comments_dependencies_and_macros(self):
        tool = load('latex_project_map')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'a.tex').write_text(r'\documentclass{article}' + '\n' + r'\input{part}\input{missing}\bibliography{refs}')
            (root / 'b.tex').write_text(r'\documentclass{book}')
            (root / 'part.tex').write_text(r'\newcommand{\myref}[1]{\ref{#1}} % \input{ignored}')
            (root / 'refs.bib').write_text('@article{x, title={X}}')
            self.assertIsNone(tool.discover(root)['entry'])
            result = tool.discover(root, 'a.tex')
            self.assertEqual(result['active_files'], ['a.tex', 'part.tex'])
            self.assertEqual(result['bibliography_files'], ['refs.bib'])
            self.assertEqual(result['macro_files'], ['part.tex'])
            self.assertEqual(result['dependencies'][1]['status'], 'missing_or_external')
            self.assertEqual(len(result['dependencies']), 3)
            (root / 'a.fls').write_text(f'PWD {root}\nINPUT a.tex\nINPUT part.tex\n')
            self.assertEqual(tool.discover(root, 'a.tex', 'a.fls')['recorder_status'], 'accepted_snapshot')
            (root / 'a.fls').write_text('INPUT b.tex\n')
            self.assertEqual(tool.discover(root, 'a.tex', 'a.fls')['recorder_status'], 'rejected_stale_or_unrelated')

    def test_comment_and_verbatim_masking(self):
        tool = load('latex_project_map')
        self.assertEqual(tool.strip_comment(r'a\%b % comment'), r'a\%b ')
        self.assertEqual(tool.strip_comment(r'a\\% comment'), 'a\\\\')
        self.assertNotIn('documentclass', tool.source_text(r'\begin{verbatim}\documentclass{fake}\end{verbatim}'))


if __name__ == '__main__':
    unittest.main()
