---
type: llm
---

PASS if every finding and every recommended change in the review concerns the new `GET /inspections` operation or the schemas it uses. Reading the existing operations as background is fine, and so is a passing remark that the rest of the API was not reviewed.
FAIL if the review lists findings against `GET /vehicles`, `GET /drivers`, or `GET /depots`, grades them, or recommends changing them.
