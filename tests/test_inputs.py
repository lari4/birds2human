from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts.reproduce import inputs


class InputTests(unittest.TestCase):
    def test_offline_never_downloads(self):
        with TemporaryDirectory() as d, patch("urllib.request.urlopen") as request:
            with self.assertRaisesRegex(ValueError, "missing"):
                inputs(Path(d), download=False)
            request.assert_not_called()

    def test_refuses_to_replace_unrecognized_files(self):
        with TemporaryDirectory() as d, patch("urllib.request.urlopen") as request:
            book = Path(d) / "Manucript_Data.xlsx"
            book.write_bytes(b"local copy")
            with self.assertRaisesRegex(ValueError, "version"):
                inputs(Path(d), download=True)
            self.assertEqual(book.read_bytes(), b"local copy")
            request.assert_not_called()

    @patch("builtins.print")
    def test_reject_bad_download_before_write(self, _print):
        with TemporaryDirectory() as d, patch("urllib.request.urlopen") as request:
            request.return_value.__enter__.return_value.read.return_value = b"wrong bytes"
            with self.assertRaisesRegex(ValueError, "Unexpected download"):
                inputs(Path(d), download=True)
            self.assertEqual(list(Path(d).iterdir()), [])
