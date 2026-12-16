"""Shared helpers for the sync and validation scripts. Standard library only."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

# SKILLS_REPO_ROOT lets the tests point the scripts at a scratch copy.
ROOT = Path(os.environ.get("SKILLS_REPO_ROOT") or Path(__file__).resolve().parent.parent).resolve()
PLUGINS_DIR = ROOT / "plugins"
CONFIG_PATH = ROOT / "repo.config.json"

AGENT_PLUGINS_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
AGENT_PLUGINS_MCP_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json"
ANTIGRAVITY_SCHEMA = "https://antigravity.google/schemas/v1/plugin.json"
# Where each plugin keeps its generated copies of the logo, relative to the plugin:
# padded for Antigravity, unpadded for the other harnesses, and dark for Codex.
PLUGIN_LOGO = "assets/logo.png"
PLUGIN_LOGO_UNPADDED = "assets/logo-unpadded.png"
PLUGIN_LOGO_DARK = "assets/logo-dark.png"


def load_json(path: Path):
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def dump_json(data) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def load_config() -> dict:
    return load_json(CONFIG_PATH)


def plugin_dirs() -> list[Path]:
    return sorted(p for p in PLUGINS_DIR.iterdir() if p.is_dir())


# A semantic version, with an optional pre-release or build suffix.
SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:[-+].+)?$")


def plugin_versions() -> dict[str, str]:
    """Each configured plugin's version from its plugin.json, keyed by plugin name."""
    return {
        e["name"]: str(load_json(PLUGINS_DIR / e["name"] / "plugin.json").get("version", ""))
        for e in load_config()["plugins"]
    }


def repo_version() -> str:
    """The repository's version, which every plugin.json carries.

    Raises ValueError when the plugins disagree.
    """
    versions = set(plugin_versions().values())
    if len(versions) != 1:
        raise ValueError("plugins have different versions: " + ", ".join(sorted(versions)))
    return versions.pop()


def skill_dirs(plugin_dir: Path) -> list[Path]:
    skills = plugin_dir / "skills"
    if not skills.is_dir():
        return []
    return sorted(p for p in skills.iterdir() if p.is_dir())


def antigravity_mcp_config(mcp: dict) -> dict:
    """Translate Agent Plugins mcp.json to Antigravity's mcp_config.json.

    Antigravity takes a remote server's endpoint in `serverUrl`, supports
    Streamable HTTP only, and has no `type` field.
    """
    out = {}
    for name, server in mcp.get("mcpServers", {}).items():
        kind = server.get("type")
        if kind == "streamable-http":
            entry = {"serverUrl": server["url"]}
            if "headers" in server:
                entry["headers"] = server["headers"]
        elif kind == "sse":
            raise ValueError(f"MCP server '{name}': Antigravity does not support SSE")
        else:
            entry = {k: v for k, v in server.items() if k != "type"}
        out[name] = entry
    return {"mcpServers": out}


