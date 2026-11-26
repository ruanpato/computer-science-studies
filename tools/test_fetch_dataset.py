#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Tests tools/fetch_dataset.py against a local web server, so that it needs no network."""
from __future__ import annotations

import functools
import hashlib
import http.server
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "fetch_dataset.py"
CONTENT = b"name,legs\nspider,8\nant,6\nsnail,0\n"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class FetchDatasetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        (root / "site").mkdir()
        (root / "site" / "legs.csv").write_bytes(CONTENT)
        handler = functools.partial(Quiet, directory=str(root / "site"))
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.server.server_address[1]}/legs.csv"
        cls.root = root

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.tmp.cleanup()

    def registry(self, sha256: str) -> Path:
        path = self.root / f"datasets-{sha256[:8]}.toml"
        path.write_text(f"""[datasets.legs]
url = "{self.url}"
sha256 = "{sha256}"
licence = "CC0 1.0"
source = "https://example.org/legs"
""", encoding="utf-8")
        return path

    def run_fetch(self, registry: Path, dest: Path, *extra: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(SCRIPT), "--registry", str(registry), "--dest", str(dest), *extra],
                              capture_output=True, text=True)

    def test_a_good_checksum_keeps_the_file(self):
        dest = self.root / "good"
        result = self.run_fetch(self.registry(hashlib.sha256(CONTENT).hexdigest()), dest, "legs")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((dest / "legs" / "legs.csv").read_bytes(), CONTENT)
        self.assertIn("CC0 1.0", result.stdout)

    def test_a_wrong_checksum_fails_and_keeps_nothing(self):
        dest = self.root / "wrong"
        result = self.run_fetch(self.registry("0" * 64), dest, "legs")
        self.assertEqual(result.returncode, 1)
        self.assertIn("checksum differs", result.stderr)
        self.assertEqual(list((dest / "legs").iterdir()), [])

    def test_a_changed_file_is_not_replaced_without_force(self):
        dest = self.root / "changed"
        registry = self.registry(hashlib.sha256(CONTENT).hexdigest())
        (dest / "legs").mkdir(parents=True)
        (dest / "legs" / "legs.csv").write_bytes(b"edited by hand\n")
        result = self.run_fetch(registry, dest, "legs")
        self.assertEqual(result.returncode, 1)
        self.assertEqual((dest / "legs" / "legs.csv").read_bytes(), b"edited by hand\n")
        forced = self.run_fetch(registry, dest, "legs", "--force")
        self.assertEqual(forced.returncode, 0, forced.stderr)
        self.assertEqual((dest / "legs" / "legs.csv").read_bytes(), CONTENT)

    def test_an_unknown_name_is_refused(self):
        result = self.run_fetch(self.registry(hashlib.sha256(CONTENT).hexdigest()), self.root / "unknown", "cats")
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
