#!/usr/bin/env python3
"""Validate the repository. Runs locally and in CI. Standard library only.

Checks:
  1. Plugin manifests: Agent Plugins 1.0 schema URL, name rules, name matches
     the directory, plugin listed in repo.config.json, and one semantic
     version shared by every plugin.
  2. Generated manifests and skills tables match their sources (names and
     versions agree everywhere). Fix with: python3 scripts/sync_manifests.py
  3. Every SKILL.md has valid `name` and `description` frontmatter per the
     Agent Skills spec, and `name` matches its directory.
  4. Skill inventory: every skill on disk is listed in its plugin's
     skills.json with a summary, and every skill listed there exists on disk.
  5. Links in skill files are absolute https URLs, or relative paths to a
     file that exists inside the same skill folder (references/, scripts/,
     assets/).
  6. MCP config: valid Agent Plugins mcp.json; only plugins allowed to bundle
     an MCP server do.
  7. Every GitHub Action a workflow uses is pinned to a full commit SHA.
  8. `claude plugin validate .` passes, when the Claude Code CLI is installed.

Also warns (without failing) about skills that have no eval case in
plugins/<plugin>/evals/.

Usage:
  python3 scripts/validate.py              run everything
  python3 scripts/validate.py --no-claude  skip the Claude Code CLI check
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from urllib.parse import unquote

from _lib import (
    AGENT_PLUGINS_MCP_SCHEMA,
    AGENT_PLUGINS_SCHEMA,
    ROOT,
    SEMVER,
    apply_sections,
    expected_copies,
    expected_files,
    expected_sections,
    load_skill_list,
    load_config,
    load_json,
    parse_frontmatter,
    plugin_dirs,
    plugin_versions,
    LEVELS,
    skill_checklist,
    skill_dirs,
)

# Agent Plugins 1.0 section 5.5.
PLUGIN_NAME = re.compile(r"^[a-z0-9](?:[a-z0-9]|[-.](?![-.]))*[a-z0-9]$|^[a-z0-9]$")
# Agent Skills spec: 1-64 chars, a-z 0-9 and hyphens, no leading, trailing or
# doubled hyphen.
SKILL_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

# Plugins permitted to bundle an MCP server. `mailchimp-api-design` must stay free of
# MCP servers and Mailchimp-integration triggers.
MCP_ALLOWED = {"mailchimp-marketing-api"}

INLINE_LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
REF_LINK = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*<?(\S+?)>?(?:\s|$)", re.M)
HTML_LINK = re.compile(r"""(?:href|src)\s*=\s*["']([^"']+)["']""", re.I)
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
USES = re.compile(r"^\s*(?:-\s*)?uses:\s*[\"']?([^\s\"'#]+)", re.M)
PINNED = re.compile(r"@[0-9a-f]{40}$")
FENCE = re.compile(r"^(```|~~~).*?^\1[^\n]*$", re.M | re.S)
INLINE_CODE = re.compile(r"`[^`\n]*`")

errors: list[str] = []
warnings: list[str] = []


def err(path, message: str) -> None:
    rel = path.relative_to(ROOT) if hasattr(path, "relative_to") else path
    errors.append(f"{rel}: {message}")


def check_plugins() -> None:
    cfg = load_config()
    configured = [p["name"] for p in cfg["plugins"]]
    on_disk = [p.name for p in plugin_dirs()]
    for name in on_disk:
        if name not in configured:
            err(ROOT / "repo.config.json", f"plugin '{name}' is on disk but not listed")
    for name in configured:
        if name not in on_disk:
            err(ROOT / "repo.config.json", f"plugin '{name}' is listed but has no directory")

    for pdir in plugin_dirs():
        path = pdir / "plugin.json"
        if not path.exists():
            err(pdir, "missing plugin.json")
            continue
        manifest = load_json(path)
        if manifest.get("$schema") != AGENT_PLUGINS_SCHEMA:
            err(path, f"$schema must be {AGENT_PLUGINS_SCHEMA}")
        name = manifest.get("name", "")
        if not (1 <= len(name) <= 64 and PLUGIN_NAME.match(name)):
            err(path, f"invalid plugin name '{name}'")
        if name != pdir.name:
            err(path, f"name '{name}' does not match directory '{pdir.name}'")
        if not SEMVER.match(str(manifest.get("version", ""))):
            err(path, "version must be a semantic version (e.g. 1.2.3)")
        desc = manifest.get("description")
        if not desc:
            err(path, "description is required")
        elif "\n" in desc or len(desc) > 300:
            err(path, "description must be one paragraph of at most 300 characters; "
                      "catalogs show it in a list. Put longer text in README.md")
        if manifest.get("license") != "Apache-2.0":
            err(path, "license must be Apache-2.0")
        allowed = {
            "$schema", "name", "version", "description", "author", "homepage",
            "repository", "license", "keywords", "extensions",
        }
        for key in manifest:
            if key not in allowed:
                err(path, f"unknown top-level field '{key}' (Agent Plugins 1.0 is a closed schema)")
        if not (pdir / "README.md").exists():
            err(pdir, "missing README.md")

    # One version for the repository; see "Releasing" in CONTRIBUTING.md.
    if not errors and len(set(plugin_versions().values())) > 1:
        listed = ", ".join(f"{n} {v}" for n, v in plugin_versions().items())
        err(ROOT / "plugins", f"every plugin.json must have the same version ({listed}); "
                              "run scripts/version.py X.Y.Z")


def check_generated() -> None:
    for path, text in expected_files().items():
        if not path.exists():
            err(path, "missing generated manifest; run scripts/sync_manifests.py")
        elif path.read_text(encoding="utf-8") != text:
            err(path, "out of date with its source; run scripts/sync_manifests.py")
    for path, sections in expected_sections().items():
        if not path.exists():
            continue
        current = path.read_text(encoding="utf-8")
        try:
            if apply_sections(current, sections) != current:
                err(path, "skills table is out of date with skills.json; run scripts/sync_manifests.py")
        except ValueError as exc:
            err(path, str(exc))
    for path, source in expected_copies().items():
        if not source.is_file():
            err(source, "logo named in repo.config.json does not exist")
        elif not path.exists():
            err(path, "missing generated copy of the logo; run scripts/sync_manifests.py")
        elif path.read_bytes() != source.read_bytes():
            err(path, f"differs from {source.relative_to(ROOT)}; run scripts/sync_manifests.py")


def check_links(path, body: str, skill_dir) -> None:
    """Links are absolute https URLs, or point at a file in the same skill.

    A skill folder is copied as a unit (into a project, onto the docs site),
    so a relative link is safe only while it stays inside that folder.
    """
    text = INLINE_CODE.sub("", FENCE.sub("", body))
    targets = INLINE_LINK.findall(text) + REF_LINK.findall(text) + HTML_LINK.findall(text)
    root = skill_dir.resolve()
    for target in targets:
        if target.startswith("https://") or target.startswith("#"):
            continue
        if target.startswith("mailto:"):
            err(path, f"email links are not allowed in skills: {target}")
        elif target.startswith("http://"):
            err(path, f"link must use https: {target}")
        elif SCHEME.match(target):
            err(path, f"link must be https or a path inside the skill folder: {target}")
        elif target.startswith("/"):
            err(path, f"root-relative link; use an absolute https:// URL: {target}")
        else:
            rel = unquote(target.split("#", 1)[0].split("?", 1)[0])
            dest = (path.parent / rel).resolve()
            if dest != root and root not in dest.parents:
                err(path, f"relative link leaves the skill folder; use an absolute https:// URL: {target}")
            elif not dest.is_file():
                err(path, f"relative link points at a file that does not exist: {target}")


def check_skills() -> None:
    seen: dict[str, str] = {}
    for pdir in plugin_dirs():
        present = set()

        for sdir in skill_dirs(pdir):
            skill_md = sdir / "SKILL.md"
            if not skill_md.exists():
                err(sdir, "skill directory has no SKILL.md")
                continue
            present.add(sdir.name)
            try:
                meta, body = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
            except ValueError as exc:
                err(skill_md, str(exc))
                continue
            if meta is None:
                err(skill_md, "missing YAML frontmatter")
                continue

            name = meta.get("name")
            if not isinstance(name, str) or not name:
                err(skill_md, "frontmatter `name` is required")
            else:
                if not (len(name) <= 64 and SKILL_NAME.match(name)):
                    err(skill_md, f"invalid skill name '{name}'")
                if name != sdir.name:
                    err(skill_md, f"name '{name}' does not match directory '{sdir.name}'")
                if name in seen:
                    err(skill_md, f"skill name '{name}' is also used in plugin '{seen[name]}'")
                seen[name] = pdir.name

            desc = meta.get("description")
            if not isinstance(desc, str) or not desc:
                err(skill_md, "frontmatter `description` is required")
            elif len(desc) > 1024:
                err(skill_md, f"description is {len(desc)} characters; the limit is 1024")

            if len(body.splitlines()) > 500:
                err(skill_md, "body is over 500 lines; move detail into references/")

            for md in sorted(sdir.rglob("*.md")):
                text = md.read_text(encoding="utf-8")
                check_links(md, parse_frontmatter(text)[1] if md == skill_md else text, sdir)

        # Eval cases are directories under evals/ named after the skill they
        # exercise: <skill-name> or <skill-name>-<what-it-checks>.
        evals = pdir / "evals"
        cases = [c.name for c in evals.iterdir() if c.is_dir()] if evals.is_dir() else []
        for name in sorted(present):
            if not any(c == name or c.startswith(name + "-") for c in cases):
                warnings.append(f"{pdir.relative_to(ROOT)}: skill '{name}' has no eval case in evals/")

        # skills.json is the source for every list of this plugin's skills.
        listing = pdir / "skills.json"
        if not listing.exists():
            err(pdir, "missing skills.json")
        else:
            entries = load_skill_list(pdir)
            names = [e.get("name") for e in entries]
            for name in sorted({n for n in names if names.count(n) > 1}):
                err(listing, f"skill '{name}' is listed more than once")
            for e in entries:
                summary = e.get("summary")
                if not isinstance(summary, str) or not summary.strip():
                    err(listing, f"skill '{e.get('name')}' needs a one-sentence `summary`")
                elif "\n" in summary or "|" in summary:
                    err(listing, f"skill '{e.get('name')}': summary must be one line without `|`")
            for name in sorted(present - set(names)):
                err(listing, f"skill '{name}' is on disk but not listed")
            for name in sorted(set(names) - present):
                err(listing, f"skill '{name}' is listed but does not exist on disk")

        # Skills are auto-discovered from skills/ by every target. If a
        # manifest ever lists skill paths explicitly, they must exist.
        for manifest_path in (pdir / ".claude-plugin" / "plugin.json",):
            if manifest_path.exists():
                declared = load_json(manifest_path).get("skills")
                for item in [declared] if isinstance(declared, str) else declared or []:
                    if not (pdir / item).exists():
                        err(manifest_path, f"declared skills path does not exist: {item}")


def check_rubric() -> None:
    """Every skill beside the reviewer contributes a checklist to its rubric."""
    spec = load_config().get("rubric")
    if not spec:
        return
    pdir = ROOT / "plugins" / spec["plugin"]
    if not (pdir / "skills" / spec["skill"]).is_dir():
        return
    for sdir in skill_dirs(pdir):
        skill_md = sdir / "SKILL.md"
        if sdir.name == spec["skill"] or not skill_md.exists():
            continue
        try:
            _, rules = skill_checklist(skill_md, spec["heading"])
        except ValueError:
            continue
        if not rules:
            err(skill_md, f"no checklist under `## {spec['heading']}`; "
                          f"the {spec['skill']} rubric is built from it")
        for level, bullet in rules:
            if level not in LEVELS:
                err(skill_md, "checklist rule has no level; put it under "
                              f"{', '.join('### ' + lv for lv in LEVELS)}: {bullet[:60]}")


def check_mcp() -> None:
    for pdir in plugin_dirs():
        path = pdir / "mcp.json"
        if (pdir / ".mcp.json").exists():
            err(pdir / ".mcp.json", "use mcp.json (Agent Plugins); it is the single MCP source")
        if not path.exists():
            continue
        if pdir.name not in MCP_ALLOWED:
            err(path, f"plugin '{pdir.name}' must not bundle an MCP server")
        mcp = load_json(path)
        if mcp.get("$schema") != AGENT_PLUGINS_MCP_SCHEMA:
            err(path, f"$schema must be {AGENT_PLUGINS_MCP_SCHEMA}")
        if set(mcp) - {"$schema", "mcpServers"}:
            err(path, "only $schema and mcpServers are allowed at the top level")
        for name, server in mcp.get("mcpServers", {}).items():
            kind = server.get("type")
            if kind not in ("streamable-http", "sse", "stdio"):
                err(path, f"server '{name}': type must be streamable-http, sse or stdio")
            if kind in ("streamable-http", "sse") and not str(server.get("url", "")).startswith("https://"):
                err(path, f"server '{name}': url must be an absolute https URL")


def check_claude_cli() -> None:
    exe = shutil.which("claude")
    if exe is None:
        print("skip: Claude Code CLI not installed; `claude plugin validate .` not run")
        return
    result = subprocess.run(
        [exe, "plugin", "validate", "."], cwd=ROOT, capture_output=True, text=True
    )
    output = (result.stdout + result.stderr).strip()
    if result.returncode != 0:
        errors.append("claude plugin validate . failed:\n" + output)
    else:
        print("claude plugin validate .: " + (output.splitlines()[-1] if output else "passed"))


def check_workflows() -> None:
    """The repository requires actions to be pinned to a full commit SHA.

    A tag such as v4 can be moved to different code; a commit SHA cannot.
    Pin with `pinact run`, which also writes the version as a comment.
    """
    workflows = ROOT / ".github" / "workflows"
    if not workflows.is_dir():
        return
    for path in sorted(list(workflows.glob("*.yml")) + list(workflows.glob("*.yaml"))):
        for ref in USES.findall(path.read_text(encoding="utf-8")):
            # Actions in this repository and Docker images are not version tags.
            if ref.startswith("./") or ref.startswith("docker://"):
                continue
            if not PINNED.search(ref):
                err(path, f"action is not pinned to a full commit SHA: {ref} (run `pinact run`)")


def main() -> int:
    check_plugins()
    if not errors:
        check_generated()
    check_skills()
    check_rubric()
    check_mcp()
    check_workflows()
    if "--no-claude" not in sys.argv[1:]:
        check_claude_cli()

    for message in warnings:
        print(f"warning: {message}")
    if errors:
        print(f"\n{len(errors)} problem(s):")
        for message in errors:
            print(f"  - {message}")
        return 1
    skills = sum(len(skill_dirs(p)) for p in plugin_dirs())
    print(f"OK: {len(plugin_dirs())} plugins, {skills} skills.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
