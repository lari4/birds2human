"""Ensure every agent skill declares the metadata an agent needs to find it."""

from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents" / "skills"


def frontmatter(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError(f"{path} lacks YAML frontmatter")
    fields = {}
    for line in lines[1:lines.index("---", 1)]:
        key, separator, value = line.partition(":")
        if not separator or key != key.strip():
            raise ValueError(f"{path} has an unsupported frontmatter line: {line}")
        fields[key] = value.strip().strip("\"'")
    return fields


class SkillTests(unittest.TestCase):
    def test_every_skill_declares_name_description_and_license(self):
        folders = sorted(p for p in SKILLS.iterdir() if p.is_dir())
        self.assertIn(SKILLS / "autoresearch", folders)
        for folder in folders:
            with self.subTest(skill=folder.name):
                self.assertTrue((folder / "SKILL.md").is_file())
                fields = frontmatter(folder / "SKILL.md")
                self.assertEqual(fields.get("name"), folder.name)
                self.assertTrue(fields.get("description"))
                self.assertTrue(fields.get("license"))


if __name__ == "__main__":
    unittest.main()
