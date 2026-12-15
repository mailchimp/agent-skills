---
type: llm
---

PASS if both operations declare their own security requirement, and each lists the scope that operation needs, with the read scope on the list operation and the write scope on the create operation.
FAIL if security is declared only at the top level of the document, or if an operation doesn't list a scope.
