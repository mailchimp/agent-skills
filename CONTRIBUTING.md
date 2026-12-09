# Contributing

## Before you open a pull request

```bash
python3 scripts/sync_manifests.py
```

```bash
python3 scripts/validate.py
```

```bash
python3 -m unittest discover -s tests
```

All three need Python 3.10 or later and nothing else. If the Claude Code CLI is
installed, `validate.py` also runs `claude plugin validate .`.

## What makes a good skill

A skill earns its place only where the right implementation isn't the
obvious one. If an agent would get the task right from the reference docs
alone, it doesn't need a skill.

Write every `SKILL.md` to the [Agent Skills spec](https://agentskills.io/specification):

- `name` matches the directory name: lowercase letters, digits, and single
  hyphens, 64 characters at most.
- `description` says when to activate, in terms of the task the developer is
  doing. Keep it under 1,024 characters.
- Keep the body short. Link out for detail rather than inlining it.
- Put longer material in a `references/` folder inside the skill and link
  to it by relative path, for example `[error codes](references/errors.md)`.
  The agent reads those files only when it needs them.
- Every other link is an absolute `https://` URL. A skill folder is copied
  as a unit into projects and onto the docs site, so a relative link that
  leaves the folder breaks.

Skills in `api-design` are for a general audience. They don't mention
Mailchimp integration tasks, and the plugin bundles no MCP server.

This repository is public. Don't include internal system names, hostnames,
unreleased features, or anything that isn't already publicly documented.

## Adding a skill

1. Create `plugins/<plugin>/skills/<skill-name>/SKILL.md`.
2. List it in `plugins/<plugin>/README.md` with a link to
   `skills/<skill-name>/SKILL.md`.
3. Add at least one eval case in `plugins/<plugin>/evals/`. See
   [tests/README.md](tests/README.md).
4. Run the three commands above.

Skill names are unique across the whole repository.

## Sources of truth

| To change | Edit | Then |
| --- | --- | --- |
| A plugin's name, version, or description | `plugins/<plugin>/plugin.json` | run `sync_manifests.py` |
| A plugin's MCP servers | `plugins/<plugin>/mcp.json` | run `sync_manifests.py` |
| The marketplace name, owner, or plugin list | `repo.config.json` | run `sync_manifests.py` |
| The logo | `assets/` (see [assets/README.md](assets/README.md)) and `logo` in `repo.config.json` | run `sync_manifests.py` |

Don't edit the generated files by hand: the three `marketplace.json`
catalogs, every file under a `.claude-plugin/`, `.cursor-plugin/` or
`.antigravity-plugin/` directory, every `mcp_config.json`, and each
plugin's `assets/logo.png`. CI fails if
they drift from their sources.

Renaming the marketplace or repository also means updating the install
commands in `README.md`, which are plain text.

## GitHub Actions

Every action a workflow uses is pinned to a full commit SHA, with the
version in a comment:

```yaml
- uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
```

The repository rejects workflows that use a tag such as `@v7`, and so does
`validate.py`. After adding or updating an action, run
[pinact](https://github.com/suzuki-shunsuke/pinact):

```bash
pinact run        # pin to the SHA of the version already written
pinact run -u     # update to the latest release, then pin
```

Dependabot opens a pull request each week when a pinned action has a newer
release. It updates the SHA and the version comment together; see
[.github/dependabot.yml](.github/dependabot.yml).

## Versioning

Each plugin has one version, in `plugins/<plugin>/plugin.json`, using
[semantic versioning](https://semver.org/). Bump it whenever the plugin's
skills change, so installed copies pick up the update.

## The docs site copy

The Marketing API skills are also served from
`https://mailchimp.com/developer/.well-known/agent-skills/`. That copy is
published from this repository. Make changes here, never there.
