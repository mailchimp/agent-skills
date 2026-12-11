---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

We're building the API for a bike rental service that several rental companies share. Each company's bikes, riders, and rentals are confidential to that company. Design the error responses for creating a rental and for fetching one by ID. Cover a body that can't be parsed, several invalid fields in one request, a bike that is already rented, a rental that belongs to another company, and a failure inside our own code. Show the exact response a client receives in each case. Don't create files; put the design in your reply.
