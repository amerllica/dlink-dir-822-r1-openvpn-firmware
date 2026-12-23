# SPDX-License-Identifier: GPL-2.0-only
import argparse
import hashlib
import os
import subprocess
import tempfile
from pathlib import Path

BUILDER = "dir822-tun:bookworm"
ROOT = Path(__file__).resolve().parents[1]


def build(sdk):
    sdk = sdk.resolve(strict=True)
    if not sdk.is_file() or ROOT in sdk.parents:
        raise ValueError("Supply an SDK archive outside the repository")
    command = [
        "docker", "run", "--rm", "--pull=never", "--platform=linux/amd64",
        "--network=none", "--cap-drop=ALL", "--security-opt=no-new-privileges",
        "--mount", f"type=bind,source={sdk},target=/sdk.tar.gz,readonly", BUILDER,
    ]
    return subprocess.check_output(command)


def save(module, path):
    if not module.startswith(b"\x7fELF\x01\x01"):
        raise ValueError("Invalid builder output")
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        try:
            stream.write(module)
            stream.flush()
            os.replace(stream.name, path)
        finally:
            Path(stream.name).unlink(missing_ok=True)
    print(f"{hashlib.sha256(module).hexdigest()}  {path.name} ({len(module)} bytes)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("sdk", type=Path)
    parser.add_argument("--repeat", action="store_true", help="Compare two independent builds")
    args = parser.parse_args()
    try:
        module = build(args.sdk)
        if args.repeat and module != build(args.sdk):
            raise ValueError("Clean builds produced different modules")
        save(module, ROOT / "build" / "tun.ko")
    except subprocess.CalledProcessError as error:
        raise SystemExit(f"Builder failed (exit {error.returncode})")
    except (OSError, ValueError) as error:
        raise SystemExit(str(error))
