# SPDX-License-Identifier: GPL-2.0-only
import argparse
import hashlib
import struct
import subprocess
from pathlib import Path

STOCK_SHA256 = "019d6042283158eee41c4d1f878b4296b762f7fd5e42caedeaa4513ce0b71777"
FLASH_OFFSET = 0x40000
PARTITION_BYTES = 0x7C0000
ROOTFS_OFFSET = 0x240000
HEADER = struct.Struct(">4sIII")
SUPERBLOCK = struct.Struct("<5I6H2Q")


def check_layout(data):
    size = len(data)
    if not ROOTFS_OFFSET + 96 <= size <= PARTITION_BYTES:
        raise ValueError("Image outside R1 partition limits")
    magic, load, offset, length = HEADER.unpack_from(data)
    if (magic, load, offset) != (b"cr6b", 0x80A00000, FLASH_OFFSET):
        raise ValueError("Unexpected Realtek image header")
    if HEADER.size + length + 20 != size:
        raise ValueError("Image length mismatch")
    fields = SUPERBLOCK.unpack_from(data, ROOTFS_OFFSET)
    magic, block, compression, major, minor, used = (
        fields[0], fields[3], fields[5], fields[9], fields[10], fields[12]
    )
    if (magic, block, compression, major, minor) != (0x73717368, 131072, 4, 4, 0):
        raise ValueError("Expected XZ SquashFS 4.0 at the stock offset")
    if not 96 <= used <= HEADER.size + length - ROOTFS_OFFSET:
        raise ValueError("Filesystem exceeds image payload")
    return used


def inspect(path, stock):
    with path.open("rb") as stream:
        data = stream.read(PARTITION_BYTES + 1)
    digest = hashlib.sha256(data).hexdigest()
    if stock and digest != STOCK_SHA256:
        raise ValueError("Unexpected stock firmware SHA-256")
    used = check_layout(data)
    print("SHA-256:", digest)
    print("Image bytes:", len(data))
    print("SquashFS bytes:", used)
    print("Partition margin (not writable storage):", PARTITION_BYTES - len(data))
    print("Layout only. Signature, contents and device compatibility unverified.", flush=True)


def audit(path, stock):
    command = [
        "docker", "run", "--rm", "--pull=never", "--platform=linux/amd64",
        "--network=none", "--cap-drop=ALL", "--security-opt=no-new-privileges",
        "--mount", f"type=bind,source={path.resolve(strict=True)},target=/image.bin,readonly",
        "--entrypoint", "bash", "dir822-tun:bookworm", "/usr/local/bin/audit.sh",
        "stock" if stock else "candidate",
    ]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("image", type=Path)
    parser.add_argument("--stock", action="store_true", help="Require the pinned 3.0.3 digest")
    parser.add_argument("--audit", action="store_true", help="Inspect packed paths inside Docker")
    args = parser.parse_args()
    try:
        inspect(args.image, args.stock)
        if args.audit:
            audit(args.image, args.stock)
    except subprocess.CalledProcessError as error:
        raise SystemExit(f"Filesystem audit failed (exit {error.returncode})")
    except (OSError, ValueError) as error:
        raise SystemExit(str(error))
