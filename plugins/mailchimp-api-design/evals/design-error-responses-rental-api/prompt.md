---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

We're building a REST API in Express for a bike rental service. `POST /rentals` can fail in a few ways: the JSON body is malformed, the start time is in the past and the rider's email address is invalid in the same request, the bike is already rented, or something throws inside our code. Write the error handling for this endpoint and show the exact HTTP response a client receives in each case. Don't create files; show the code and the responses in your reply.
