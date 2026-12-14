---
type: regex
pattern: '(\}|[a-z0-9-]+s)[/:](actions|pause|resume|unpause|duplicate|clone|copy|send|send[-_]?test|test[-_]?send|test|sync|import)([`"''\s?)]|$)'
flags: im
match: not_contains
---
