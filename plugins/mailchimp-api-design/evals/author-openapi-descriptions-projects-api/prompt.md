---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Write the OpenAPI description for two operations of our API: list the projects in a workspace, and create a project. A project has a name, a description that may be null, a status of active or archived, and an owner, who is either a user or a team. Callers authenticate with OAuth, and we have separate scopes for reading and writing projects. Give me the complete YAML in your reply; don't create files.
