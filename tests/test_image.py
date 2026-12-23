# SPDX-License-Identifier: GPL-2.0-only
import struct
import tempfile
import unittest
from pathlib import Path

from tools.image import PARTITION_BYTES, ROOTFS_OFFSET, check_layout, inspect


class ImageTest(unittest.TestCase):
    def setUp(self):
        self.image = bytearray(PARTITION_BYTES)
        struct.pack_into(">4sIII", self.image, 0, b"cr6b", 0x80A00000, 0x40000, len(self.image) - 36)
        struct.pack_into("<4s", self.image, ROOTFS_OFFSET, b"hsqs")
        struct.pack_into("<I", self.image, ROOTFS_OFFSET + 12, 131072)
        struct.pack_into("<H", self.image, ROOTFS_OFFSET + 20, 4)
        struct.pack_into("<H", self.image, ROOTFS_OFFSET + 28, 4)
        struct.pack_into("<Q", self.image, ROOTFS_OFFSET + 40, 4096)

    def test_exact_limit_and_overflow(self):
        self.assertEqual(check_layout(self.image), 4096)
        self.image.append(0)
        with self.assertRaisesRegex(ValueError, "partition"):
            check_layout(self.image)

    def test_invalid_layout(self):
        for offset in (0, 4, 8, 12, ROOTFS_OFFSET, ROOTFS_OFFSET + 20, ROOTFS_OFFSET + 47):
            with self.subTest(offset=offset), self.assertRaises(ValueError):
                damaged = self.image.copy()
                damaged[offset] ^= 1
                check_layout(damaged)
        with self.assertRaises(ValueError):
            check_layout(b"")

    def test_valid_layout_does_not_prove_stock_identity(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample"
            path.write_bytes(self.image)
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                inspect(path, stock=True)
