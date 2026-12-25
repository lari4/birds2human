"""Offline checks for the public site. No recordings or network required."""

import json
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from website import build, songs


class WebsiteTest(unittest.TestCase):
    def test_spectrogram_time_position_and_common_frequency_axis(self):
        # A fixed number of samples per window at each rate represents the same time.
        for rate in (22050, 44100):
            size = 512 if rate == 22050 else 1024
            samples = [0] * (5 * size)
            # Known 1 kHz component in the second time bin. No audio is played or written.
            samples[size:2 * size] = [math.cos(2 * math.pi * 1000 * i / rate) for i in range(size)]
            rows = songs.spectrogram(samples, rate, 5)
            self.assertTrue(all(row[0] == row[2] == row[3] == row[4] == 0 for row in rows))
            peak = max(range(len(rows)), key=lambda k: rows[k][1])
            self.assertEqual(len(rows) - 1 - peak, round(1000 * size / rate))
            self.assertEqual(len(rows), 233)

    def test_download_digest_fails_closed(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(songs.urllib.request, "urlopen") as get:
            get.return_value.__enter__.return_value.read.return_value = b"unexpected"
            with self.assertRaisesRegex(ValueError, "Unexpected data"):
                songs.recording(1, Path(folder), True)
            self.assertFalse(list(Path(folder).iterdir()))

    def test_bad_cache_is_not_replaced(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(songs.urllib.request, "urlopen") as get:
            path = Path(folder) / "s3.wav"
            path.write_bytes(b"local")
            with self.assertRaisesRegex(ValueError, "Unexpected data"):
                songs.recording(3, path.parent, True)
            self.assertEqual(path.read_bytes(), b"local")
            get.assert_not_called()

    def test_pages_match_ledger_and_public_audio_sources(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            build.pages(out, [4.96, 7.96])
            home = (out / "index.html").read_text(encoding="utf-8")
            self.assertIn("creativecommons.org/licenses/by/4.0/", home)
            for number in (1, 3):
                self.assertIn(f'src="s{number}.wav"', home)
                self.assertIn(f'src="s{number}.png"', home)
                self.assertIn(f"0034135.s00{number}", home)
            ledger = json.loads((build.ROOT / "assets/progress.json").read_text(encoding="utf-8"))
            for entry in ledger:
                code = entry["id"].lower()
                self.assertIn(f'href="{code}.html"', home)
                page = (out / f"{code}.html").read_text(encoding="utf-8")
                self.assertIn(f"theories/current/{code}.md", page)
                self.assertIn(build.STAGES[entry["stage"]][0], page)
                self.assertIn('href="index.html#questions"', page)

    def test_status_does_not_claim_an_analysis_the_log_lacks(self):
        # A02 counted coverage for H05 and scored no response. See LOG.md.
        generic = build.STAGES["exploratory"][1]
        override = build.STATUS[("H05", "exploratory")]
        ledger = build.questions()
        self.assertEqual({row["id"]: row["stage"] for row in ledger}["H05"], "exploratory")
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            build.pages(out, [4.96, 7.96])
            h05 = (out / "h05.html").read_text(encoding="utf-8")
            self.assertIn(override, h05)
            self.assertNotIn(generic, h05)
            # Other exploratory questions scored outcomes and keep the stage sentence.
            for row in ledger:
                if row["stage"] == "exploratory" and row["id"] != "H05":
                    page = (out / row["file"]).read_text(encoding="utf-8")
                    self.assertIn(generic, page)
                    self.assertNotIn(override, page)
        # The override belongs to one stage. A later stage gets its own sentence.
        for row in ledger:
            if row["id"] == "H05":
                row["stage"] = "proposed"
        with tempfile.TemporaryDirectory() as folder, patch.object(build, "questions", return_value=ledger):
            build.pages(Path(folder), [4.96, 7.96])
            h05 = (Path(folder) / "h05.html").read_text(encoding="utf-8")
            self.assertIn(build.STAGES["proposed"][1], h05)
            self.assertNotIn(override, h05)
