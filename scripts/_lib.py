"""Shared helpers for the sync and validation scripts. Standard library only."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGINS_DIR = ROOT / "plugins"
CONFIG_PATH = ROOT / "repo.config.json"

AGENT_PLUGINS_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
AGENT_PLUGINS_MCP_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json"


def load_json(path: Path):
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def dump_json(data) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def load_config() -> dict:
    return load_json(CONFIG_PATH)


def plugin_dirs() -> list[Path]:
    return sorted(p for p in PLUGINS_DIR.iterdir() if p.is_dir())


def skill_dirs(plugin_dir: Path) -> list[Path]:
    skills = plugin_dir / "skills"
    if not skills.is_dir():
        return []
    return sorted(p for p in skills.iterdir() if p.is_dir())


def gemini_mcp_servers(mcp: dict) -> dict:
    """Translate Agent Plugins mcp.json servers to Gemini CLI's shape.

    Gemini CLI selects the transport by key: `httpUrl` for Streamable HTTP,
    `url` for SSE. It has no `type` field.
    """
    out = {}
    for name, server in mcp.get("mcpServers", {}).items():
        kind = server.get("type")
        if kind == "streamable-http":
            entry = {"httpUrl": server["url"]}
        elif kind == "sse":
            entry = {"url": server["url"]}
        else:
            entry = {k: v for k, v in server.items() if k != "type"}
        if "headers" in server and kind in ("streamable-http", "sse"):
            entry["headers"] = server["headers"]
        out[name] = entry
    return out


def expected_files() -> dict[Path, str]:
    """Every generated manifest, keyed by path, as the text it should contain.

    Sources of truth:
      - repo.config.json: marketplace name, owner, plugin order.
      - plugins/<name>/plugin.json: each plugin's name, version, description.
      - plugins/<name>/mcp.json: each plugin's MCP servers.
    """
    cfg = load_config()
    market = cfg["marketplace"]
    owner = cfg["owner"]
    files: dict[Path, str] = {}

    claude_entries, codex_entries, cursor_entries = [], [], []
    manifests: dict[str, dict] = {}

    for entry in cfg["plugins"]:
        name = entry["name"]
        pdir = PLUGINS_DIR / name
        manifest = load_json(pdir / "plugin.json")
        manifests[name] = manifest
        source = f"./plugins/{name}"

        claude_plugin = {
            "name": manifest["name"],
            "version": manifest["version"],
            "description": manifest["description"],
        }
        for key in ("author", "homepage", "repository", "license", "keywords"):
            if key in manifest:
                claude_plugin[key] = manifest[key]
        if (pdir / "mcp.json").exists():
            claude_plugin["mcpServers"] = "./mcp.json"
        files[pdir / ".claude-plugin" / "plugin.json"] = dump_json(claude_plugin)

        claude_entries.append(
            {"name": name, "source": source, "description": manifest["description"]}
        )
        codex_entries.append(
            {
                "name": name,
                "source": {"source": "local", "path": source},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": entry["codexCategory"],
            }
        )
        cursor_entries.append(
            {"name": name, "source": source, "description": manifest["description"]}
        )

    files[ROOT / ".claude-plugin" / "marketplace.json"] = dump_json(
        {
            "name": market["name"],
            "description": market["description"],
            "owner": owner,
            "plugins": claude_entries,
        }
    )
    files[ROOT / ".agents" / "plugins" / "marketplace.json"] = dump_json(
        {
            "name": market["name"],
            "interface": {"displayName": market["displayName"]},
            "plugins": codex_entries,
        }
    )
    files[ROOT / ".cursor-plugin" / "marketplace.json"] = dump_json(
        {
            "name": market["name"],
            "owner": {"name": owner["name"]},
            "metadata": {"description": market["description"]},
            "plugins": cursor_entries,
        }
    )

    gem = cfg["geminiExtension"]
    extension = {
        "name": market["name"],
        "version": manifests[gem["versionFrom"]]["version"],
        "description": market["description"],
    }
    mcp_path = PLUGINS_DIR / gem["mcpFrom"] / "mcp.json"
    if mcp_path.exists():
        extension["mcpServers"] = gemini_mcp_servers(load_json(mcp_path))
    extension["contextFileName"] = gem["contextFileName"]
    files[ROOT / "gemini-extension.json"] = dump_json(extension)

    return files


# --- SKILL.md frontmatter -------------------------------------------------

_KEY = re.compile(r"^([A-Za-z0-9_-]+):(?:[ \t]+(.*))?$")


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        inner = value[1:-1]
        if value[0] == '"':
            return inner.replace('\\"', '"').replace("\\\\", "\\")
        return inner.replace("''", "'")
    return value


def parse_frontmatter(text: str) -> tuple[dict | None, str]:
    """Parse the YAML frontmatter subset that SKILL.md files use.

    Handles top-level `key: value` scalars (plain or quoted), block scalars
    (`>` and `|`), indented continuation lines, and one level of nested
    mapping (kept as a dict of strings). Returns (None, text) when the file
    has no frontmatter block.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return None, text

    data: dict = {}
    key = None
    mode = None  # "block", "plain", or "map"
    buf: list[str] = []

    def flush():
        nonlocal key, mode, buf
        if key is None:
            return
        if mode == "map":
            nested = {}
            for raw in buf:
                m = _KEY.match(raw.strip())
                if m:
                    nested[m.group(1)] = _unquote(m.group(2) or "")
            data[key] = nested
        else:
            data[key] = " ".join(s.strip() for s in buf if s.strip())
        key, mode, buf = None, None, []

    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0] in " \t":
            if key is not None:
                buf.append(line)
            continue
        flush()
        m = _KEY.match(line)
        if not m:
            raise ValueError(f"cannot parse frontmatter line: {line!r}")
        key, value = m.group(1), (m.group(2) or "").strip()
        if value in (">", "|", ">-", "|-", ">+", "|+"):
            mode = "block"
        elif value == "":
            mode = "map"
        else:
            mode = "plain"
            buf.append(_unquote(value))
    flush()
    return data, "\n".join(lines[end + 1 :])
