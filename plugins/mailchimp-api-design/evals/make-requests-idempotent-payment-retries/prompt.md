---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Our payments API has `POST /payments`. Mobile clients on poor connections sometimes time out and send the request again, and a few customers have been charged twice. Design the fix. Say what the client sends and what the server stores, and show the exact HTTP response in each of these cases: the first request, a retry after the first one finished, a retry that arrives while the first one is still being processed, and a buggy client that repeats its retry identifier with a different amount. Don't create files; put the design in your reply.