def expected_files() -> dict[Path, str]:
    """Every generated manifest, keyed by path, as the text it should contain.

    Sources of truth:
      - repo.config.json: marketplace name, owner, repository, plugin order.
      - plugins/<name>/plugin.json: each plugin's name, version, description.
      - plugins/<name>/mcp.json: each plugin's MCP servers.
      - each skill's closing checklist: the review rubric (see expected_rubric).
    """
    cfg = load_config()
    market = cfg["marketplace"]
    owner = cfg["owner"]
    listing = cfg["listing"]
    repo_url = f"https://github.com/{cfg['repository']}"
    files: dict[Path, str] = {}

    claude_entries, codex_entries, cursor_entries = [], [], []

    for entry in cfg["plugins"]:
        name = entry["name"]
        pdir = PLUGINS_DIR / name
        manifest = load_json(pdir / "plugin.json")
        source = f"./plugins/{name}"
        mcp_path = pdir / "mcp.json"

        # Fields every per-plugin manifest shares.
        common = {
            "name": manifest["name"],
            "version": manifest["version"],
            "description": manifest["description"],
        }
        if "author" in manifest:
            common["author"] = manifest["author"]
        if "homepage" in manifest:
            common["homepage"] = manifest["homepage"]
        common["repository"] = repo_url
        for key in ("license", "keywords"):
            if key in manifest:
                common[key] = manifest[key]

        claude_plugin = {"name": common["name"], "displayName": entry["displayName"]}
        claude_plugin.update({k: v for k, v in common.items() if k != "name"})
        if mcp_path.exists():
            claude_plugin["mcpServers"] = "./mcp.json"
        # Read by Anthropic's plugin directory, not by Claude Code.
        claude_plugin["icon"] = f"./{PLUGIN_LOGO_UNPADDED}"
        claude_plugin.update({
            "documentationUrl": listing["documentationURL"],
            "supportUrl": listing["supportURL"],
            "privacyPolicyUrl": listing["privacyPolicyURL"],
            "termsOfServiceUrl": listing["termsOfServiceURL"],
        })
        files[pdir / ".claude-plugin" / "plugin.json"] = dump_json(claude_plugin)

        # Cursor finds skills/ and mcp.json at the plugin root by itself.
        cursor_plugin = {"name": common["name"], "displayName": entry["displayName"]}
        cursor_plugin.update({k: v for k, v in common.items() if k != "name"})
        cursor_plugin["logo"] = PLUGIN_LOGO_UNPADDED
        cursor_plugin["category"] = entry["category"].lower().replace(" ", "-")
        # Cursor's schema allows only name and email in author.
        if "author" in common:
            cursor_plugin["author"] = {k: v for k, v in common["author"].items() if k in ("name", "email")}
        files[pdir / ".cursor-plugin" / "plugin.json"] = dump_json(cursor_plugin)

        # Codex reads plugin.json, and takes `interface` from this file.
        codex_plugin = dict(common)
        codex_plugin["skills"] = "./skills/"
        if mcp_path.exists():
            codex_plugin["mcpServers"] = "./mcp.json"
        codex_plugin["interface"] = {
            "displayName": entry["displayName"],
            "shortDescription": manifest["description"],
            "longDescription": entry["longDescription"],
            "developerName": manifest.get("author", owner)["name"],
            "category": entry["category"],
            "websiteURL": listing["websiteURL"],
            "supportURL": listing["supportURL"],
            "privacyPolicyURL": listing["privacyPolicyURL"],
            "termsOfServiceURL": listing["termsOfServiceURL"],
            "defaultPrompt": entry["prompts"],
            "brandColor": listing["brandColor"],
            "brandColorDark": listing["brandColorDark"],
            "logo": f"./{PLUGIN_LOGO_UNPADDED}",
            "logoDark": f"./{PLUGIN_LOGO_DARK}",
            "composerIcon": f"./{PLUGIN_LOGO_UNPADDED}",
        }
        files[pdir / ".codex-plugin" / "plugin.json"] = dump_json(codex_plugin)

        antigravity = {"$schema": ANTIGRAVITY_SCHEMA, "name": common["name"],
                       "displayName": entry["displayName"]}
        antigravity.update({k: v for k, v in common.items() if k != "name"})
        # Antigravity wants a logo path inside the plugin; see expected_copies().
        antigravity["logo"] = PLUGIN_LOGO
        antigravity["category"] = entry["category"]
        antigravity["suggestedPrompts"] = entry["prompts"]
        files[pdir / ".antigravity-plugin" / "plugin.json"] = dump_json(antigravity)
        if mcp_path.exists():
            files[pdir / "mcp_config.json"] = dump_json(
                antigravity_mcp_config(load_json(mcp_path))
            )

        # `agy plugin install <github-url>` installs the plugin at the
        # repository root, so one plugin is also exposed there.
        if name == cfg["antigravity"]["rootPlugin"]:
            root_plugin = dict(antigravity)
            root_plugin["skills"] = f"{source}/skills"
            root_plugin["logo"] = cfg["logo"]
            files[ROOT / ".antigravity-plugin" / "plugin.json"] = dump_json(root_plugin)
            if mcp_path.exists():
                files[ROOT / "mcp_config.json"] = files[pdir / "mcp_config.json"]

        claude_entries.append(
            {"name": name, "displayName": entry["displayName"], "source": source,
             "description": manifest["description"], "category": entry["claudeCategory"]}
        )
        codex_entries.append(
            {
                "name": name,
                "source": {"source": "local", "path": source},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": entry["category"],
            }
        )
        cursor_entries.append(
            {"name": name, "source": source, "description": manifest["description"]}
        )

    files.update(expected_rubric(cfg))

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
    return files


# Levels a checklist rule can carry, most serious first.
LEVELS = ("Critical", "Major", "Minor")


def skill_checklist(skill_md: Path, heading: str) -> tuple[str, list[tuple[str | None, str]]]:
    """A skill's title and the rules under its `## <heading>` section.

    Each rule is `(level, bullet)`, where the level is the text of the nearest
    `### ` heading above the bullet, or None. Fenced code is ignored.
    """
    _, body = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
    title, rules, inside, level, fenced = skill_md.parent.name, [], False, None, False
    for line in body.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif fenced:
            continue
        elif line.startswith("# "):
            title = line[2:].strip()
        elif line.startswith("## "):
            inside, level = line[3:].strip() == heading, None
        elif inside and line.startswith("### "):
            level = line[4:].strip()
        elif inside and line.startswith("- "):
            rules.append((level, line))
    return title, rules


