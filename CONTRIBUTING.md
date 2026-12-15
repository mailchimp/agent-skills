# Contributing

## Before You Open a Pull Request

```bash
python3 scripts/sync_manifests.py
```

```bash
python3 scripts/validate.py
```

```bash
python3 -m unittest discover -s tests
```

All three need Python 3.10 or later and nothing else. If the Claude Code CLI is installed, `validate.py` also runs `claude plugin validate .`.

## Qualities of a Good Skill

A skill earns its place only where the right implementation isn't the obvious one. If an agent would get the task right from the reference docs alone, it doesn't need a skill.

Write every `SKILL.md` to the [Agent Skills spec](https://agentskills.io/specification):

- `name` matches the directory name: lowercase letters, digits, and single hyphens, 64 characters at most.
- `description` says when to activate, in terms of the task the developer is doing. Keep it under 1,024 characters.
- Keep the body short. Link out for detail rather than inlining it.
- Put longer material in a `references/` folder inside the skill and link to it by relative path, for example `[error codes](references/errors.md)`. The agent reads those files only when it needs them.
- Every other link is an absolute `https://` URL. A skill folder is copied as a unit into projects and onto the docs site, so a relative link that leaves the folder breaks.

Skills in `mailchimp-api-design` are for a general audience. They don't mention Mailchimp integration tasks, and the plugin bundles no MCP server.

Every skill in `mailchimp-api-design` ends with a `## Before You Ship` checklist. The `review-api-design` skill grades an API against those checklists, so write each item as a statement about the API that a reviewer can judge as met or not met. `validate.py` rejects a skill in that plugin with no checklist.

This repository is public. Don't include internal system names, hostnames, unreleased features, or anything that isn't already publicly documented.

## Adding a Skill

1. Create `plugins/<plugin>/skills/<skill-name>/SKILL.md`.
2. Add its name and a one-sentence summary to `plugins/<plugin>/skills.json`, then run `sync_manifests.py`. The summary completes the phrase "Use it when," and the order of the file is the order skills are listed in.
3. Add at least one eval case in `plugins/<plugin>/evals/`. See [tests/README.md](tests/README.md).
4. Run the three commands above.

Skill names are unique across the whole repository.

## Writing Guidance

Agents working in this repository follow the rules in [`.agents/rules/`](.agents/rules). Claude Code and Cursor load them through the `.claude/rules` and `.cursor/rules` symlinks. Other agents, such as Codex and Copilot, find them through the contributing section of the root `AGENTS.md`.

| Rule | Covers |
| --- | --- |
| [`inclusive-language`](.agents/rules/inclusive-language.md) | Gender-neutral language, terms for identity and disability, varied names in examples, personal data in forms |
| [`harmful-terms`](.agents/rules/harmful-terms.md) | Terms with racist or colonial origins, and color metaphors, with literal replacements |
| [`no-violent-terminology`](.agents/rules/no-violent-terminology.md) | Plain verbs instead of *kill*, *nuke*, and similar |
| [`writing-tropes`](.agents/rules/writing-tropes.md) | Habits of generated prose to avoid |
| [`comments`](.agents/rules/comments.md) | Keeping code and configuration comments brief |
| [`spelling-and-style`](.agents/rules/spelling-and-style.md) | American spelling and MLA style: heading capitalization, punctuation, numbers, titles |
| [`markdown-formatting`](.agents/rules/markdown-formatting.md) | One line per paragraph, heading levels, bullets |
| [`generated-files`](.agents/rules/generated-files.md) | Edit the sources of generated manifests, catalogs, and logos, then run `sync_manifests.py` |

The rules apply to people too. Follow them when you write skills, docs, comments, commit messages, and pull request descriptions.

To add a rule, write `.agents/rules/<rule-name>.md` with a `description` and `alwaysApply` in its frontmatter. A rule scoped to some files also needs `globs` (for Cursor) and `paths` (for Claude Code). Then add the `.mdc` symlink that Cursor loads:

```bash
ln -s "<rule-name>.md" ".agents/rules/<rule-name>.mdc"
```

Keep contributor guidance out of the root `AGENTS.md`, apart from its short contributing section. That file is for people using these skills, and they copy it into their own projects.

## Sources of Truth

| To change | Edit | Then |
| --- | --- | --- |
| A plugin's name, version, or description | `plugins/<plugin>/plugin.json` | run `sync_manifests.py` |
| A plugin's MCP servers | `plugins/<plugin>/mcp.json` | run `sync_manifests.py` |
| The marketplace name, owner, or plugin list | `repo.config.json` | run `sync_manifests.py` |
| The list of a plugin's skills and their summaries | `plugins/<plugin>/skills.json` | run `sync_manifests.py` |
| The logo | `assets/` (see [assets/README.md](assets/README.md)) and `logo` in `repo.config.json` | run `sync_manifests.py` |
| A rule in the `review-api-design` rubric | The `## Before You Ship` checklist of the skill the rule comes from | run `sync_manifests.py` |

Don't edit the generated files by hand: the three `marketplace.json` catalogs, every file under a `.claude-plugin/`, `.cursor-plugin/`, or `.antigravity-plugin/` directory, every `mcp_config.json`, each plugin's `assets/logo.png`, and the rubric at `plugins/mailchimp-api-design/skills/review-api-design/references/rubric.md`. The skills tables in each plugin's `README.md` and in `AGENTS.md` are generated too, between their `<!-- skills:<plugin>:start -->` and `<!-- skills:<plugin>:end -->` markers; the rest of those files is written by hand. CI fails if any of these drift from their sources. In Claude Code and Grok Build, a `PreToolUse` hook in `.claude/settings.json` (`scripts/guard_generated_files.py`) also blocks agent edits to these files.

Renaming the marketplace or repository also means updating the install commands in `README.md`, which are plain text.

## GitHub Actions

Every action a workflow uses is pinned to a full commit SHA, with the version in a comment:

```yaml
- uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
```

The repository rejects workflows that use a tag such as `@v7`, and so does `validate.py`. After adding or updating an action, run [pinact](https://github.com/suzuki-shunsuke/pinact):

```bash
pinact run        # pin to the SHA of the version already written
pinact run -u     # update to the latest release, then pin
```

Dependabot opens a pull request each week when a pinned action has a newer release. It updates the SHA and the version comment together; see [.github/dependabot.yml](.github/dependabot.yml).

## Releasing

Each plugin has one version, in `plugins/<plugin>/plugin.json`, using [semantic versioning](https://semver.org/). Agents that have a plugin installed pick up changes only when that version changes, so every change to a plugin's skills ships with a version bump.

| Change | Bump | Example |
| --- | --- | --- |
| A skill is removed or renamed | Major | `1.4.2` -> `2.0.0` |
| A skill is added, or an existing skill gives new or different guidance | Minor | `1.4.2` -> `1.5.0` |
| A correction that doesn't change what a skill tells an agent to do, such as a typo or a fixed link | Patch | `1.4.2` -> `1.4.3` |

To release a plugin:

1. In a pull request, change `version` in `plugins/<plugin>/plugin.json` and run `python3 scripts/sync_manifests.py`. The bump can be in the same pull request as the skill change.
2. Merge the pull request into `main`.

The `release` workflow does the rest. When a plugin's version on `main` has no release, it creates a GitHub release and a tag named `<plugin>-v<version>`, such as `mailchimp-marketing-v1.5.0`, at the merged commit. Each plugin is released separately, and nobody creates tags or releases by hand. To see the tags the current versions map to:

```bash
python3 scripts/release_tags.py
```

A release of a plugin that is published to the docs site also starts the `sync-docs-site` workflow, described below.

## The Docs Site Copy

The Marketing API skills are also served from `https://mailchimp.com/developer/.well-known/agent-skills/`. That copy is published from this repository. Make changes here, never there.

`scripts/build_docs_skills.py` builds that copy: each skill's folder and an `index.json` in the [Agent Skills discovery format](https://github.com/cloudflare/agent-skills-discovery-rfc), which is what `npx skills add https://mailchimp.com/developer` reads. A skill with a `references/` folder is also packed into `<skill-name>.tar.gz` and indexed as an archive, so installers fetch its files together.

```bash
python3 scripts/build_docs_skills.py /tmp/agent-skills
```

Each index entry carries a SHA-256 digest of the file it points at, and installers refuse a skill whose digest doesn't match. The script writes the files and their digests in one run, so they agree. To confirm that an existing copy still matches this repository, for example in the docs site's own checks:

```bash
python3 scripts/build_docs_skills.py --check /path/to/.well-known/agent-skills
```

`docsSite` in `repo.config.json` names the plugins to publish, the prefix for each `url` in the index, and the public base URL of the copy. An empty prefix gives URLs relative to `index.json`.

When the `release` workflow releases a plugin that `docsSite` names, it starts the `sync-docs-site` workflow, which builds the copy and opens a pull request against the docs site repository. The workflow can also be started by hand from the Actions tab. It runs only when these are set in the repository settings:

| Setting | Kind | Value |
| --- | --- | --- |
| `DOCS_SYNC_ENABLED` | Variable | `true` |
| `DOCS_REPO` | Variable | The docs site repository, as `owner/name` |
| `DOCS_SKILLS_PATH` | Variable | The folder in that repository served at `/.well-known/agent-skills/` |
| `DOCS_YML_PATH` | Variable | The path in that repository to the `docs.yml` that lists the skills |
| `DOCS_REPO_TOKEN` | Secret | A token that can push a branch and open a pull request in that repository |

The pull request also rewrites the list of skills in the docs site's `docs.yml`, which fills the "Install the Mailchimp skills" page action. Each item takes its description from the skill's summary in `skills.json` and its URL from `baseUrl` under `docsSite`. To do the same by hand, pass `--docs-yml <file>` to `build_docs_skills.py`.

Docs pages that describe the skills in prose aren't generated. Update them in the pull request the workflow opens.
