"""Ensure every agent skill declares the metadata an agent needs to find it."""

from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents" / "skills"
INDICATORS = "-?:,[]{}#&*!|>'\"%@`"


def scalar(value):
    """Return a one-line YAML scalar, refusing text a YAML parser would reject or change."""
    if value[:1] in ("'", '"'):
        quote, inner = value[0], value[1:-1]
        if len(value) < 2 or value[-1] != quote or quote in inner or "\\" in inner:
            raise ValueError(f"unsupported quoted value: {value}")
        return inner
    if (value and value[0] in INDICATORS) or ": " in value or " #" in value or value.endswith(":"):
        raise ValueError(f"value needs quotes: {value}")
    return value


def frontmatter(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError(f"{path} lacks YAML frontmatter")
    fields = {}
    for line in lines[1:lines.index("---", 1)]:
        key, separator, value = line.partition(":")
        if not separator or key != key.strip() or value[:1] not in ("", " "):
            raise ValueError(f"{path} has an unsupported frontmatter line: {line}")
        try:
            fields[key] = scalar(value.strip())
        except ValueError as error:
            raise ValueError(f"{path} has an unsupported frontmatter line: {line}") from error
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

    def parse(self, description_line):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "SKILL.md"
            path.write_text(f"---\nname: sample\n{description_line}\nlicense: MIT\n---\n", encoding="utf-8")
            return frontmatter(path)

    def test_frontmatter_rejects_values_a_yaml_parser_would_reject_or_change(self):
        for line in (
            "description: Check pitfalls: boxes and clocks",
            "description: Check pitfalls # boxes and clocks",
            "description: # omitted",
            "description: [boxes, clocks]",
            "description: *boxes and clocks",
            "description: Check pitfalls:",
            "description:Check pitfalls",
            'description: "Check pitfalls',
            'description: "Check "pitfalls" again"',
        ):
            with self.subTest(line=line), self.assertRaises(ValueError):
                self.parse(line)

    def test_frontmatter_accepts_quoted_punctuation(self):
        fields = self.parse('description: "Check pitfalls: boxes # and clocks"')
        self.assertEqual(fields["description"], "Check pitfalls: boxes # and clocks")
        self.assertEqual(self.parse("description: Check boxes, clocks and dawn timing.")["description"],
                         "Check boxes, clocks and dawn timing.")


if __name__ == "__main__":
    unittest.main()
