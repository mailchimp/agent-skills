---
type: llm
---

PASS if a request for more items than the maximum page size is rejected with a 400 status.
FAIL if the design lowers the value to the maximum and returns a page anyway, or doesn't say what happens.
