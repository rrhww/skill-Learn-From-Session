from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "learn-from-session"
SKILL_FILE = SKILL_DIR / "SKILL.md"


class SkillContractTests(unittest.TestCase):
    def test_skill_contains_the_required_runtime_files(self) -> None:
        required = [
            SKILL_FILE,
            SKILL_DIR / "agents" / "openai.yaml",
            SKILL_DIR / "assets" / "learning-workbook-template.html",
            SKILL_DIR / "references" / "episode-rubrics.md",
            SKILL_DIR / "references" / "teaching-method.md",
            SKILL_DIR / "references" / "evaluation-cases.md",
            SKILL_DIR / "references" / "workbook-schema.md",
            SKILL_DIR / "scripts" / "render_workbook.py",
        ]

        missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
        self.assertEqual([], missing, f"Missing required Skill files: {missing}")

    def test_frontmatter_is_cross_platform_and_scaffold_is_finished(self) -> None:
        content = SKILL_FILE.read_text(encoding="utf-8")
        match = re.match(r"\A---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)
        self.assertIsNotNone(match, "SKILL.md must start with YAML frontmatter")

        keys = []
        for line in match.group(1).splitlines():
            if line and not line.startswith((" ", "\t")) and ":" in line:
                keys.append(line.split(":", 1)[0].strip())

        self.assertEqual(["name", "description"], keys)
        self.assertNotIn("TODO", content)

    def test_skill_routes_to_each_progressive_disclosure_reference(self) -> None:
        content = SKILL_FILE.read_text(encoding="utf-8")
        for reference in (
            "references/episode-rubrics.md",
            "references/teaching-method.md",
            "references/evaluation-cases.md",
            "references/workbook-schema.md",
        ):
            self.assertIn(reference, content)

    def test_openai_metadata_invokes_the_portable_skill_name(self) -> None:
        metadata = (SKILL_DIR / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn("$learn-from-session", metadata)


if __name__ == "__main__":
    unittest.main()
