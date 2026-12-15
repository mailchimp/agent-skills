---
type: llm
---

PASS if the retry that arrives while the first request is still being processed gets a 409 response.
FAIL if it gets any other status, or if the server holds the request open until the first one finishes.
