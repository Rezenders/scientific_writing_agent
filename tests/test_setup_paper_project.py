import importlib.util
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = REPO_ROOT / "plugins" / "scientific-writing" / "scripts" / "setup_paper_project.py"


def load_module():
    spec = importlib.util.spec_from_file_location("setup_paper_project", SCRIPT_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)
    return module


class SetupPaperProjectTests(unittest.TestCase):
    def test_resolve_template_root_points_to_plugin_assets(self):
        module = load_module()
        template_root = module.resolve_template_root()
        self.assertTrue(template_root.is_dir())
        self.assertTrue((template_root / ".scientific-writing.json.tmpl").is_file())

    def test_load_config_reads_json(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ".scientific-writing.json"
            path.write_text(json.dumps({"paper": {"title": "X"}}), encoding="utf-8")
            cfg = module.load_config(path)
            self.assertEqual(cfg["paper"]["title"], "X")

    def test_config_only_validates_consumed_installation_settings(self):
        module = load_module()
        module.validate_config({})
        module.validate_config({
            "paper": {"research_questions": ["Only one"], "title": "Legacy"},
            "implementation": {"paths": "legacy unused field"},
        })
        for config in (
            {"paper": []}, {"build": []}, {"implementation": []},
            {"paper": {"entrypoint": None}},
            {"build": {"pdf_command": 123}},
            {"implementation": {"enabled": "false"}},
        ):
            with self.subTest(config=config), self.assertRaises(ValueError):
                module.validate_config(config)

    def test_write_outputs_copies_and_skips_implementation_checker_when_disabled(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            template_root = root / "templates"
            (template_root / ".agents" / "agents").mkdir(parents=True)
            (template_root / "AGENTS.md.tmpl").write_text(
                "Shared policy", encoding="utf-8"
            )
            (template_root / ".agents" / "agents" / "paper-implementation-checker.md.tmpl").write_text(
                "Implementation role", encoding="utf-8"
            )

            cfg = {
                "paper": {"title": "My Paper"},
                "implementation": {
                    "enabled": False,
                    "paths": {"types": "src/types.py"},
                },
            }
            written = module.write_outputs(root, template_root, cfg)

            self.assertEqual((root / "AGENTS.md").read_text(encoding="utf-8"), "Shared policy")
            self.assertFalse((root / ".agents" / "agents" / "paper-implementation-checker.md").exists())
            self.assertIn(root / "AGENTS.md", written)

    def test_ensure_config_creates_file_from_template_if_missing(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            template_root = root / "templates"
            template_root.mkdir(parents=True)
            template_text = '{"paper": {"title": "Paper Title"}}\n'
            (template_root / ".scientific-writing.json.tmpl").write_text(template_text, encoding="utf-8")

            config_path = module.ensure_config(root, template_root)
            self.assertEqual(config_path, root / ".scientific-writing.json")
            self.assertEqual(config_path.read_text(encoding="utf-8"), template_text)

    def test_main_returns_non_zero_for_invalid_repo_root(self):
        module = load_module()
        bad_root = REPO_ROOT / "does-not-exist"
        code = module.main(["--repo-root", str(bad_root)])
        self.assertNotEqual(code, 0)

    def test_main_returns_non_zero_for_invalid_json_config(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".scientific-writing.json").write_text("{ not valid json", encoding="utf-8")
            code = module.main(["--repo-root", str(root)])
            self.assertNotEqual(code, 0)

    def test_main_accepts_legacy_paper_fields_and_seeds_build_facts_once(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config = {
                "paper": {
                    "title": "My Paper",
                    "topic": "X",
                    "format": "Y",
                    "research_questions": ["Only one question"],
                    "entrypoint": "main.tex",
                },
                "build": {
                    "pdf_command": "make pdf",
                    "lint_command": "make lint",
                    "output_pdf": "build/paper.pdf",
                },
                "implementation": {"enabled": False, "paths": {}},
            }
            (root / ".scientific-writing.json").write_text(
                json.dumps(config),
                encoding="utf-8",
            )
            stderr = io.StringIO()
            with redirect_stderr(stderr):
                code = module.main(["--repo-root", str(root)])
            self.assertEqual(code, 0, stderr.getvalue())
            paper_model = root / '.agents/context/paper-model.md'
            text = paper_model.read_text()
            for value in ('main.tex', 'make pdf', 'make lint', 'build/paper.pdf'):
                self.assertIn(value, text)
            config['paper']['entrypoint'] = 'different.tex'
            (root / '.scientific-writing.json').write_text(json.dumps(config))
            self.assertEqual(module.main(['--repo-root', str(root)]), 0)
            self.assertEqual(paper_model.read_text(), text)

    def test_main_fails_cleanly_when_implementation_section_is_not_an_object(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config = {
                "paper": {
                    "title": "My Paper",
                    "topic": "X",
                    "format": "Y",
                    "research_questions": ["RQ1", "RQ2"],
                    "entrypoint": "main.tex",
                },
                "build": {
                    "pdf_command": "make pdf",
                    "lint_command": "make lint",
                    "output_pdf": "build/paper.pdf",
                },
                "implementation": "disabled",
            }
            (root / ".scientific-writing.json").write_text(
                json.dumps(config),
                encoding="utf-8",
            )
            stderr = io.StringIO()
            with redirect_stderr(stderr):
                code = module.main(["--repo-root", str(root)])
            self.assertEqual(code, 1)
            self.assertIn("Error:", stderr.getvalue())
            self.assertIn("implementation", stderr.getvalue())
            self.assertNotIn("Traceback", stderr.getvalue())

    def test_write_outputs_prunes_stale_implementation_checker_when_disabled(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            template_root = root / "templates"
            (template_root / ".agents" / "agents").mkdir(parents=True)
            (template_root / ".agents" / "agents" / "paper-implementation-checker.md.tmpl").write_text(
                "Implementation role",
                encoding="utf-8",
            )

            enabled_cfg = {
                "paper": {"title": "My Paper"},
                "implementation": {
                    "enabled": True,
                    "paths": {"types": "src/types.py"},
                },
            }
            disabled_cfg = {
                "paper": {"title": "My Paper"},
                "implementation": {
                    "enabled": False,
                    "paths": {"types": "src/types.py"},
                },
            }

            module.write_outputs(root, template_root, enabled_cfg)
            checker_path = root / ".agents" / "agents" / "paper-implementation-checker.md"
            self.assertTrue(checker_path.exists())

            module.write_outputs(root, template_root, disabled_cfg)
            self.assertFalse(checker_path.exists())

    def test_refresh_removes_retired_skill_and_regenerates_adapters(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for prefix in ('.agents', '.claude', '.codex'):
                retired = root / prefix / 'skills/bootstrap-memory'
                retired.mkdir(parents=True)
                (retired / 'SKILL.md').write_text('retired')
            self.assertEqual(module.main(['--repo-root', str(root)]), 0)
            for prefix in ('.agents', '.claude', '.codex'):
                self.assertFalse((root / prefix / 'skills/bootstrap-memory').exists())

    def test_bundled_config_has_no_unused_scientific_content(self):
        module = load_module()
        config = module.load_config(module.resolve_template_root() / '.scientific-writing.json.tmpl')
        self.assertEqual(config, {
            'paper': {'entrypoint': ''},
            'build': {'pdf_command': '', 'lint_command': '', 'output_pdf': ''},
            'implementation': {'enabled': False},
        })
        for template in module.resolve_template_root().rglob('*.tmpl'):
            self.assertNotIn('{{', template.read_text())


if __name__ == "__main__":
    unittest.main()
