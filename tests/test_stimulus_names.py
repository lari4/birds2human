"""Checks for the A10 listing script on an invented archive. Software only."""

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

SECRET = b"RIFFsecret-audio-bytes"


def archive():
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as tar:
        folder = tarfile.TarInfo("calls")
        folder.type = tarfile.DIRTYPE
        tar.addfile(folder)
        for path in ("calls/b_stack_2.WAV", "calls/a_stack_1.wav", "notes"):
            info = tarfile.TarInfo(path)
            info.size = len(SECRET)
            tar.addfile(info, io.BytesIO(SECRET))
        link = tarfile.TarInfo("calls/link.wav")
        link.type = tarfile.SYMTYPE
        link.linkname = "/etc/hosts"
        tar.addfile(link)
    return buffer.getvalue()


class Listing(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.raw = archive()
        (Path(self.dir.name) / "a.tar").write_bytes(self.raw)
        self.pin = {"bytes": len(self.raw), "md5": hashlib.md5(self.raw).hexdigest()}

    def test_lists_headers_only(self):
        result = names.listing(self.dir.name, name="a.tar", pin=self.pin)
        self.assertEqual([m["path"] for m in result["members"]],
                         ["calls", "calls/a_stack_1.wav", "calls/b_stack_2.WAV", "calls/link.wav", "notes"])
        self.assertEqual(result["counts"]["files"], 3)
        self.assertEqual(result["counts"]["directories"], 1)
        self.assertEqual(result["counts"]["other"], 1)
        self.assertEqual(result["counts"]["by_extension"], {"(none)": 1, ".wav": 2})
        self.assertEqual(result["counts"]["by_folder"], {".": 1, "calls": 2})
        self.assertEqual(result["counts"]["file_bytes"], 3 * len(SECRET))
        self.assertNotIn("secret", str(result))
        self.assertNotIn("/etc/hosts", str(result))
        self.assertEqual(sorted(p.name for p in Path(self.dir.name).iterdir()), ["a.tar"])

    def test_changed_or_missing_archive_stops(self):
        with self.assertRaises(names.Stop):
            names.listing(self.dir.name, name="a.tar", pin={"bytes": self.pin["bytes"], "md5": "0" * 32})
        with self.assertRaises(names.Stop):
            names.listing(self.dir.name, name="a.tar", pin={"bytes": 1, "md5": self.pin["md5"]})
        with self.assertRaises(names.Stop):
            names.listing(self.dir.name, name="b.tar", pin=self.pin)

    def test_not_a_tar_stops(self):
        raw = b"not a tar" * 100
        (Path(self.dir.name) / "c.tar").write_bytes(raw)
        with self.assertRaises(names.Stop):
            names.listing(self.dir.name, name="c.tar", pin={"bytes": len(raw), "md5": hashlib.md5(raw).hexdigest()})

    def test_pin_is_the_published_one(self):
        self.assertEqual(names.PIN, {"bytes": 21430784, "md5": "b4b48f2ce97c7b6976094f124f6b812d"})


if __name__ == "__main__":
    unittest.main()
