"""Checks for the A10 nested-listing script on an invented archive. Software only."""

import hashlib
import io
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "h01_stimulus_names"))
import names  # noqa: E402
import nested  # noqa: E402

SECRET = b"RIFFsecret-audio-bytes"
LONG = b"long-text-that-must-stay-out " * 100


def tar_of(entries):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as tar:
        for path, data in entries:
            info = tarfile.TarInfo(path)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


class Nested(unittest.TestCase):
    def write(self, entries):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        raw = tar_of(entries)
        (Path(folder.name) / "a.tar").write_bytes(raw)
        return folder.name, {"bytes": len(raw), "md5": hashlib.md5(raw).hexdigest()}

    def test_lists_nested_headers_and_only_short_text(self):
        inner = tar_of([("male1/m_fem1_stack_1.wav", SECRET), ("male1/inner-note.txt", b"inner-text-stays-out")])
        directory, pin = self.write([
            ("top/couple1.tar", inner), ("top/help.txt", b"name code"), ("top/long.txt", LONG),
            ("top/loose.wav", SECRET), ("top/script.py", b"print('never-run')"),
        ])
        result = nested.nested(directory, name="a.tar", pin=pin)
        self.assertEqual(result["text"], {"top/help.txt": "name code"})
        self.assertEqual(list(result["archives"]), ["top/couple1.tar"])
        listed = result["archives"]["top/couple1.tar"]
        self.assertEqual([(m["path"], m["bytes"]) for m in listed["members"]],
                         [("male1/inner-note.txt", 20), ("male1/m_fem1_stack_1.wav", len(SECRET))])
        self.assertEqual(listed["by_extension"], {".txt": 1, ".wav": 1})
        text = str(result)
        for leaked in ("secret", "long-text", "inner-text", "never-run"):
            self.assertNotIn(leaked, text)
        self.assertEqual(sorted(p.name for p in Path(directory).iterdir()), ["a.tar"])
        self.assertEqual(nested.MAX_TEXT, 2000)
        self.assertGreater(len(LONG), nested.MAX_TEXT)

    def test_a_broken_nested_tar_stops(self):
        directory, pin = self.write([("top/couple1.tar", b"not a tar at all" * 64)])
        with self.assertRaises(names.Stop):
            nested.nested(directory, name="a.tar", pin=pin)

    def test_a_changed_archive_stops(self):
        directory, pin = self.write([("top/help.txt", b"name code")])
        with self.assertRaises(names.Stop):
            nested.nested(directory, name="a.tar", pin={"bytes": pin["bytes"], "md5": "0" * 32})


if __name__ == "__main__":
    unittest.main()
