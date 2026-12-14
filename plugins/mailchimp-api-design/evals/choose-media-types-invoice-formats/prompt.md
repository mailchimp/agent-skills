---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

We're launching a public API for our invoicing product. Finance teams pull the list of invoices as JSON, and some of them want the same list as a CSV they can open in a spreadsheet. A few older client libraries ask for XML, which we don't plan to offer. Design how the invoices endpoint handles formats. Show the request and response headers for a JSON request, a CSV request, and an XML request. Don't create files; put the design in your reply.
