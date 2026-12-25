"""Ensure the README, source ledger and local links stay navigable."""

import json
from pathlib import Path
import re
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


class LedgerTests(unittest.TestCase):
    def test_questions_have_cards_and_log_entries(self):
        questions = json.loads((ROOT / "assets/progress.json").read_text(encoding="utf-8"))
        self.assertEqual(len({q["id"] for q in questions}), len(questions))
        log = (ROOT / "LOG.md").read_text(encoding="utf-8")
        for q in questions:
            card = "theories/current/" + q["id"].lower() + ".md"
            self.assertTrue((ROOT / card).is_file())
            self.assertIn(f"]({card}) | {q['stage']} |", log)
        ET.parse(ROOT / "assets/research.svg")

    def test_local_markdown_links(self):
        for doc in ROOT.rglob("*.md"):
            # .claude holds agent worktrees and .revmux review archives. Neither is tracked.
            skipped = {".git", ".venv", "data", "scratch", ".claude", ".revmux"}
            if skipped.intersection(doc.relative_to(ROOT).parts):
                continue
            links = re.findall(r"\]\(([^) ]+)\)", doc.read_text(encoding="utf-8"))
            for link in links:
                if link.startswith(("https://", "#")):
                    continue
                path = (doc.parent / link.split("#", 1)[0]).resolve()
                self.assertIn(ROOT, path.parents)
                self.assertTrue(path.exists(), f"{doc.name} -> {link}")
