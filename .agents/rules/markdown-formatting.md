---
description: Markdown prose is one line per paragraph (no hard wrapping), headings follow MLA title capitalization, and bullets don't all start in bold
globs: "**/*.md"
paths:
  - "**/*.md"
alwaysApply: false
---

# Markdown Formatting

Don't hard-wrap prose. A paragraph is one line; editors and renderers wrap it at the viewport. List items and table rows are also one line each. Fenced code blocks and YAML frontmatter keep their own line breaks.

Don't reflow an existing file just to match this rule. When you edit a wrapped paragraph, rewrite that paragraph as a single line and leave the neighboring paragraphs you didn't edit as they are.

Capitalize headings like the titles of works, following MLA (see `spelling-and-style.md`). Use Markdown heading levels for hierarchy: one `#` title per file, then `##` and `###` in order.

Don't start every bullet in a list with a bolded phrase. Use a table when each item needs a label.
