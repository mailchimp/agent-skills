---
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

Review this for me.

```yaml
openapi: 3.1.0
info: { title: Bookings API, version: "3.2" }
paths:
  /rooms:
    get: { operationId: listRooms, summary: List rooms, responses: { "200": { description: OK } } }
    post: { operationId: createRoom, summary: Create a room, responses: { "201": { description: Created } } }
  /rooms/{room_id}:
    get: { operationId: getRoom, summary: Get a room, responses: { "200": { description: OK } } }
  /bookings:
    get: { operationId: listBookings, summary: List bookings, responses: { "200": { description: OK } } }
    post: { operationId: createBooking, summary: Create a booking, responses: { "201": { description: Created } } }
  /bookings/{booking_id}/cancel:
    post: { operationId: cancelBooking, summary: Cancel a booking, responses: { "200": { description: OK } } }
```
