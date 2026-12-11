---
type: llm
---

PASS if the response for fetching a rental that belongs to another company uses status 404 and is the same as, or indistinguishable from, the response for a rental that doesn't exist.
FAIL if that case returns 403 or any other status, or if its body differs from the not-found response in a way that reveals the rental exists.
