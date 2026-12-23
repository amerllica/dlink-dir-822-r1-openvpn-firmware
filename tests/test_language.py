# SPDX-License-Identifier: GPL-2.0-only
import tempfile
import unittest
from pathlib import Path

from tools.english_ui import (
    BOARD,
    LANGUAGE_PREFIX,
    check,
    english_profile,
    profile_patch,
)


class LanguageTest(unittest.TestCase):
    def setUp(self):
        self.languages = "".join(
            f'{LANGUAGE_PREFIX}{code.upper()}=y\n{LANGUAGE_PREFIX}{code.upper()}_WRAP="{code}"\n'
            for code in ("eng", "rus", "ukr")
        )

    def test_minimal_profile_change(self):
        text = "EXISTING=y\n" + self.languages
        out = english_profile(text.encode()).decode()
        self.assertIn("EXISTING=y", out)
        self.assertIn(LANGUAGE_PREFIX + "ENG=y", out)
        for key in ("RUS", "UKR"):
            self.assertIn("# " + LANGUAGE_PREFIX + key + " is not set", out)
            self.assertNotIn(LANGUAGE_PREFIX + key + "_WRAP", out)

    def test_reject_unknown_or_duplicate_settings(self):
        with self.assertRaises(ValueError):
            english_profile(b"DIFFERENT_BOARD=y\n")
        with self.assertRaises(ValueError):
            english_profile((self.languages + LANGUAGE_PREFIX + "ENG=y\n").encode())

    def test_patch_excludes_unrelated_settings(self):
        text = f'BR2_GENERIC_PROFILE="{BOARD}"\n'
        text += 'BR2_BOOTLOADER_UPDATE_FROM_FW=y\nBR2_BOOTLOADER_INSTALL_FILE="boot"\n'
        text += "PRIVATE_PLACEHOLDER=y\n"
        text += self.languages
        diff = profile_patch(text.encode())
        self.assertIn(b"+# BR2_BOOTLOADER_UPDATE_FROM_FW is not set", diff)
        self.assertIn(b'-BR2_BOOTLOADER_INSTALL_FILE="boot"', diff)
        self.assertNotIn(b"PRIVATE_PLACEHOLDER", diff)
        self.assertNotIn(b"LANGUAGE_ENG", diff)
        with self.assertRaises(ValueError):
            profile_patch(text.replace(BOARD, "OTHER").encode())

    def test_assets(self):
        with tempfile.TemporaryDirectory() as folder:
            web = Path(folder)
            d = web / "general/lang"
            d.mkdir(parents=True)
            (d / "eng.js").write_text("window.lang = {};")
            (d / "names.json").write_text('{"eng":"English"}')
            (web / "autoconf.js").write_text('var autoconf={__lang_arr: ["eng"]};')
            self.assertEqual(check(web), [])
            (web / "autoconf.js").write_text('var autoconf={__lang_arr: ["eng","rus"]};')
            (d / "ukr.js").write_text("window.lang = {};")
            self.assertEqual(len(check(web)), 2)


if __name__ == "__main__":
    unittest.main()
