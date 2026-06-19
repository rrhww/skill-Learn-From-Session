from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import copy
import re
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "learn-from-session"
RENDERER_PATH = SKILL_DIR / "scripts" / "render_workbook.py"
FIXTURE_PATH = ROOT / "tests" / "fixtures" / "debug-session.json"
DESIGN_FIXTURE_PATH = ROOT / "tests" / "fixtures" / "design-session.json"


def load_renderer():
    spec = spec_from_file_location("render_workbook", RENDERER_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Unable to load renderer module")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RenderWorkbookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.renderer = load_renderer()
        cls.workbook = cls.renderer.load_workbook(FIXTURE_PATH)

    def test_loads_utf8_json(self) -> None:
        self.assertEqual("从一次竞态 Bug 中学习", self.workbook["title"])

    def test_renders_a_design_decision_episode(self) -> None:
        design_workbook = self.renderer.load_workbook(DESIGN_FIXTURE_PATH)
        rendered = self.renderer.render_workbook(design_workbook)

        self.assertIn("方案设计", rendered)
        self.assertIn("候选方案", rendered)
        self.assertIn("约束", rendered)

    def test_rejects_missing_required_fields_with_actionable_path(self) -> None:
        invalid = copy.deepcopy(self.workbook)
        del invalid["focus"]["rewind"]["question"]

        with self.assertRaisesRegex(ValueError, r"focus\.rewind\.question"):
            self.renderer.validate_workbook(invalid)

    def test_rejects_invalid_trace_fidelity_label(self) -> None:
        invalid = copy.deepcopy(self.workbook)
        invalid["focus"]["trace"][0]["label"] = "certain"

        with self.assertRaisesRegex(ValueError, "evidence.*reconstruction.*recommendation"):
            self.renderer.validate_workbook(invalid)

    def test_initial_workbook_cannot_claim_mastery(self) -> None:
        invalid = copy.deepcopy(self.workbook)
        invalid["mastery"]["status"] = "transferred"
        invalid["mastery"]["evidence"] = ["Agent wrote the fix"]

        with self.assertRaisesRegex(ValueError, "workbook.*exposed"):
            self.renderer.validate_workbook(invalid)

    def test_final_mastery_requires_learner_evidence(self) -> None:
        invalid = copy.deepcopy(self.workbook)
        invalid["stage"] = "final"
        invalid["mastery"]["status"] = "explained"

        with self.assertRaisesRegex(ValueError, "evidence"):
            self.renderer.validate_workbook(invalid)

    def test_renders_safe_standalone_html(self) -> None:
        rendered = self.renderer.render_workbook(self.workbook)

        self.assertTrue(rendered.lower().startswith("<!doctype html>"))
        self.assertNotIn("<script>alert('x')</script>", rendered)
        self.assertIn("&lt;script&gt;alert(&#x27;x&#x27;)&lt;/script&gt;", rendered)
        self.assertNotRegex(rendered, r"(?i)(?:src|href)=[\"']https?://")
        self.assertNotRegex(rendered, r"(?i)\b(?:fetch|XMLHttpRequest)\s*\(")

    def test_renders_active_recall_before_reference_disclosure(self) -> None:
        rendered = self.renderer.render_workbook(self.workbook)
        textarea_index = rendered.index("<textarea")
        details_index = rendered.index("<details")

        self.assertLess(textarea_index, details_index)
        self.assertIn('<label for="rewind-answer">', rendered)
        self.assertIn('<button type="button" id="copy-answers"', rendered)
        self.assertIn("复制我的回答", rendered)
        self.assertIn("展开专家路径", rendered)

    def test_renders_fidelity_labels_and_mastery_state_as_text(self) -> None:
        rendered = self.renderer.render_workbook(self.workbook)

        for label in ("会话证据", "合理重建", "改进建议"):
            self.assertIn(label, rendered)
        self.assertIn("接触过", rendered)
        self.assertIn("尚未验证掌握", rendered)

    def test_includes_responsive_dark_print_and_reduced_motion_css(self) -> None:
        rendered = self.renderer.render_workbook(self.workbook)

        for rule in (
            "@media (max-width: 640px)",
            "prefers-color-scheme: dark",
            "prefers-reduced-motion: reduce",
            "@media print",
            ":focus-visible",
            "details::details-content",
            "content-visibility: visible !important",
        ):
            self.assertIn(rule, rendered)

    def test_writes_output_and_creates_parent_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "nested" / "review.html"
            actual = self.renderer.write_workbook(FIXTURE_PATH, output)

            self.assertEqual(output, actual)
            self.assertTrue(output.is_file())
            self.assertIn("从一次竞态 Bug 中学习", output.read_text(encoding="utf-8"))

    def test_cli_reports_the_created_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "review.html"
            result = subprocess.run(
                [sys.executable, str(RENDERER_PATH), str(FIXTURE_PATH), "--output", str(output)],
                cwd=ROOT,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )

            self.assertEqual(0, result.returncode, result.stderr)
            self.assertIn(str(output), result.stdout)
            self.assertTrue(output.is_file())


if __name__ == "__main__":
    unittest.main()
