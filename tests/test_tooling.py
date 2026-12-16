"""Tests for scripts/sync_manifests.py and scripts/validate.py.

Each test copies the repository into a scratch directory, changes one thing,
and runs the real scripts against the copy. Standard library only.

Run: python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

from _lib import antigravity_mcp_config, parse_frontmatter  # noqa: E402

GOOD_SKILL = """---
name: {name}
description: Use when testing the validator. Covers the case the tests need.
---

# Test skill

See [the docs](https://mailchimp.com/developer/marketing/).
"""


class RepoCopy(unittest.TestCase):
    """A scratch copy of the repository that the scripts run against."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "repo"
        shutil.copytree(
            REPO,
            self.root,
            ignore=shutil.ignore_patterns(".git", "__pycache__", "results", "node_modules"),
        )
        self.addCleanup(self.tmp.cleanup)

    def run_script(self, name: str, *args: str) -> subprocess.CompletedProcess:
        env = dict(os.environ, SKILLS_REPO_ROOT=str(self.root))
        return subprocess.run(
            [sys.executable, str(REPO / "scripts" / name), *args],
            env=env, capture_output=True, text=True,
        )

    def validate(self) -> subprocess.CompletedProcess:
        return self.run_script("validate.py", "--no-claude")

    def add_skill(self, plugin: str, name: str, text: str | None = None, listed: bool = True) -> Path:
        sdir = self.root / "plugins" / plugin / "skills" / name
        sdir.mkdir(parents=True)
        (sdir / "SKILL.md").write_text(text if text is not None else GOOD_SKILL.format(name=name))
        if listed:
            self.edit_json(
                f"plugins/{plugin}/skills.json",
                lambda d: d["skills"].append({"name": name, "summary": f"Summary of {name}."}),
            )
            self.run_script("sync_manifests.py")
        return sdir

    def edit_json(self, rel: str, change) -> None:
        path = self.root / rel
        data = json.loads(path.read_text())
        change(data)
        path.write_text(json.dumps(data, indent=2) + "\n")

    def assertFails(self, expected: str) -> None:
        result = self.validate()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(expected, result.stdout)


class TestRepository(RepoCopy):
    def test_repository_as_committed_is_valid(self):
        self.assertEqual(self.run_script("sync_manifests.py", "--check").returncode, 0)
        result = self.validate()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_valid_skill_passes(self):
        before = int(re.search(r"(\d+) skills", self.validate().stdout).group(1))
        self.add_skill("mailchimp-marketing-api", "do-a-thing")
        result = self.validate()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(f"{before + 1} skills", result.stdout)

    def test_skill_without_eval_case_warns_but_passes(self):
        self.add_skill("mailchimp-marketing-api", "do-a-thing")
        self.assertIn("skill 'do-a-thing' has no eval case", self.validate().stdout)
        (self.root / "plugins/mailchimp-marketing-api/evals/do-a-thing-basic").mkdir(parents=True)
        self.assertNotIn("skill 'do-a-thing' has no eval case", self.validate().stdout)


class TestSkillChecks(RepoCopy):
    def test_name_must_match_directory(self):
        self.add_skill("mailchimp-marketing-api", "do-a-thing", GOOD_SKILL.format(name="other-name"))
        self.assertFails("does not match directory")

    def test_invalid_name(self):
        self.add_skill("mailchimp-marketing-api", "Bad_Name")
        self.assertFails("invalid skill name")

    def test_description_required(self):
        self.add_skill("mailchimp-marketing-api", "do-a-thing", "---\nname: do-a-thing\n---\n\nBody.\n")
        self.assertFails("`description` is required")

    def test_description_length_limit(self):
        text = f"---\nname: do-a-thing\ndescription: {'x' * 1025}\n---\n\nBody.\n"
        self.add_skill("mailchimp-marketing-api", "do-a-thing", text)
        self.assertFails("the limit is 1024")

    def test_missing_frontmatter(self):
        self.add_skill("mailchimp-marketing-api", "do-a-thing", "# No frontmatter\n")
        self.assertFails("missing YAML frontmatter")

    def test_link_leaving_the_skill_folder_rejected(self):
        text = GOOD_SKILL.format(name="do-a-thing") + "\nSee [more](../other/SKILL.md).\n"
        self.add_skill("mailchimp-marketing-api", "do-a-thing", text)
        self.assertFails("leaves the skill folder")

    def test_link_to_file_in_skill_folder_allowed(self):
        text = GOOD_SKILL.format(name="do-a-thing") + "\nSee [errors](references/errors.md#codes).\n"
        sdir = self.add_skill("mailchimp-marketing-api", "do-a-thing", text)
        (sdir / "references").mkdir()
        (sdir / "references" / "errors.md").write_text("# Errors\n\nBack to [the skill](../SKILL.md).\n")
        self.assertEqual(self.validate().returncode, 0)

    def test_link_to_missing_file_rejected(self):
        text = GOOD_SKILL.format(name="do-a-thing") + "\nSee [errors](references/errors.md).\n"
        self.add_skill("mailchimp-marketing-api", "do-a-thing", text)
        self.assertFails("does not exist")

    def test_link_from_reference_file_leaving_skill_rejected(self):
        sdir = self.add_skill("mailchimp-marketing-api", "do-a-thing")
        (sdir / "references").mkdir()
        (sdir / "references" / "errors.md").write_text("See [x](../../other/SKILL.md).\n")
        self.assertFails("leaves the skill folder")

    def test_root_relative_link_rejected(self):
        text = GOOD_SKILL.format(name="do-a-thing") + "\nSee [more](/developer/marketing/).\n"
        self.add_skill("mailchimp-marketing-api", "do-a-thing", text)
        self.assertFails("root-relative link")

    def test_links_inside_code_are_ignored(self):
        text = GOOD_SKILL.format(name="do-a-thing") + "\n```md\n[x](./relative.md)\n```\n"
        self.add_skill("mailchimp-marketing-api", "do-a-thing", text)
        self.assertEqual(self.validate().returncode, 0)

    def test_skill_must_be_listed_in_skills_json(self):
        self.add_skill("mailchimp-marketing-api", "do-a-thing", listed=False)
        self.assertFails("skill 'do-a-thing' is on disk but not listed")

    def test_listed_skill_must_exist(self):
        self.edit_json(
            "plugins/mailchimp-api-design/skills.json",
            lambda d: d["skills"].append({"name": "ghost-skill", "summary": "Not on disk."}),
        )
        self.run_script("sync_manifests.py")
        self.assertFails("skill 'ghost-skill' is listed but does not exist")

    def test_listed_skill_needs_a_summary(self):
        self.add_skill("mailchimp-marketing-api", "do-a-thing")
        self.edit_json(
            "plugins/mailchimp-marketing-api/skills.json",
            lambda d: d["skills"][-1].update(summary=""),
        )
        self.assertFails("skill 'do-a-thing' needs a one-sentence `summary`")

    def test_skills_tables_are_generated_from_skills_json(self):
        self.add_skill("mailchimp-marketing-api", "do-a-thing")
        self.add_skill("mailchimp-api-design", "design-a-thing")
        readme = (self.root / "plugins/mailchimp-marketing-api/README.md").read_text()
        self.assertIn("| [`do-a-thing`](skills/do-a-thing/SKILL.md) | Summary of do-a-thing. |", readme)
        agents = (self.root / "AGENTS.md").read_text()
        self.assertIn(
            "| Summary of do-a-thing. | [`do-a-thing`](https://mailchimp.com/developer/"
            ".well-known/agent-skills/do-a-thing/SKILL.md) |", agents)
        self.assertIn(
            "[`design-a-thing`](https://raw.githubusercontent.com/mailchimp/marketplace/main/"
            "plugins/mailchimp-api-design/skills/design-a-thing/SKILL.md)", agents)
        self.assertNotIn("The `mailchimp-api-design` plugin has no skills.", agents)

    def test_skills_table_edited_by_hand_is_stale(self):
        readme = self.root / "plugins/mailchimp-marketing-api/README.md"
        readme.write_text(readme.read_text().replace("| Skill | Use it when |", "| Skill | When |"))
        self.assertFails("skills table is out of date with skills.json")
        self.assertEqual(self.run_script("sync_manifests.py", "--check").returncode, 1)

    def test_missing_skills_markers_are_reported(self):
        agents = self.root / "AGENTS.md"
        agents.write_text(agents.read_text().replace("<!-- skills:mailchimp-api-design:end -->", ""))
        self.assertFails("<!-- skills:mailchimp-api-design:start -->")

    def test_rubric_follows_a_skills_checklist(self):
        rubric = self.root / "plugins/mailchimp-api-design/skills/review-api-design/references/rubric.md"
        skill = self.root / "plugins/mailchimp-api-design/skills/design-pagination/SKILL.md"
        skill.write_text(skill.read_text() + "- A rule added by the test.\n")
        self.assertFails("references/rubric.md")
        self.run_script("sync_manifests.py")
        self.assertIn("- A rule added by the test.", rubric.read_text())
        self.assertEqual(self.validate().returncode, 0)

    def test_new_design_skill_joins_the_rubric(self):
        text = GOOD_SKILL.format(name="design-something") + "\n## Before You Ship\n\n### Major\n\n- The new rule holds.\n"
        self.add_skill("mailchimp-api-design", "design-something", text)
        rubric = self.root / "plugins/mailchimp-api-design/skills/review-api-design/references/rubric.md"
        self.assertIn("From the `design-something` skill.", rubric.read_text())
        self.assertIn("- The new rule holds.", rubric.read_text())

    def set_checklist(self, skill: str, checklist: str) -> Path:
        """Replace a design skill's `## Before You Ship` section in the copy."""
        path = self.root / "plugins/mailchimp-api-design/skills" / skill / "SKILL.md"
        head = path.read_text().split("## Before You Ship")[0]
        path.write_text(head + "## Before You Ship\n\n" + checklist)
        return path

    def rubric_text(self) -> str:
        self.run_script("sync_manifests.py")
        return (
            self.root / "plugins/mailchimp-api-design/skills/review-api-design/references/rubric.md"
        ).read_text()

    def test_rubric_groups_rules_by_level(self):
        self.set_checklist(
            "design-pagination",
            "### Minor\n\n- The minor rule.\n\n### Major\n\n- The major rule.\n",
        )
        section = self.rubric_text().split("From the `design-pagination` skill.")[1].split("\n## ")[0]
        self.assertIn("### Major\n\n- The major rule.", section)
        self.assertIn("### Minor\n\n- The minor rule.", section)
        self.assertLess(section.index("### Major"), section.index("### Minor"))

    def test_checklist_rule_without_a_level_is_rejected(self):
        self.set_checklist("design-pagination", "- An unleveled rule.\n\n### Major\n\n- The major rule.\n")
        self.assertFails("checklist rule has no level")
        self.assertNotIn("An unleveled rule.", self.rubric_text())

    def test_checklist_heading_that_is_not_a_level_is_rejected(self):
        self.set_checklist("design-pagination", "### Important\n\n- The important rule.\n")
        self.assertFails("checklist rule has no level")

    def test_title_ignores_headings_inside_code_fences(self):
        self.set_checklist("author-openapi-descriptions", "### Minor\n\n- The minor rule.\n")
        rubric = self.rubric_text()
        self.assertNotIn("## Good: the schema", rubric)
        self.assertIn("\n## Author OpenAPI Descriptions\n", rubric)

    def test_bullets_inside_code_fences_are_not_rules(self):
        self.set_checklist(
            "design-pagination",
            "### Major\n\n- The major rule.\n\n```yaml\n- not a rule\n```\n",
        )
        self.assertNotIn("- not a rule", self.rubric_text())

    def test_design_skill_without_a_checklist_is_rejected(self):
        self.add_skill("mailchimp-api-design", "design-something")
        self.assertFails("no checklist under `## Before You Ship`")

    def test_skill_names_are_unique_across_plugins(self):
        self.add_skill("mailchimp-marketing-api", "do-a-thing")
        self.add_skill("mailchimp-api-design", "do-a-thing")
        self.assertFails("is also used in plugin")


class TestReportTemplate(RepoCopy):
    TEMPLATE = "plugins/mailchimp-api-design/skills/review-api-design/assets/report-template.html"
    REQUIRED = {"api", "reviewed", "source", "date", "grade", "meaning", "counts", "areas", "changes", "findings",
                "design"}
    FONTS = "https://mailchimp.com/cdn/product/fonts/mailchimp/"

    def template(self) -> str:
        return (self.root / self.TEMPLATE).read_text(encoding="utf-8")

    def test_template_ships_with_one_empty_data_block_near_the_top(self):
        text = self.template()
        blocks = re.findall(r'<script type="application/json" id="review-data">(.*?)</script>', text, re.S)
        self.assertEqual(len(blocks), 1)
        self.assertEqual(json.loads(blocks[0]), {})
        self.assertLess(text.index('id="review-data"'), text.index("<style>"))

    def test_template_requires_the_documented_fields(self):
        listed = re.search(r"var REQUIRED = \[(.*?)\];", self.template()).group(1)
        self.assertEqual(set(re.findall(r"'(\w+)'", listed)), self.REQUIRED)

    def test_documented_example_is_valid_report_data(self):
        doc = (self.root / self.TEMPLATE).parent.parent / "references" / "report-data.md"
        text = doc.read_text(encoding="utf-8")
        data = json.loads(re.search(r"```json\n(.*?)\n```", text, re.S).group(1))
        self.assertLessEqual(self.REQUIRED, set(data))
        self.assertLessEqual({"departures", "suggestions", "not_judged", "previous"}, set(data))

    def build(self, data) -> tuple[subprocess.CompletedProcess, Path]:
        skill = (self.root / self.TEMPLATE).parent.parent
        source = self.root / "out" / "api-design-review-data.json"
        source.parent.mkdir(exist_ok=True)
        source.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(skill / "scripts" / "build_report.py"), str(source)],
            capture_output=True, text=True,
        )
        target = Path(json.loads(result.stdout)["report"]) if result.returncode == 0 else source.parent
        return result, target

    def example(self) -> dict:
        doc = (self.root / self.TEMPLATE).parent.parent / "references" / "report-data.md"
        return json.loads(re.search(r"```json\n(.*?)\n```", doc.read_text(encoding="utf-8"), re.S).group(1))

    @staticmethod
    def without_time(data: dict) -> dict:
        return {key: value for key, value in data.items() if key != "time"}

    def test_script_requires_the_fields_the_template_requires(self):
        script = (self.root / self.TEMPLATE).parent.parent / "scripts" / "build_report.py"
        listed = re.search(r"REQUIRED = \((.*?)\)", script.read_text(encoding="utf-8")).group(1)
        self.assertEqual(set(re.findall(r'"(\w+)"', listed)), self.REQUIRED)

    def test_script_fills_the_data_block_and_changes_nothing_else(self):
        data = self.example()
        result, target = self.build(data)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = target.read_text(encoding="utf-8")
        blocks = re.findall(r'<script type="application/json" id="review-data">(.*?)</script>', report, re.S)
        self.assertEqual(len(blocks), 1)
        self.assertEqual(self.without_time(json.loads(blocks[0])), data)
        self.assertEqual(report.replace(blocks[0], "\n{}\n"), self.template())

    def test_script_escapes_less_than_in_the_data(self):
        data = self.example()
        data["findings"][0]["where"] = "</script><script>alert(1)</script>"
        result, target = self.build(data)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = target.read_text(encoding="utf-8")
        block = re.search(r'id="review-data">(.*?)</script>', report, re.S).group(1)
        self.assertNotIn("<", block)
        self.assertEqual(self.without_time(json.loads(block)), data)

    def test_script_rejects_data_with_a_required_field_missing(self):
        data = self.example()
        del data["grade"]
        result, target = self.build(data)
        self.assertEqual(result.returncode, 3)
        self.assertIn("grade", result.stderr)
        self.assertEqual([p.name for p in target.iterdir()], ["api-design-review-data.json"])

    def test_script_rejects_data_that_is_not_json(self):
        result, target = self.build("{not json")
        self.assertEqual(result.returncode, 3)
        self.assertIn("isn't valid JSON", result.stderr)
        self.assertEqual([p.name for p in target.iterdir()], ["api-design-review-data.json"])

    def test_script_names_the_files_for_the_api_and_the_time(self):
        data = self.example()
        result, target = self.build(data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertRegex(target.name, r"^api-design-review-rental-api-\d{4}-\d\d-\d\d-\d{6}\.html$")
        kept = Path(json.loads(result.stdout)["data"])
        self.assertEqual(kept, target.with_suffix(".json"))
        self.assertEqual(self.without_time(json.loads(kept.read_text(encoding="utf-8"))), data)
        self.assertFalse((target.parent / "api-design-review-data.json").exists())

    def test_script_stamps_the_local_time(self):
        data = self.example()
        data["time"] = "wrong"
        result, target = self.build(data)
        self.assertEqual(result.returncode, 0, result.stderr)
        block = re.search(r'id="review-data">(.*?)</script>', target.read_text(encoding="utf-8"), re.S).group(1)
        kept = json.loads(target.with_suffix(".json").read_text(encoding="utf-8"))
        for stamped in (json.loads(block), kept):
            self.assertRegex(stamped["time"], r"^\d\d:\d\d( \S+)?$")

    def test_template_draws_the_design_in_collapsed_sections(self):
        text = self.template()
        for needle in ("function design(", "'Design under Review'", "el('details'"):
            self.assertIn(needle, text)
        drawn = text.split("function operation(")[1].split("\n  function ")[0]
        self.assertNotIn("open", drawn)
        parts = re.search(r"\[([\w, ]+)\]\.forEach\(function \(part\)", text).group(1)
        self.assertEqual(parts.split(", ")[-1], "design")

    def test_script_keeps_every_earlier_review(self):
        reports = set()
        for _ in range(3):
            result, target = self.build(self.example())
            self.assertEqual(result.returncode, 0, result.stderr)
            reports.add(target)
        self.assertEqual(len(reports), 3)
        self.assertEqual(len(list(target.parent.iterdir())), 6)

    def test_skill_grants_only_the_report_script(self):
        skill = (self.root / self.TEMPLATE).parent.parent / "SKILL.md"
        meta, body = parse_frontmatter(skill.read_text(encoding="utf-8"))
        command = 'python3 "${CLAUDE_SKILL_DIR}/scripts/build_report.py"'
        self.assertEqual(meta["allowed-tools"], f"Bash({command} *)")
        self.assertIn(command, body)

    def test_template_loads_nothing_but_the_fonts(self):
        text = self.template()
        self.assertNotRegex(text, r"<script[^>]*\bsrc\s*=")
        self.assertNotRegex(text, r"<link\b")
        for url in re.findall(r"""url\(\s*['"]?(https?://[^'")\s]+)""", text):
            self.assertTrue(url.startswith(self.FONTS), url)
        for url in re.findall(r"""href\s*=\s*["'](https?://[^"']+)""", text):
            self.assertIn(url, {"https://mailchimp.com/developer/", "https://github.com/mailchimp/marketplace"})

    def test_template_records_the_prism_version_and_license(self):
        self.assertIn("Prism 1.30.0, MIT License", self.template())
        self.assertIn("Prism 1.30.0", (self.root / "NOTICE").read_text())


class TestWorkflowChecks(RepoCopy):
    def write_workflow(self, uses: str) -> None:
        wdir = self.root / ".github" / "workflows"
        wdir.mkdir(parents=True, exist_ok=True)
        (wdir / "extra.yml").write_text(
            f"on: push\njobs:\n  a:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: {uses}\n"
        )

    def test_action_pinned_to_tag_rejected(self):
        self.write_workflow("actions/checkout@v4")
        self.assertFails("not pinned to a full commit SHA")

    def test_action_pinned_to_short_sha_rejected(self):
        self.write_workflow("actions/checkout@3d3c42e")
        self.assertFails("not pinned to a full commit SHA")

    def test_action_pinned_to_full_sha_allowed(self):
        self.write_workflow("actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1")
        self.write_workflow("./.github/actions/local")
        self.assertEqual(self.validate().returncode, 0)


class TestManifestChecks(RepoCopy):
    def test_description_change_without_sync_is_stale(self):
        self.edit_json("plugins/mailchimp-api-design/plugin.json", lambda m: m.update(description="Changed."))
        self.assertEqual(self.run_script("sync_manifests.py", "--check").returncode, 1)
        self.assertFails("out of date with its source")

    def test_plugin_logo_copy_must_match_source(self):
        for name in ("logo.png", "logo-unpadded.png", "logo-dark.png"):
            with self.subTest(name=name):
                (self.root / "plugins" / "mailchimp-api-design" / "assets" / name).write_bytes(b"not the logo")
                self.assertEqual(self.run_script("sync_manifests.py", "--check").returncode, 1)
                self.assertFails("run scripts/sync_manifests.py")
                self.assertEqual(self.run_script("sync_manifests.py").returncode, 0)
                self.assertEqual(self.validate().returncode, 0)

    def test_sync_propagates_version_everywhere(self):
        self.assertEqual(self.run_script("version.py", "9.9.9").returncode, 0)
        self.assertEqual(self.validate().returncode, 0)
        for plugin in ("mailchimp-marketing-api", "mailchimp-api-design"):
            for rel in (".claude-plugin", ".cursor-plugin", ".antigravity-plugin"):
                data = json.loads((self.root / "plugins" / plugin / rel / "plugin.json").read_text())
                self.assertEqual(data["version"], "9.9.9", f"{plugin} {rel}")

    def test_display_name_propagates_to_each_manifest(self):
        self.edit_json("repo.config.json", lambda c: c["plugins"][1].update(displayName="Renamed Display"))
        self.run_script("sync_manifests.py")
        pdir = self.root / "plugins/mailchimp-api-design"
        for rel in (".claude-plugin", ".cursor-plugin", ".antigravity-plugin"):
            self.assertEqual(json.loads((pdir / rel / "plugin.json").read_text())["displayName"], "Renamed Display", rel)
        codex = json.loads((pdir / ".codex-plugin/plugin.json").read_text())
        self.assertEqual(codex["interface"]["displayName"], "Renamed Display")
        self.assertNotIn("$schema", codex)

    def test_listing_details_propagate_to_each_manifest(self):
        def change(c):
            c["listing"]["supportURL"] = "https://example.com/support/"
            c["plugins"][1].update(category="Productivity", prompts=["Try this."])
        self.edit_json("repo.config.json", change)
        self.run_script("sync_manifests.py")
        pdir = self.root / "plugins/mailchimp-api-design"
        manifest = lambda rel: json.loads((pdir / rel / "plugin.json").read_text())
        codex = manifest(".codex-plugin")["interface"]
        self.assertEqual(codex["supportURL"], "https://example.com/support/")
        self.assertEqual(codex["category"], "Productivity")
        self.assertEqual(codex["defaultPrompt"], ["Try this."])
        self.assertEqual(manifest(".claude-plugin")["supportUrl"], "https://example.com/support/")
        self.assertEqual(manifest(".cursor-plugin")["category"], "productivity")
        self.assertEqual(manifest(".antigravity-plugin")["suggestedPrompts"], ["Try this."])

    def test_every_manifest_points_at_the_plugin_logo(self):
        pdir = self.root / "plugins/mailchimp-api-design"
        manifest = lambda rel: json.loads((pdir / rel / "plugin.json").read_text())
        unpadded = [
            manifest(".claude-plugin")["icon"],
            manifest(".cursor-plugin")["logo"],
            manifest(".codex-plugin")["interface"]["logo"],
            manifest(".codex-plugin")["interface"]["composerIcon"],
        ]
        padded = manifest(".antigravity-plugin")["logo"]
        dark = manifest(".codex-plugin")["interface"]["logoDark"]
        self.assertEqual(dark, "./assets/logo-dark.png")
        for path in unpadded:
            self.assertEqual(path.removeprefix("./"), "assets/logo-unpadded.png")
        self.assertEqual(padded, "assets/logo.png")
        for path in [*unpadded, padded, dark]:
            self.assertTrue((pdir / path).is_file(), path)

    def test_renaming_marketplace_propagates_to_every_catalog(self):
        self.edit_json("repo.config.json", lambda c: c["marketplace"].update(name="renamed"))
        self.run_script("sync_manifests.py")
        for rel in (".claude-plugin", ".agents/plugins", ".cursor-plugin"):
            data = json.loads((self.root / rel / "marketplace.json").read_text())
            self.assertEqual(data["name"], "renamed", rel)

    def test_unknown_manifest_field_rejected(self):
        self.edit_json("plugins/mailchimp-api-design/plugin.json", lambda m: m.update(skills="./skills"))
        self.assertFails("unknown top-level field 'skills'")

    def test_long_description_rejected(self):
        self.edit_json("plugins/mailchimp-api-design/plugin.json", lambda m: m.update(description="x" * 301))
        self.assertFails("at most 300 characters")

    def test_api_design_must_not_bundle_mcp(self):
        shutil.copy(
            self.root / "plugins/mailchimp-marketing-api/mcp.json",
            self.root / "plugins/mailchimp-api-design/mcp.json",
        )
        self.run_script("sync_manifests.py")
        self.assertFails("must not bundle an MCP server")

    def test_plugin_on_disk_must_be_configured(self):
        shutil.copytree(self.root / "plugins/mailchimp-api-design", self.root / "plugins/extra")
        self.assertFails("plugin 'extra' is on disk but not listed")


class TestDocsSiteBuild(RepoCopy):
    def setUp(self):
        super().setUp()
        self.out = Path(self.tmp.name) / "site" / "agent-skills"
        self.add_skill("mailchimp-marketing-api", "plain-skill")
        with_refs = self.add_skill(
            "mailchimp-marketing-api", "skill-with-references",
            GOOD_SKILL.format(name="skill-with-references") + "\nSee [errors](references/errors.md).\n",
        )
        (with_refs / "references").mkdir()
        (with_refs / "references" / "errors.md").write_text("# Errors\n")
        self.add_skill("mailchimp-api-design", "not-for-the-docs-site")

    def build(self) -> dict:
        result = self.run_script("build_docs_skills.py", str(self.out))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        index = json.loads((self.out / "index.json").read_text())
        return {entry["name"]: entry for entry in index["skills"]}

    def digest(self, rel: str) -> str:
        return "sha256:" + hashlib.sha256((self.out / rel).read_bytes()).hexdigest()

    def test_single_file_skill_is_indexed_as_skill_md(self):
        entry = self.build()["plain-skill"]
        self.assertEqual(entry["type"], "skill-md")
        self.assertEqual(entry["url"], "plain-skill/SKILL.md")
        self.assertEqual(entry["digest"], self.digest("plain-skill/SKILL.md"))
        self.assertTrue(entry["description"].startswith("Use when testing"))

    def test_skill_with_references_is_indexed_as_archive(self):
        entry = self.build()["skill-with-references"]
        self.assertEqual(entry["type"], "archive")
        self.assertEqual(entry["url"], "skill-with-references.tar.gz")
        self.assertEqual(entry["digest"], self.digest("skill-with-references.tar.gz"))
        with tarfile.open(self.out / "skill-with-references.tar.gz") as tar:
            self.assertEqual(sorted(tar.getnames()), ["SKILL.md", "references/errors.md"])
        self.assertTrue((self.out / "skill-with-references/references/errors.md").is_file())

    def test_only_configured_plugins_are_published(self):
        self.assertNotIn("not-for-the-docs-site", self.build())

    def test_build_is_reproducible_and_drops_removed_skills(self):
        first = self.build()
        shutil.rmtree(self.root / "plugins/mailchimp-marketing-api/skills/plain-skill")
        second = self.build()
        self.assertEqual(first["skill-with-references"], second["skill-with-references"])
        self.assertNotIn("plain-skill", second)
        self.assertFalse((self.out / "plain-skill").exists())

    def test_check_passes_on_a_fresh_build_and_catches_drift(self):
        self.build()
        check = lambda: self.run_script("build_docs_skills.py", "--check", str(self.out))
        self.assertEqual(check().returncode, 0, check().stdout)
        # A published file edited by hand no longer matches its digest.
        with open(self.out / "plain-skill" / "SKILL.md", "a") as fh:
            fh.write("edited on the docs site\n")
        self.assertIn("differs: plain-skill/SKILL.md", check().stdout)
        self.build()
        # A skill changed here without rebuilding leaves a stale index.
        with open(self.root / "plugins/mailchimp-marketing-api/skills/plain-skill/SKILL.md", "a") as fh:
            fh.write("changed in this repository\n")
        result = check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("differs: index.json", result.stdout)
        self.assertIn("differs: plain-skill/SKILL.md", result.stdout)

    DOCS_YML = """title: Docs

# A comment at the top level.
page-actions:
  options:
    skills:
      title: Install the skills
      install-command: npx skills add https://example.com
      skills:
        - name: retired-skill
          description: >-
            A skill that no longer exists.
          url: https://example.com/retired-skill/SKILL.md

metadata:
  skills: not this one
"""

    def test_docs_yml_skills_list_is_replaced_and_the_rest_kept(self):
        yml = Path(self.tmp.name) / "docs.yml"
        yml.write_text(self.DOCS_YML)
        result = self.run_script("build_docs_skills.py", "--docs-yml", str(yml), str(self.out))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        text = yml.read_text()
        before, after = self.DOCS_YML.split("        - name: retired-skill")[0], "\nmetadata:\n  skills: not this one\n"
        self.assertTrue(text.startswith(before))
        self.assertTrue(text.endswith(after))
        self.assertNotIn("retired-skill", text)
        self.assertIn(
            "        - name: plain-skill\n"
            "          description: >-\n"
            "            Summary of plain-skill.\n"
            "          url: https://mailchimp.com/developer/.well-known/agent-skills/plain-skill/SKILL.md\n",
            text,
        )
        self.assertNotIn("not-for-the-docs-site", text)
        check = self.run_script("build_docs_skills.py", "--check", "--docs-yml", str(yml), str(self.out))
        self.assertEqual(check.returncode, 0, check.stdout)
        yml.write_text(self.DOCS_YML)
        check = self.run_script("build_docs_skills.py", "--check", "--docs-yml", str(yml), str(self.out))
        self.assertIn("differs: skills list in docs.yml", check.stdout)

    def test_docs_yml_without_a_skills_list_is_left_alone(self):
        yml = Path(self.tmp.name) / "docs.yml"
        yml.write_text("title: Docs\npage-actions:\n  options: {}\n")
        result = self.run_script("build_docs_skills.py", "--docs-yml", str(yml), str(self.out))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("expected one skills list", result.stdout + result.stderr)
        self.assertEqual(yml.read_text(), "title: Docs\npage-actions:\n  options: {}\n")
        self.assertFalse(self.out.exists())

    def test_url_prefix_from_config(self):
        self.edit_json("repo.config.json", lambda c: c["docsSite"].update(urlPrefix="/.well-known/agent-skills/"))
        self.assertEqual(self.build()["plain-skill"]["url"], "/.well-known/agent-skills/plain-skill/SKILL.md")

    def test_refuses_to_replace_an_unrelated_directory(self):
        self.out.mkdir(parents=True)
        (self.out / "keep.txt").write_text("not a build\n")
        result = self.run_script("build_docs_skills.py", str(self.out))
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((self.out / "keep.txt").exists())


class TestVersion(RepoCopy):
    PLUGINS = ("mailchimp-marketing-api", "mailchimp-api-design")

    def version_of(self, plugin: str) -> str:
        return json.loads((self.root / "plugins" / plugin / "plugin.json").read_text())["version"]

    def set_all(self, version: str) -> None:
        for plugin in self.PLUGINS:
            self.edit_json(f"plugins/{plugin}/plugin.json", lambda m: m.update(version=version))
        self.run_script("sync_manifests.py")

    def test_prints_the_shared_version(self):
        self.set_all("2.3.4")
        result = self.run_script("version.py")
        self.assertEqual((result.returncode, result.stdout), (0, "2.3.4\n"), result.stderr)

    def test_bumps_every_plugin_and_syncs(self):
        self.set_all("1.4.2")
        for part, expected in (("patch", "1.4.3"), ("minor", "1.5.0"), ("major", "2.0.0")):
            result = self.run_script("version.py", part)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual([self.version_of(p) for p in self.PLUGINS], [expected, expected])
        self.assertEqual(self.run_script("sync_manifests.py", "--check").returncode, 0)
        self.assertEqual(self.validate().returncode, 0)

    def test_sets_an_exact_version(self):
        self.assertEqual(self.run_script("version.py", "3.0.0-rc.1").returncode, 0)
        self.assertEqual([self.version_of(p) for p in self.PLUGINS], ["3.0.0-rc.1", "3.0.0-rc.1"])

    def test_refuses_to_bump_from_a_pre_release(self):
        self.set_all("2.0.0-rc.1")
        result = self.run_script("version.py", "patch")
        self.assertEqual(result.returncode, 1)
        self.assertIn("pre-release", result.stderr)
        self.assertEqual(self.version_of("mailchimp-api-design"), "2.0.0-rc.1")

    def test_rejects_a_version_that_is_not_semver(self):
        self.assertEqual(self.run_script("version.py", "2026.12").returncode, 2)

    def test_plugins_with_different_versions_are_rejected(self):
        self.edit_json("plugins/mailchimp-api-design/plugin.json", lambda m: m.update(version="9.9.9"))
        self.run_script("sync_manifests.py")
        self.assertFails("every plugin.json must have the same version")
        result = self.run_script("version.py")
        self.assertEqual(result.returncode, 1)
        self.assertIn("different versions", result.stderr)


class TestHelpers(unittest.TestCase):
    def test_frontmatter_scalars_and_block(self):
        meta, body = parse_frontmatter(
            '---\nname: a-b\ndescription: >\n  Use when\n  testing.\nlicense: "Apache-2.0"\n'
            "metadata:\n  author: someone\n---\nBody\n"
        )
        self.assertEqual(meta["name"], "a-b")
        self.assertEqual(meta["description"], "Use when testing.")
        self.assertEqual(meta["license"], "Apache-2.0")
        self.assertEqual(meta["metadata"], {"author": "someone"})
        self.assertEqual(body, "Body")

    def test_no_frontmatter(self):
        self.assertEqual(parse_frontmatter("# Title\n"), (None, "# Title\n"))

    def test_antigravity_mcp_translation(self):
        mcp = {"mcpServers": {"docs": {"type": "streamable-http", "url": "https://example.com/mcp"}}}
        self.assertEqual(
            antigravity_mcp_config(mcp),
            {"mcpServers": {"docs": {"serverUrl": "https://example.com/mcp"}}},
        )
        with self.assertRaises(ValueError):
            antigravity_mcp_config({"mcpServers": {"x": {"type": "sse", "url": "https://e.com"}}})


class TestGuardHook(RepoCopy):
    def guard(self, tool_input: dict, **event) -> subprocess.CompletedProcess:
        env = dict(os.environ, SKILLS_REPO_ROOT=str(self.root))
        payload = json.dumps({"tool_name": "Edit", "tool_input": tool_input, **event})
        return subprocess.run(
            [sys.executable, str(REPO / "scripts" / "guard_generated_files.py")],
            input=payload, env=env, capture_output=True, text=True,
        )

    def test_edit_to_generated_file_is_denied(self):
        result = self.guard({"file_path": str(self.root / ".claude-plugin" / "marketplace.json")})
        self.assertEqual(result.returncode, 2)
        self.assertIn("sync_manifests.py", result.stderr)
        self.assertEqual(
            json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"], "deny"
        )

    def test_relative_path_is_resolved_against_cwd(self):
        result = self.guard(
            {"file_path": "plugins/mailchimp-marketing-api/.cursor-plugin/plugin.json"},
            cwd=str(self.root),
        )
        self.assertEqual(result.returncode, 2)

    def test_generated_logo_copy_is_denied(self):
        result = self.guard({"file_path": str(self.root / "plugins" / "mailchimp-marketing-api" / "assets" / "logo.png")})
        self.assertEqual(result.returncode, 2)

    def test_generated_rubric_is_denied(self):
        result = self.guard({"file_path": str(
            self.root / "plugins/mailchimp-api-design/skills/review-api-design/references/rubric.md")})
        self.assertEqual(result.returncode, 2)

    def test_edit_to_source_is_allowed(self):
        result = self.guard({"file_path": str(self.root / "plugins" / "mailchimp-marketing-api" / "plugin.json")})
        self.assertEqual(result.returncode, 0)

    def test_event_without_a_path_is_allowed(self):
        self.assertEqual(self.guard({"command": "ls"}).returncode, 0)


if __name__ == "__main__":
    unittest.main()
