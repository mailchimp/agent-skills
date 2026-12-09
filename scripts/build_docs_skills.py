#!/usr/bin/env python3
"""Build the docs site's copy of the skills. Standard library only.

Writes the tree the docs site serves at /.well-known/agent-skills/, in the
Agent Skills discovery format, version 0.2.0
(https://github.com/cloudflare/agent-skills-discovery-rfc):

  index.json              one entry per skill: name, type, description, url, digest
  <skill>/SKILL.md        every skill, with any references/ files beside it
  <skill>.tar.gz          only for a skill that has files besides SKILL.md

A skill that is a single SKILL.md is indexed as `skill-md`. A skill with
supporting files is indexed as `archive`, because an installer that fetches
only SKILL.md would leave its relative links broken.

With --docs-yml, it also rewrites the list of skills that the docs site shows
in its "Install the Mailchimp skills" page action: the `skills:` list inside
`page-actions:` in the site's docs.yml. Each item gets the skill's name, its
summary from the plugin README table, and its published URL. The rest of the
file is left as it is.

The plugins to publish, the URL prefix for the index, and the public base URL
come from `docsSite` in repo.config.json. The output directory is replaced, so
nothing in it is kept.

Usage:
  python3 scripts/build_docs_skills.py [--docs-yml <file>] <output-dir>
      write the copy, and update docs.yml when it is given
  python3 scripts/build_docs_skills.py --check [--docs-yml <file>] <output-dir>
      exit 1 if either differs from what this repository would produce
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import re
import shutil
import sys
import tarfile
import tempfile
import textwrap
from pathlib import Path

from _lib import (
    PLUGINS_DIR,
    dump_json,
    load_config,
    parse_frontmatter,
    skill_dirs,
    skill_summaries,
)

INDEX_SCHEMA = "https://schemas.agentskills.io/discovery/0.2.0/schema.json"
SKIP = {".DS_Store"}


def skill_files(sdir: Path) -> list[Path]:
    return sorted(
        p for p in sdir.rglob("*")
        if p.is_file() and not p.is_symlink() and p.name not in SKIP
    )


def archive(sdir: Path, files: list[Path]) -> bytes:
    """A .tar.gz of the skill with SKILL.md at its root.

    Names are sorted and timestamps and owners are zeroed, so the same skill
    always produces the same bytes and the same digest.
    """
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for path in files:
            info = tarfile.TarInfo(path.relative_to(sdir).as_posix())
            data = path.read_bytes()
            info.size = len(data)
            info.mode = 0o644
            tar.addfile(info, io.BytesIO(data))
    out = io.BytesIO()
    with gzip.GzipFile(fileobj=out, mode="wb", mtime=0) as gz:
        gz.write(raw.getvalue())
    return out.getvalue()


def digest(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def build(out: Path) -> list[dict]:
    site = load_config()["docsSite"]
    prefix = site.get("urlPrefix", "")
    if out.exists():
        # Refuse to empty a directory that isn't a previous build.
        if any(out.iterdir()) and not (out / "index.json").is_file():
            raise SystemExit(f"{out} is not empty and has no index.json; refusing to replace it")
        shutil.rmtree(out)
    out.mkdir(parents=True)

    entries = []
    for plugin in site["plugins"]:
        for sdir in skill_dirs(PLUGINS_DIR / plugin):
            files = skill_files(sdir)
            meta, _ = parse_frontmatter((sdir / "SKILL.md").read_text(encoding="utf-8"))
            for path in files:
                dest = out / sdir.name / path.relative_to(sdir)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, dest)
            if len(files) == 1:
                kind, rel, data = "skill-md", f"{sdir.name}/SKILL.md", files[0].read_bytes()
            else:
                kind, rel, data = "archive", f"{sdir.name}.tar.gz", archive(sdir, files)
                (out / rel).write_bytes(data)
            entries.append({
                "name": meta["name"],
                "type": kind,
                "description": meta["description"],
                "url": prefix + rel,
                "digest": digest(data),
            })

    entries.sort(key=lambda e: e["name"])
    (out / "index.json").write_text(
        dump_json({"$schema": INDEX_SCHEMA, "skills": entries}), encoding="utf-8"
    )
    return entries


def tree(root: Path) -> dict[str, bytes]:
    if not root.is_dir():
        return {}
    return {
        p.relative_to(root).as_posix(): p.read_bytes()
        for p in root.rglob("*") if p.is_file() and p.name not in SKIP
    }


def docs_yml_items(indent: str) -> list[str]:
    """The page-action list items, one per published skill, as YAML lines."""
    site = load_config()["docsSite"]
    base = site["baseUrl"].rstrip("/")
    lines = []
    skills = []
    for plugin in site["plugins"]:
        summaries = skill_summaries(PLUGINS_DIR / plugin)
        for sdir in skill_dirs(PLUGINS_DIR / plugin):
            if sdir.name not in summaries:
                raise SystemExit(
                    f"skill '{sdir.name}' has no summary row in plugins/{plugin}/README.md"
                )
            skills.append((sdir.name, summaries[sdir.name]))
    for name, summary in sorted(skills):
        lines.append(f"{indent}- name: {name}")
        lines.append(f"{indent}  description: >-")
        lines += textwrap.wrap(
            summary, width=80, initial_indent=indent + "    ",
            subsequent_indent=indent + "    ", break_long_words=False, break_on_hyphens=False,
        )
        lines.append(f"{indent}  url: {base}/{name}/SKILL.md")
    return lines


def rewrite_docs_yml(text: str) -> str:
    """Replace the skills list inside `page-actions:` and keep everything else.

    The list is found by its position, because this script has no YAML parser:
    a `skills:` key, nested under the top-level `page-actions:` key, whose next
    line begins a list item.
    """
    lines = text.split("\n")
    try:
        start = lines.index("page-actions:")
    except ValueError:
        raise SystemExit("docs.yml has no top-level `page-actions:` key")
    end = next(
        (i for i in range(start + 1, len(lines)) if re.match(r"\S", lines[i]) and not lines[i].startswith("#")),
        len(lines),
    )
    keys = [
        i for i in range(start + 1, end - 1)
        if re.fullmatch(r"\s+skills:\s*", lines[i]) and re.match(r"\s+- ", lines[i + 1])
    ]
    if len(keys) != 1:
        raise SystemExit(f"expected one skills list under `page-actions:` in docs.yml, found {len(keys)}")
    key = keys[0]
    depth = len(lines[key]) - len(lines[key].lstrip())
    stop = key + 1
    while stop < len(lines) and (
        not lines[stop].strip() or len(lines[stop]) - len(lines[stop].lstrip()) > depth
    ):
        stop += 1
    # Blank lines after the list belong to whatever follows it.
    while not lines[stop - 1].strip():
        stop -= 1
    return "\n".join(lines[: key + 1] + docs_yml_items(" " * (depth + 2)) + lines[stop:])


def check(out: Path, docs_yml: Path | None) -> int:
    """Compare an existing copy, byte for byte, with a fresh build."""
    with tempfile.TemporaryDirectory() as tmp:
        build(Path(tmp) / "agent-skills")
        want, have = tree(Path(tmp) / "agent-skills"), tree(out)
    problems = (
        [f"missing: {name}" for name in sorted(want.keys() - have.keys())]
        + [f"unexpected: {name}" for name in sorted(have.keys() - want.keys())]
        + [f"differs: {name}" for name in sorted(want.keys() & have.keys()) if want[name] != have[name]]
    )
    if docs_yml is not None:
        current = docs_yml.read_text(encoding="utf-8")
        if rewrite_docs_yml(current) != current:
            problems.append(f"differs: skills list in {docs_yml.name}")
    for line in problems:
        print(line)
    if problems:
        print("The docs site copy is out of date. Rebuild it with scripts/build_docs_skills.py.")
        return 1
    print("The docs site copy matches the skills in this repository.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the docs site's copy of the skills.")
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--docs-yml", type=Path, help="the docs site's docs.yml, to update its skills list")
    parser.add_argument("--check", action="store_true", help="compare instead of writing")
    args = parser.parse_args()
    out = args.output_dir.resolve()
    if args.check:
        return check(out, args.docs_yml)
    # Fail on a docs.yml problem before replacing the output directory.
    new_yml = rewrite_docs_yml(args.docs_yml.read_text(encoding="utf-8")) if args.docs_yml else None
    for entry in build(out):
        print(f"{entry['type']:9} {entry['name']}")
    print(f"Wrote {out}")
    if new_yml is not None:
        args.docs_yml.write_text(new_yml, encoding="utf-8")
        print(f"Updated the skills list in {args.docs_yml}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
