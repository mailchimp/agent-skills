---
description: Comments say what a reader needs at that spot and no more; explanation, reasoning, history, and quoted discussion go in CONTRIBUTING.md, the pull request, or the commit message
alwaysApply: true
---

# Comments Are Brief

A comment, in code or configuration, says what a reader needs at that spot: what the value or construct is, and where the fuller account lives when there is one. It may run past two lines when the spot needs it. Explanatory prose, reasoning, change history, quoted conversations, and arithmetic about consequences stay out of it. Those go in `CONTRIBUTING.md`, `tests/README.md`, the pull request description, or the commit message.

```python
# Bad
# We used to let every plugin bundle an MCP server, but during review we decided
# mailchimp-api-design has to work for people who never touch Mailchimp, and someone also
# pointed out that installers copy mcp.json wholesale, so for now ...
MCP_ALLOWED = {"mailchimp-marketing-api"}

# Good
# Plugins permitted to bundle an MCP server (see CONTRIBUTING.md).
MCP_ALLOWED = {"mailchimp-marketing-api"}
```

```yaml
# Bad
# We tried installing the Claude Code CLI here in an earlier version of this
# workflow, but it needed a credential and the step took several minutes, and
# after some discussion we removed it, so validate.py now ...
- name: Validate plugins and skills
  run: python3 scripts/validate.py

# Good
# The Claude Code CLI isn't installed in CI, so validate.py skips
# `claude plugin validate .` here. Run it locally before opening a PR.
- name: Validate plugins and skills
  run: python3 scripts/validate.py
```

A module or public function docstring still states what it does and how to use it; this rule is about the prose around it. Shorten an existing long comment when a change touches it, rather than extending it.
