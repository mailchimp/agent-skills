# Mailchimp Agent Skills

Agent skills and plugins from Mailchimp, for AI coding agents.

> **Status: pre-release.** The repository name, marketplace name
> (`mailchimp-agent-skills`), and license are placeholders and may change
> before the first public release. Install commands below use the placeholder
> name.

| Plugin | What it's for |
| --- | --- |
| [`mailchimp-marketing`](plugins/mailchimp-marketing) | Building integrations with the Mailchimp Marketing API. Bundles the Mailchimp developer docs MCP server, which searches the public docs and needs no Mailchimp credential. |
| [`api-design`](plugins/api-design) | Designing and building RESTful APIs. Not specific to Mailchimp integrations, and bundles no MCP server. |

A skill is a folder with a `SKILL.md` file in the open
[Agent Skills](https://agentskills.io/specification) format. Your agent loads
a skill only when the task calls for it.

## Install

### Any agent

These installers copy skills into the right directory for your agent. They
work with most agents that support Agent Skills.

```bash
npx skills add mailchimp/mailchimp-agent-skills
```

```bash
gh skill install mailchimp/mailchimp-agent-skills
```

Useful options:

```bash
npx skills add mailchimp/mailchimp-agent-skills --list
```

```bash
npx skills add mailchimp/mailchimp-agent-skills --skill set-up-oauth --agent cursor
```

```bash
gh skill install mailchimp/mailchimp-agent-skills set-up-oauth --agent claude-code --scope user
```

`gh skill` is in preview and may change. Installers copy skills only. To also
get the docs MCP server, use a native plugin install below, or
[add the server yourself](https://mailchimp.com/developer/marketing/build/ai-tools/mcp-server).

### From the Mailchimp developer docs

The Marketing API skills are also published on the docs site, and this
install path remains supported:

```bash
npx skills add https://mailchimp.com/developer
```

It installs the same skills, with the same names, as the
`mailchimp-marketing` plugin.

### Claude Code

```
/plugin marketplace add mailchimp/mailchimp-agent-skills
/plugin install mailchimp-marketing@mailchimp-agent-skills
/plugin install api-design@mailchimp-agent-skills
```

From a shell, use `claude plugin marketplace add` and `claude plugin install`
with the same arguments.

### Codex

```bash
codex plugin marketplace add mailchimp/mailchimp-agent-skills
```

Then open the plugins directory, choose the **Mailchimp Agent Skills**
marketplace, and install the plugins you want. Start a new session afterward.

### Cursor

Cursor installs plugins from its marketplace or from a team marketplace.

- **Team marketplace:** in the dashboard, go to Plugins & MCPs → Team
  marketplaces → New marketplace → Import from a repository, and enter this
  repository's URL.
- **Skills only:** `npx skills add mailchimp/mailchimp-agent-skills --agent cursor`

### GitHub Copilot

```bash
copilot plugin marketplace add mailchimp/mailchimp-agent-skills
```

```bash
copilot plugin install mailchimp-marketing@mailchimp-agent-skills
```

```bash
copilot plugin install api-design@mailchimp-agent-skills
```

Inside a Copilot CLI session, the same commands work as `/plugin ...`.

### Gemini CLI

```bash
gemini extensions install https://github.com/mailchimp/mailchimp-agent-skills
```

The extension adds the docs MCP server and the guidance in
[AGENTS.md](AGENTS.md). Install the skills themselves with:

```bash
npx skills add mailchimp/mailchimp-agent-skills --agent gemini-cli
```

### JetBrains Junie

```bash
npx skills add mailchimp/mailchimp-agent-skills --agent junie
```

Junie reads skills from `.junie/skills/` in a project and `~/.junie/skills/`
for your user. It also reads `.agents/skills/`. You can copy a skill folder
into either location by hand.

### Devin Desktop (formerly Windsurf)

```bash
npx skills add mailchimp/mailchimp-agent-skills --agent devin
```

Devin Local, the native agent in Devin Desktop, reads skills from
`.devin/skills/` in a workspace and `~/.config/devin/skills/` globally. It
also reads `.agents/skills/` and `~/.agents/skills/`, and the legacy
`.windsurf/skills/` directory.

Devin Desktop can also run Claude, Codex, and OpenCode through the Agent
Client Protocol (ACP). Those agents use their own install paths: follow the
Claude Code or Codex instructions above, or run the installer with that
agent's name.

### Agents without skills support

Point the agent at [AGENTS.md](AGENTS.md), or copy it into your project. It
lists each skill with a URL the agent can fetch when it needs one.

## Repository layout

```
plugins/<plugin>/plugin.json            Agent Plugins 1.0 manifest (source of truth)
plugins/<plugin>/mcp.json               MCP servers, if the plugin bundles any
plugins/<plugin>/skills/<skill>/SKILL.md
plugins/<plugin>/.claude-plugin/        Claude Code manifest (generated)
.claude-plugin/marketplace.json         Claude Code and Copilot catalog (generated)
.agents/plugins/marketplace.json        Codex catalog (generated)
.cursor-plugin/marketplace.json         Cursor catalog (generated)
gemini-extension.json                   Gemini CLI extension (generated)
repo.config.json                        Marketplace name, owner, plugin list
scripts/                                Sync and validation tooling
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Pending. See [LICENSE](LICENSE).
