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

The plugins to publish and the URL prefix come from `docsSite` in
repo.config.json. The output directory is replaced, so nothing in it is kept.

Usage:
  python3 scripts/build_docs_skills.py <output-dir>          write the copy
  python3 scripts/build_docs_skills.py --check <output-dir>  exit 1 if the copy
      differs from what the skills in this repository would produce
"""

from __future__ import annotations

import gzip
import hashlib
import io
import shutil
import sys
import tarfile
import tempfile
from pathlib import Path

from _lib import PLUGINS_DIR, dump_json, load_config, parse_frontmatter, skill_dirs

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


def check(out: Path) -> int:
    """Compare an existing copy, byte for byte, with a fresh build."""
    with tempfile.TemporaryDirectory() as tmp:
        build(Path(tmp) / "agent-skills")
        want, have = tree(Path(tmp) / "agent-skills"), tree(out)
    problems = (
        [f"missing: {name}" for name in sorted(want.keys() - have.keys())]
        + [f"unexpected: {name}" for name in sorted(have.keys() - want.keys())]
        + [f"differs: {name}" for name in sorted(want.keys() & have.keys()) if want[name] != have[name]]
    )
    for line in problems:
        print(line)
    if problems:
        print(f"{out} is out of date. Rebuild it with scripts/build_docs_skills.py.")
        return 1
    print(f"{out} matches the skills in this repository.")
    return 0


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--check"]
    if len(args) != 1:
        print("usage: build_docs_skills.py [--check] <output-dir>", file=sys.stderr)
        return 2
    out = Path(args[0]).resolve()
    if "--check" in sys.argv[1:]:
        return check(out)
    for entry in build(out):
        print(f"{entry['type']:9} {entry['name']}")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
