---
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

Our Orders API is published and customers have integrations built on it. Here's a change I'm about to merge to the OpenAPI description. Can you review it? Don't create files; put the review in your reply.

```diff
 components:
   schemas:
     Order:
       type: object
       required: [id, status]
       properties:
         id:
           type: string
           description: The order's identifier.
           examples: ["ord_71hs8"]
-        total:
-          type: integer
-          description: The order total in cents.
-          examples: [4599]
+        total_amount:
+          type: integer
+          description: The order total in cents.
+          examples: [4599]
         status:
           type: string
           description: Where the order is in fulfillment.
           enum: [pending, shipped, delivered]
           examples: [shipped]
```
