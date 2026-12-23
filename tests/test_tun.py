# SPDX-License-Identifier: GPL-2.0-only
import tempfile
import unittest
from pathlib import Path

from tools.build_tun import build, save


class TunTest(unittest.TestCase):
    def test_reject_repository_input_before_docker(self):
        with self.assertRaisesRegex(ValueError, "outside"):
            build(Path(__file__))

    def test_failed_output_preserves_last_artifact(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tun.ko"
            path.write_bytes(b"old")
            with self.assertRaises(ValueError):
                save(b"compiler error", path)
            self.assertEqual(path.read_bytes(), b"old")
