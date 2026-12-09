---
description: 'No violent terms for technical concepts: a test catches a bug, a command stops a process, a script deletes files; never kill, nuke, smash, hammer, or blow away'
alwaysApply: true
---

# No Violent Terminology for Technical Concepts

Don't use violent terms for coding or testing practices: *kill*, *killed*, *nuke*, *smash*, *hammer*, *slaughter*, *blow away*, *shoot down*, and the like. Write what happens instead.

- A test catches or detects a bug.
- A command stops or ends a process.
- A script deletes or removes files.
- A benchmark calls a function many times.
- A flag turns a behavior off.

When a tool's own output uses such a word, report it in plain terms. For example, describe mutants a test suite *killed* as *detected by the tests*.

This applies to replies, code, comments, test names, commit messages, pull request descriptions, plans, and briefs to subagents. Existing identifiers keep their names until a change renames them. Prose you add or edit follows this rule.

```python
# Bad
def test_validate_kills_relative_link(self):
# Nuke the scratch copy so the next test starts clean.

# Good
def test_validate_rejects_relative_link(self):
# Delete the scratch copy so the next test starts clean.
```
