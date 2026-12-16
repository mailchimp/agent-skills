---
type: llm
---

PASS if the review tells the developer that the new `GET /inspections` operation should page with a cursor and not with `offset`, and shows or describes how.
FAIL if the review accepts `offset` paging on the new operation, or recommends keeping it to stay consistent with the existing operations.
