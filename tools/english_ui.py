# SPDX-License-Identifier: GPL-2.0-only
import argparse
import difflib
import hashlib
import json
import re
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOARD = "DIR_822E_RT8197F"
PROFILE = f"gpl_{BOARD}/profiles/{BOARD}/{BOARD}"
SDK_SHA256 = "e4fc5a33fbdec24fd2ac4c4a0ec75eea103def3cf1742c07443e8d9b8801506d"
LANGUAGE_PREFIX = "BR2_PACKAGE_ANWEB_LANGUAGE_"


def english_profile(raw):
    text = raw.decode("utf-8")
    keys = re.findall(r"^BR2_PACKAGE_ANWEB_LANGUAGE_([A-Z]{3})=y$", text, re.MULTILINE)
    if sorted(keys) != ["ENG", "RUS", "UKR"] or LANGUAGE_PREFIX + 'ENG_WRAP="eng"' not in text:
        raise ValueError("Unexpected input profile. Review the vendor build first.")
    for code in ("RUS", "UKR"):
        key = LANGUAGE_PREFIX + code
        wrap = key + '_WRAP="' + code.lower() + '"'
        if text.count(key + "=y\n") != 1 or text.count(wrap + "\n") != 1:
            raise ValueError("Missing or repeated vendor language option " + code)
        text = text.replace(key + "=y\n", "# " + key + " is not set\n")
        text = text.replace(wrap + "\n", "")
    return text.encode("utf-8")


def profile_patch(raw):
    before = raw.decode("utf-8")
    after = english_profile(raw).decode("utf-8")
    flag = "BR2_BOOTLOADER_UPDATE_FROM_FW"
    install = 'BR2_BOOTLOADER_INSTALL_FILE="boot"'
    for setting in (f'BR2_GENERIC_PROFILE="{BOARD}"', flag + "=y", install):
        if before.splitlines().count(setting) != 1:
            raise ValueError("Unexpected board or bootloader setting")
    after = after.replace(flag + "=y\n", "# " + flag + " is not set\n")
    after = after.replace(install + "\n", "")
    path = PROFILE.split("/", 1)[1]
    lines = difflib.unified_diff(
        before.splitlines(True), after.splitlines(True), "a/" + path, "b/" + path, n=0
    )
    return "".join(lines).encode()


def generate(sdk):
    if ROOT in sdk.resolve().parents:
        raise ValueError("Keep the vendor archive outside the checkout")
    h = hashlib.sha256()
    with sdk.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
        if h.hexdigest() != SDK_SHA256:
            raise ValueError("Archive hash mismatch")
        stream.seek(0)
        with tarfile.open(fileobj=stream, mode="r|gz") as archive:
            for member in archive:
                if member.name == PROFILE and member.isfile() and member.size < 100000:
                    result = profile_patch(archive.extractfile(member).read())
                    break
            else:
                raise ValueError("Expected vendor profile missing")
    output = ROOT / "build" / "r1-profile.patch"
    output.parent.mkdir(exist_ok=True, parents=True)
    if output.exists():
        if output.read_bytes() != result:
            raise ValueError("Preserve local edits. Move the previous candidate first.")
    else:
        with output.open("xb") as f:
            f.write(result)
    print(output.relative_to(ROOT))
    print("SHA256", hashlib.sha256(result).hexdigest())


def check(web):
    """Check core locale assets. This does not replace browser testing."""
    lang = web / "general" / "lang"
    problems = []
    names = json.loads((lang / "names.json").read_text(encoding="utf-8"))
    if names != {"eng": "English"}:
        problems.append("names.json must expose only English")
    if not (lang / "eng.js").is_file() or not (lang / "eng.js").stat().st_size:
        problems.append("English dictionary missing or empty")
    for folder, suffix in [(lang, ".js"), (web / "general/img/lang", ".png")]:
        for f in folder.glob("*" + suffix):
            if f.stem != "eng" and re.fullmatch("[a-z]{3}", f.stem):
                problems.append("Extra locale asset " + f.name)
    js = (web / "autoconf.js").read_text(encoding="utf-8")
    arrays = re.findall(r"""["']?__lang_arr["']?\s*:\s*\[([^\]]*)\]""", js)
    if len(arrays) != 1 or not re.fullmatch(r"""\s*(?:"eng"|'eng')\s*,?\s*""", arrays[0]):
        problems.append("Expected only eng in __lang_arr")
    for key in re.findall(r"""BR2_PACKAGE_ANWEB_LANGUAGE_([A-Z]{3})["']?\s*:\s*true""", js):
        if key != "ENG":
            problems.append("Extra language enabled " + key)
    return problems


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--sdk", type=Path)
    mode.add_argument("--check", type=Path, metavar="ANWEB")
    args = cli.parse_args()
    try:
        if args.check is None:
            generate(args.sdk)
        else:
            issues = check(args.check)
            if issues:
                raise SystemExit("\n".join(issues))
            print("English locale assets verified.")
    except (OSError, ValueError, tarfile.TarError) as error:
        raise SystemExit(str(error))
