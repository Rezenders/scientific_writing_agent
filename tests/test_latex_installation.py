import importlib.util
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class LatexInstallationTests(unittest.TestCase):
    def setUp(self):
        self.installer = load('installer', 'scripts/scientific_writing_agent.py')
        self.plugin = load('plugin', 'plugins/scientific-writing/scripts/setup_paper_project.py')

    def assert_installed(self, root):
        self.assertEqual((root / '.agents/latex-safe-editing.md').read_bytes(),
                         (ROOT / '.agents/latex-safe-editing.md').read_bytes())
        for name in self.installer.SUPPORT_SCRIPTS:
            self.assertEqual((root / 'scripts' / name).read_bytes(), (ROOT / 'scripts' / name).read_bytes())
            self.assertEqual(subprocess.run([sys.executable, str(root / 'scripts' / name), '--help'], capture_output=True).returncode, 0)
        for prefix in ('.agents', '.claude', '.codex'):
            for relative in ('latex-structure-audit/SKILL.md', 'latex-structure-audit/references/checklist.md', 'pdf-layout-review/SKILL.md'):
                self.assertEqual((root / prefix / 'skills' / relative).read_bytes(), (ROOT / '.agents/skills' / relative).read_bytes())
        self.assertFalse((root / '.pi/skills').exists())

    def test_both_installers_preserve_context_policy_and_modified_scripts(self):
        for mode in ('conservative', 'plugin'):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                root = Path(tmp)
                def install(update=False):
                    if mode == 'plugin':
                        return self.plugin.main(['--repo-root', tmp])
                    return self.installer.main(['update' if update else 'install', '--repo-root', tmp, '--source-root', str(ROOT)])
                self.assertEqual(install(), 0)
                self.assert_installed(root)
                self.assertEqual(self.installer.doctor(root)[1], [])
                context = root / '.agents/context/paper-model.md'
                context.write_text('Author-owned build facts\n')
                policy = root / 'AGENTS.md'
                policy.write_text('Author policy referencing .agents/\n')
                script = root / 'scripts/latex_project_map.py'
                script.write_text('# user customization\n')
                self.assertEqual(install(True), 0)
                self.assertEqual(context.read_text(), 'Author-owned build facts\n')
                self.assertEqual(policy.read_text(), 'Author policy referencing .agents/\n')
                self.assertEqual(script.read_text(), '# user customization\n')
                self.assertTrue(any('customized supporting' in e for e in self.installer.doctor(root)[1]))

    def test_doctor_detects_missing_resources_stale_mirrors_and_broken_paths(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            root = Path(tmp)
            self.installer.main(['install', '--repo-root', tmp])
            (root / '.agents/skills/latex-structure-audit/references/checklist.md').unlink()
            (root / 'scripts/latex_diagnostics.py').unlink()
            (root / '.claude/skills/paper-build/SKILL.md').write_text('stale')
            errors = '\n'.join(self.installer.doctor(root)[1])
            for phrase in ('missing skill resource', 'missing supporting script', 'stale generated adapter', 'broken referenced path'):
                self.assertIn(phrase, errors)

    def test_templates_and_generated_mirrors_match(self):
        self.assertEqual(self.installer.doctor(ROOT)[1], [])
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            root = Path(tmp)
            self.installer.main(['install', '--repo-root', tmp])
            template = root / 'plugins/scientific-writing/assets/templates/root'
            shutil.copytree(ROOT / 'plugins/scientific-writing/assets/templates/root', template)
            (template / '.agents/skills/paper-build/SKILL.md.tmpl').write_text('stale template')
            self.assertTrue(any('inconsistent template' in error for error in self.installer.doctor(root)[1]))

    def test_invalid_manifest_fails_cleanly_without_overwriting_context(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as error:
            root = Path(tmp)
            (root / '.agents/context').mkdir(parents=True)
            context = root / '.agents/context/paper-model.md'
            context.write_text('Preserve me')
            (root / '.agents/latex-tools.json').write_text('[]')
            self.assertEqual(self.plugin.main(['--repo-root', tmp]), 1)
            self.assertIn('invalid supporting-script manifest', error.getvalue())
            self.assertEqual(context.read_text(), 'Preserve me')

    def test_managed_support_upgrade_and_unowned_collision(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / '.agents').mkdir()
            (root / 'scripts').mkdir()
            (root / 'scripts/latex_project_map.py').write_text('user owned')
            actions, warnings = [], []
            self.installer.install_support_scripts(ROOT, root, actions, warnings)
            self.assertEqual(len(warnings), 1)
            self.assertEqual((root / 'scripts/latex_project_map.py').read_text(), 'user owned')
            # A known old installed version may be refreshed, unlike a user edit.
            import hashlib
            old = b'old managed version'
            (root / 'scripts/latex_diagnostics.py').write_bytes(old)
            manifest = root / '.agents/latex-tools.json'
            hashes = json.loads(manifest.read_text())
            hashes['latex_diagnostics.py'] = hashlib.sha256(old).hexdigest()
            manifest.write_text(json.dumps(hashes))
            self.installer.install_support_scripts(ROOT, root, [], [])
            self.assertEqual((root / 'scripts/latex_diagnostics.py').read_bytes(), (ROOT / 'scripts/latex_diagnostics.py').read_bytes())
