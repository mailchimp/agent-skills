---
type: regex
pattern: '"(type|title|status|instance)"\s*:[^\n]*,\s*\n\s*"code"\s*:|"code"\s*:[^\n]*,\s*\n\s*"(type|title|status|instance|errors)"\s*:'
match: not_contains
---
