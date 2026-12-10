#!/usr/bin/env python3
"""Print the release tag each plugin's current version should have.

A plugin is released under the tag <plugin>-v<version>, where the version is
the one in plugins/<plugin>/plugin.json. The release workflow creates a
release for every tag printed here that doesn't exist yet.

One line per plugin, tab-separated:

  <tag>  <plugin>  <version>  <true if the plugin is published to the docs site>

Usage:
  python3 scripts/release_tags.py
"""

from __future__ import annotations

import sys

from _lib import PLUGINS_DIR, load_config, load_json


def release_tags() -> list[tuple[str, str, str, bool]]:
    cfg = load_config()
    docs_plugins = cfg.get("docsSite", {}).get("plugins", [])
    rows = []
    for entry in cfg["plugins"]:
        name = entry["name"]
        version = load_json(PLUGINS_DIR / name / "plugin.json")["version"]
        rows.append((f"{name}-v{version}", name, version, name in docs_plugins))
    return rows


def main() -> int:
    for tag, name, version, on_docs_site in release_tags():
        print("\t".join((tag, name, version, "true" if on_docs_site else "false")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
