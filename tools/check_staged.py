# SPDX-License-Identifier: GPL-2.0-only
import re
import subprocess
import sys

RULES = {
    "IPv4 address": r"(?<![\w.])(?:[0-9]{1,3}\.){3}[0-9]{1,3}(?![\w.])",
    "hardware address": r"\b(?:[a-f0-9]{2}[:-]){5}[a-f0-9]{2}\b",
    "shared vendor URL": r"cloud[.]dlink[.]ru/",
    "private key": r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----",
    "local home path": r"/(?:Users|home)/[^/\s]+/",
    "sensitive setting": r"""(?im)^\s*["']?(?:ssid|password|passwd|psk|api_key|secret|token|private_key)["']?\s*[:=]\s*\S+""",
    "access token": r"\b(?:gh[pousr]_|github_pat_)[a-zA-Z0-9_]{15,}",
    "vendor signing setting": r"(?m)^BR2_PRIVATE_KEY=",
}


def git(*args):
    return subprocess.check_output(["git", *args])


def allowed_files():
    rules = git("show", ":.gitignore").decode().splitlines()
    if not rules or rules[0] != "*":
        sys.exit("The first .gitignore rule must be *.")
    paths = set()
    for rule in rules[1:]:
        if not rule.startswith("!"):
            continue
        if not re.fullmatch(r"!/[\w./-]+", rule):
            sys.exit("Use an explicit repository path for each .gitignore exception.")
        if not rule.endswith("/"):
            paths.add(rule[2:])
    return paths


def main():
    if git("rev-parse", "--show-prefix").strip():
        sys.exit("Run from the repository root.")
    allowed = allowed_files()
    blocked = False
    count = 0
    for entry in git("ls-files", "--stage", "-z").split(b"\0"):
        if not entry:
            continue
        info, raw = entry.split(b"\t", 1)
        mode, oid, stage = info.decode().split()
        name = raw.decode("utf-8", "replace")
        count += 1
        if name not in allowed or mode not in {"100644", "100755"} or stage != "0":
            print("Blocked an unapproved path, file type or unresolved entry.")
            blocked = True
            continue
        obj = git("cat-file", "blob", oid)
        if b"\0" in obj or len(obj) > 200000:
            print(name, "binary or oversized content")
            blocked = True
            continue
        try:
            text = obj.decode("utf-8")
        except UnicodeDecodeError:
            print(name, "invalid UTF-8")
            blocked = True
            continue
        for label, pattern in RULES.items():
            if re.search(pattern, text, re.IGNORECASE):
                print(name, label)
                blocked = True
    if blocked or not count:
        sys.exit("Check failed or index empty. Review locally.")
    print("Checked", count, "index entries.")


if __name__ == "__main__":
    main()
