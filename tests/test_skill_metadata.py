from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SkillMetadataTest(unittest.TestCase):
    def test_skill_frontmatter_is_complete(self) -> None:
        text = (
            ROOT / "skills" / "course-to-skill" / "SKILL.md"
        ).read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: course-to-skill\n"))
        self.assertIn("\ndescription:", text)
        self.assertNotIn("[TODO", text)

    def test_interface_prompt_mentions_skill(self) -> None:
        text = (
            ROOT / "skills" / "course-to-skill" / "agents" / "openai.yaml"
        ).read_text(encoding="utf-8")
        self.assertIn("$course-to-skill", text)

    def test_documentation_and_templates_are_in_english(self) -> None:
        # Accented letters are a cheap signal for untranslated text.
        skill = ROOT / "skills" / "course-to-skill"
        for path in [ROOT / "README.md", *skill.rglob("*.md"), *skill.rglob("*.tmpl")]:
            with self.subTest(path=path.name):
                text = path.read_text(encoding="utf-8")
                self.assertEqual(re.findall(r"\w*[À-ÿ]\w*", text), [])


if __name__ == "__main__":
    unittest.main()
