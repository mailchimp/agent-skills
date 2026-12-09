#!/usr/bin/env python3
"""Regenerate every derived manifest from its source of truth.

Sources of truth:
  repo.config.json            marketplace name, owner, repository, plugin list, logo
  plugins/<name>/plugin.json  plugin name, version, description
  plugins/<name>/mcp.json     plugin MCP servers

Generated (never edit by hand):
  .claude-plugin/marketplace.json
  .agents/plugins/marketplace.json
  .cursor-plugin/marketplace.json
  .antigravity-plugin/plugin.json and mcp_config.json (repository root)
  plugins/<name>/.claude-plugin/plugin.json
  plugins/<name>/.cursor-plugin/plugin.json
  plugins/<name>/.antigravity-plugin/plugin.json
  plugins/<name>/mcp_config.json
  plugins/<name>/assets/logo.png (a copy of the logo named in repo.config.json)

Usage:
  python3 scripts/sync_manifests.py          write the generated files
  python3 scripts/sync_manifests.py --check  exit 1 if any file is stale
"""

from __future__ import annotations

import sys

from _lib import ROOT, expected_copies, expected_files


def main() -> int:
    check = "--check" in sys.argv[1:]
    stale = []
    for path, text in expected_files().items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current == text:
            continue
        stale.append(path.relative_to(ROOT))
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
    for path, source in expected_copies().items():
        data = source.read_bytes()
        if path.exists() and path.read_bytes() == data:
            continue
        stale.append(path.relative_to(ROOT))
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    if check and stale:
        for rel in stale:
            print(f"stale: {rel}")
        print("Run: python3 scripts/sync_manifests.py")
        return 1
    for rel in stale:
        print(f"wrote {rel}")
    if not stale:
        print("All generated manifests are up to date.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
