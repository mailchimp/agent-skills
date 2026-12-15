# Mailchimp Agent Skills

Agent skills and plugins from Mailchimp, for AI coding agents.

| Plugin | What it's for |
| --- | --- |
| [`mailchimp-marketing-api`](plugins/mailchimp-marketing-api) | Building integrations with the Mailchimp Marketing API. Bundles the Mailchimp developer docs MCP server, which searches the public docs and needs no Mailchimp credential. |
| [`mailchimp-api-design`](plugins/mailchimp-api-design) | Designing and building RESTful APIs. Not specific to Mailchimp integrations, and bundles no MCP server. |

A skill is a folder with a `SKILL.md` file in the open [Agent Skills](https://agentskills.io/specification) format. Your agent loads a skill only when the task calls for it.

## Install

### Any Agent

These installers copy skills into the right directory for your agent. They work with most agents that support Agent Skills.

```bash
npx skills add mailchimp/agent-skills
```

```bash
gh skill install mailchimp/agent-skills
```

Useful options:

```bash
npx skills add mailchimp/agent-skills --list
```

```bash
npx skills add mailchimp/agent-skills --skill set-up-oauth --agent cursor
```

```bash
gh skill install mailchimp/agent-skills set-up-oauth --agent claude-code --scope user
```

`gh skill` is in preview and may change. Installers copy skills only. To also get the docs MCP server, use a native plugin install below, or [add the server yourself](https://mailchimp.com/developer/marketing/build/ai-tools/mcp-server).

### From the Mailchimp Developer Docs

The Marketing API skills are also published on the docs site, and this install path remains supported:

```bash
npx skills add https://mailchimp.com/developer
```

It installs the same skills, with the same names, as the `mailchimp-marketing-api` plugin.

### Claude Code

```
/plugin marketplace add mailchimp/agent-skills
/plugin install mailchimp-marketing-api@mailchimp
/plugin install mailchimp-api-design@mailchimp
```

From a shell, use `claude plugin marketplace add` and `claude plugin install` with the same arguments.

### Codex

```bash
codex plugin marketplace add mailchimp/agent-skills
```

Then open the plugins directory, choose the **Mailchimp Agent Skills** marketplace, and install the plugins you want. Start a new session afterward.

### Cursor

Cursor installs plugins from its marketplace or from a team marketplace.

- For a team marketplace, go to Plugins & MCPs -> Team marketplaces -> New marketplace -> Import from a repository in the dashboard, and enter this repository's URL.
- For skills only, run `npx skills add mailchimp/agent-skills --agent cursor`.

Cursor is becoming Grok Build. Its plugin format and these steps are unchanged.

### GitHub Copilot

```bash
copilot plugin marketplace add mailchimp/agent-skills
```

```bash
copilot plugin install mailchimp-marketing-api@mailchimp
```

```bash
copilot plugin install mailchimp-api-design@mailchimp
```

Inside a Copilot CLI session, the same commands work as `/plugin ...`.

### Antigravity

Antigravity replaces Gemini CLI. Install the `mailchimp-marketing-api` plugin, with its skills and the docs MCP server, straight from this repository:

```bash
agy plugin install https://github.com/mailchimp/agent-skills
```

Antigravity installs one plugin per repository URL. For `mailchimp-api-design`, clone this repository and install the plugin from its folder:

```bash
agy plugin install ./plugins/mailchimp-api-design
```

Or install only the skills. Antigravity reads them from `.agents/skills/` in a workspace and `~/.gemini/config/skills/` for your user:

```bash
npx skills add mailchimp/agent-skills --agent antigravity
```

### JetBrains Junie

```bash
npx skills add mailchimp/agent-skills --agent junie
```

Junie reads skills from `.junie/skills/` in a project and `~/.junie/skills/` for your user. It also reads `.agents/skills/`. You can copy a skill folder into either location by hand.

### Devin Desktop (Formerly Windsurf)

```bash
npx skills add mailchimp/agent-skills --agent devin
```

Devin Local, the native agent in Devin Desktop, reads skills from `.devin/skills/` in a workspace and `~/.config/devin/skills/` globally. It also reads `.agents/skills/` and `~/.agents/skills/`, and the legacy `.windsurf/skills/` directory.

Devin Desktop can also run Claude, Codex, and OpenCode through the Agent Client Protocol (ACP). Those agents use their own install paths: follow the Claude Code or Codex instructions above, or run the installer with that agent's name.

### Agents without Skills Support

Point the agent at [AGENTS.md](AGENTS.md), or copy it into your project. It lists each skill with a URL the agent can fetch when it needs one.

### Pinning a Version

Releases are tagged with their version, such as `1.0.0`, and the `v1` branch always points at the latest 1.x release. `main` can be ahead of both. Where an agent accepts a ref, add one to the repository:

```bash
claude plugin marketplace add mailchimp/agent-skills#v1
```

```bash
codex plugin marketplace add mailchimp/agent-skills --ref v1
```

```bash
npx skills add mailchimp/agent-skills@1.0.0
```

## Repository Layout

```
plugins/<plugin>/plugin.json            Agent Plugins 1.0 manifest (source of truth)
plugins/<plugin>/mcp.json               MCP servers, if the plugin bundles any
plugins/<plugin>/skills.json            Skill names and summaries (source for every skills list)
plugins/<plugin>/skills/<skill>/SKILL.md
plugins/<plugin>/skills/<skill>/references/  Longer material a skill links to (optional)
plugins/<plugin>/evals/                 Behavior evals for the plugin's skills
plugins/<plugin>/.claude-plugin/        Claude Code manifest (generated)
plugins/<plugin>/.cursor-plugin/        Cursor manifest (generated)
plugins/<plugin>/.codex-plugin/         Codex display details (generated)
plugins/<plugin>/.antigravity-plugin/   Antigravity manifest (generated)
plugins/<plugin>/mcp_config.json        Antigravity MCP servers (generated)
plugins/<plugin>/assets/logo*.png       Copies of the logos the manifests point at (generated)
.claude-plugin/marketplace.json         Claude Code and Copilot catalog (generated)
.agents/plugins/marketplace.json        Codex catalog (generated)
.cursor-plugin/marketplace.json         Cursor catalog (generated)
.antigravity-plugin/, mcp_config.json   Antigravity plugin for URL installs (generated)
assets/                                 Logo source and exported PNGs
repo.config.json                        Marketplace name, owner, plugin list, logos
.agents/rules/                          Writing rules for agents working in this repository
scripts/                                Sync, validation, and docs site publishing tooling
tests/                                  Tests for the tooling; see tests/README.md
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
