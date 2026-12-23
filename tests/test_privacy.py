# SPDX-License-Identifier: GPL-2.0-only
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parents[1] / "tools/check_staged.py"


class PrivacyTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.ignore = self.root / ".gitignore"
        self.sample = self.root / "sample"
        self.git("init", "-q")
        self.ignore.write_text("*\n!/.gitignore\n!/sample\n")
        self.sample.write_text("public fixture")
        self.git("add", ".gitignore", "sample")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True)

    def scan(self):
        return subprocess.run(
            [sys.executable, "-B", str(CHECK)], cwd=self.root, capture_output=True, check=False
        )

    def test_only_staged_paths_are_trusted(self):
        self.assertEqual(self.scan().returncode, 0)
        self.ignore.write_text("*\n!/.gitignore\n")
        self.assertEqual(self.scan().returncode, 0)
        self.git("add", ".gitignore")
        self.assertNotEqual(self.scan().returncode, 0)

    def test_editor_exclusions_do_not_grant_access(self):
        self.ignore.write_text("*\n\n.idea\n.vscode\n.history\n!/.gitignore\n!/sample\n")
        self.git("add", ".gitignore")
        self.assertEqual(self.scan().returncode, 0)
        self.ignore.write_text("*\n!/.gitignore\nsample\n")
        self.git("add", ".gitignore")
        self.assertNotEqual(self.scan().returncode, 0)

    def test_reject_unrestricted_directory_rule(self):
        self.ignore.write_text("*\n!/.gitignore\n!/sample\n!/docs/**\n")
        self.git("add", ".gitignore")
        self.assertNotEqual(self.scan().returncode, 0)

    def test_redact_rejected_index_content(self):
        for data in (b"password=example-value", b"binary\0sample", b"\xff", b"x" * 200001):
            with self.subTest(size=len(data)):
                self.sample.write_bytes(data)
                self.git("add", "sample")
                self.sample.write_text("clean working copy")
                result = self.scan()
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn(b"Traceback", result.stderr)
                self.assertNotIn(data, result.stdout + result.stderr)
