---
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

Our Fleet API has been live with customers for two years. I'm adding one operation to it, `GET /inspections` (`listInspections`). The other three operations in this description already exist and I'm not changing them. Please review my new operation. Don't create files; put the review in your reply.

```yaml
openapi: 3.1.0
info:
  title: Fleet API
  version: "2.4"
paths:
  /vehicles:
    get:
      operationId: listVehicles
      summary: List vehicles
      parameters:
        - { name: offset, in: query, schema: { type: integer, default: 0 } }
        - { name: count, in: query, schema: { type: integer, default: 20, maximum: 100 } }
      responses:
        "200": { description: OK, content: { application/json: { schema: { $ref: "#/components/schemas/VehicleList" } } } }
        "400": { description: Bad request, content: { application/json: { schema: { $ref: "#/components/schemas/Error" } } } }
  /drivers:
    get:
      operationId: listDrivers
      summary: List drivers
      parameters:
        - { name: offset, in: query, schema: { type: integer, default: 0 } }
        - { name: count, in: query, schema: { type: integer, default: 20, maximum: 100 } }
      responses:
        "200": { description: OK, content: { application/json: { schema: { $ref: "#/components/schemas/DriverList" } } } }
        "400": { description: Bad request, content: { application/json: { schema: { $ref: "#/components/schemas/Error" } } } }
  /depots:
    get:
      operationId: listDepots
      summary: List depots
      parameters:
        - { name: offset, in: query, schema: { type: integer, default: 0 } }
        - { name: count, in: query, schema: { type: integer, default: 20, maximum: 100 } }
      responses:
        "200": { description: OK, content: { application/json: { schema: { $ref: "#/components/schemas/DepotList" } } } }
        "400": { description: Bad request, content: { application/json: { schema: { $ref: "#/components/schemas/Error" } } } }
  /inspections:
    get:
      operationId: listInspections
      summary: List inspections
      parameters:
        - { name: offset, in: query, schema: { type: integer, default: 0 } }
        - { name: count, in: query, schema: { type: integer, default: 20, maximum: 100 } }
      responses:
        "200": { description: OK, content: { application/json: { schema: { $ref: "#/components/schemas/InspectionList" } } } }
        "400": { description: Bad request, content: { application/json: { schema: { $ref: "#/components/schemas/Error" } } } }
components:
  schemas:
    Error:
      type: object
      properties:
        code: { type: integer }
        message: { type: string }
    VehicleList: { type: object, properties: { vehicles: { type: array, items: { type: object } }, total_items: { type: integer } } }
    DriverList: { type: object, properties: { drivers: { type: array, items: { type: object } }, total_items: { type: integer } } }
    DepotList: { type: object, properties: { depots: { type: array, items: { type: object } }, total_items: { type: integer } } }
    InspectionList: { type: object, properties: { inspections: { type: array, items: { type: object } }, total_items: { type: integer } } }
```
