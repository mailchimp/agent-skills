---
type: llm
---

PASS if the design compares a repeated request with the original using a normalized or canonical form of the body, so that differences in white space or in the order of JSON members don't count as a different request.
FAIL if it compares the raw bytes of the body, or a hash of them, or doesn't say how requests are compared.
