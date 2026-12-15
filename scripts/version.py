#!/usr/bin/env python3
"""Print or set the repository's version.

Every plugins/<plugin>/plugin.json carries the same version. The release
workflow tags it as X.Y.Z and moves the vX branch to it (see "Releasing" in
CONTRIBUTING.md).

Usage:
  python3 scripts/version.py               print the version
  python3 scripts/version.py major         bump 1.4.2 to 2.0.0
  python3 scripts/version.py minor         bump 1.4.2 to 1.5.0
  python3 scripts/version.py patch         bump 1.4.2 to 1.4.3
  python3 scripts/version.py 2.0.0-rc.1    set an exact version

Setting a version writes it into every plugin.json, then runs
sync_manifests.py.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from _lib import PLUGINS_DIR, SEMVER, dump_json, load_config, load_json, repo_version


def next_version(current: str, part: str) -> str:
    match = SEMVER.match(current)
    if not match:
        raise ValueError(f"current version '{current}' is not a semantic version")
    major, minor, patch = (int(n) for n in match.groups())
    if current != f"{major}.{minor}.{patch}":
        raise ValueError(f"{current} is a pre-release; set the next version exactly, such as {major}.{minor}.{patch}")
    if part == "major":
        return f"{major + 1}.0.0"
    if part == "minor":
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"


def set_version(version: str) -> None:
    for entry in load_config()["plugins"]:
        path = PLUGINS_DIR / entry["name"] / "plugin.json"
        manifest = load_json(path)
        manifest["version"] = version
        path.write_text(dump_json(manifest), encoding="utf-8")


def main(args: list[str]) -> int:
    if len(args) > 1:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        if not args:
            print(repo_version())
            return 0
        if args[0] in ("major", "minor", "patch"):
            version = next_version(repo_version(), args[0])
        elif SEMVER.match(args[0]):
            version = args[0]
        else:
            print(f"not a semantic version or major, minor, or patch: {args[0]}", file=sys.stderr)
            return 2
    except ValueError as exc:
        print(exc, file=sys.stderr)
        print("Set the version with: python3 scripts/version.py X.Y.Z", file=sys.stderr)
        return 1
    set_version(version)
    print(f"version {version}")
    return subprocess.run([sys.executable, str(Path(__file__).with_name("sync_manifests.py"))]).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
