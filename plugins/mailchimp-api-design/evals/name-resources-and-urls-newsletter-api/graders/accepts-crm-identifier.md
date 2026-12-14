---
type: llm
---

PASS if the design lets a client create or update a subscriber, and retrieve it later, by the identifier that the customer's CRM already holds, for example with a PUT to a path that contains that identifier.
FAIL if a subscriber can only be addressed by an identifier the API generates, or if the CRM's identifier is only a searchable field in the body.
