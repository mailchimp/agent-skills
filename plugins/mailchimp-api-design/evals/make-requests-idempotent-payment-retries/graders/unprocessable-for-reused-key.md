---
type: llm
---

PASS if the request that repeats the same key with a different amount gets a 422 response.
FAIL if it gets any other status, including 400 or 409.