def expected_rubric(cfg: dict) -> dict[Path, str]:
    """The review rubric, built from the checklist that ends each skill.

    `rubric` in repo.config.json names the plugin, the skill that receives
    the file, and the heading of the checklist section.
    """
    spec = cfg.get("rubric")
    if not spec:
        return {}
    pdir = PLUGINS_DIR / spec["plugin"]
    target = pdir / "skills" / spec["skill"]
    if not target.is_dir():
        return {}
    parts = [
        "# Rubric\n",
        "Each section holds the rules from one skill in this plugin, taken from the checklist at the end of that "
        "skill and grouped by level. When that skill is installed, it explains each rule and the reason for it. "
        "Rules about breaking changes are in [the compatibility reference](compatibility.md).\n",
    ]
    for entry in load_skill_list(pdir):
        skill_md = pdir / "skills" / entry["name"] / "SKILL.md"
        if entry["name"] == spec["skill"] or not skill_md.exists():
            continue
        title, rules = skill_checklist(skill_md, spec["heading"])
        groups = [
            f"### {level}\n\n" + "\n".join(b for lv, b in rules if lv == level) + "\n"
            for level in LEVELS
            if any(lv == level for lv, _ in rules)
        ]
        if groups:
            parts.append(f"## {title}\n\nFrom the `{entry['name']}` skill.\n\n" + "\n".join(groups))
    return {target / spec["path"]: "\n".join(parts)}


def expected_copies() -> dict[Path, Path]:
    """Generated binary files, keyed by destination, with the file to copy.

    The logos live once in assets/. Claude, Codex, Cursor, and Antigravity
    take a logo path inside the plugin, so each plugin gets its own copies.
    """
    cfg = load_config()
    copies = {}
    for e in cfg["plugins"]:
        pdir = PLUGINS_DIR / e["name"]
        copies[pdir / PLUGIN_LOGO] = ROOT / cfg["logo"]
        copies[pdir / PLUGIN_LOGO_UNPADDED] = ROOT / cfg["logoUnpadded"]
        copies[pdir / PLUGIN_LOGO_DARK] = ROOT / cfg["logoDark"]
    return copies


# --- Skill lists ----------------------------------------------------------


def load_skill_list(plugin_dir: Path) -> list[dict]:
    """The plugin's skills, in display order, from its skills.json.

    Each entry has a `name` and a one-sentence `summary`.
    """
    path = plugin_dir / "skills.json"
    return load_json(path)["skills"] if path.exists() else []


def skill_url(cfg: dict, plugin: str, name: str) -> str:
    """Where an agent without skills support can fetch a skill."""
    site = cfg.get("docsSite", {})
    if plugin in site.get("plugins", []):
        return f"{site['baseUrl'].rstrip('/')}/{name}/SKILL.md"
    return (f"https://raw.githubusercontent.com/{cfg['repository']}/main/"
            f"plugins/{plugin}/skills/{name}/SKILL.md")


def expected_sections() -> dict[Path, dict[str, str]]:
    """Generated parts of hand-written files.

    Keyed by file, then by plugin name: the text that belongs between that
    file's `<!-- skills:<plugin>:start -->` and `<!-- skills:<plugin>:end -->`
    markers. The source is each plugin's skills.json.
    """
    cfg = load_config()
    sections: dict[Path, dict[str, str]] = {ROOT / "AGENTS.md": {}}
    for entry in cfg["plugins"]:
        plugin = entry["name"]
        skills = load_skill_list(PLUGINS_DIR / plugin)
        if skills:
            readme = "| Skill | Use it when |\n| --- | --- |\n" + "".join(
                f"| [`{s['name']}`](skills/{s['name']}/SKILL.md) | {s['summary']} |\n" for s in skills
            )
            agents = "| Task | Skill to fetch |\n| --- | --- |\n" + "".join(
                f"| {s['summary']} | [`{s['name']}`]({skill_url(cfg, plugin, s['name'])}) |\n" for s in skills
            )
        else:
            readme = agents = f"The `{plugin}` plugin has no skills.\n"
        sections[PLUGINS_DIR / plugin / "README.md"] = {plugin: readme}
        sections[ROOT / "AGENTS.md"][plugin] = agents
    return sections


def apply_sections(text: str, sections: dict[str, str]) -> str:
    """Return `text` with each marked section replaced by its generated body."""
    for name, body in sections.items():
        start, end = f"<!-- skills:{name}:start -->\n", f"<!-- skills:{name}:end -->"
        if text.count(start) != 1 or text.count(end) != 1 or text.index(start) > text.index(end):
            raise ValueError(f"expected one `{start.strip()}` marker followed by one `{end}` marker")
        head, rest = text.split(start)
        text = head + start + body + end + rest.split(end)[1]
    return text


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
