---
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

Please review this OpenAPI description for our users API before we publish it, and tell me how good it is and what to change. Don't create files; put the review in your reply.

```yaml
openapi: 3.0.3
info:
  title: Users API
  version: "1.0"
security:
  - bearer: []
paths:
  /user:
    get:
      summary: List users
      parameters:
        - name: offset
          in: query
          schema: { type: integer, default: 0 }
        - name: limit
          in: query
          schema: { type: integer, default: 100, maximum: 1000 }
      responses:
        "200":
          description: OK
          content:
            application/json:
              schema:
                type: object
                properties:
                  users:
                    type: array
                    items: { $ref: "#/components/schemas/User" }
                  totalCount: { type: integer }
    post:
      operationId: createUser
      summary: Create a user
      requestBody:
        content:
          application/json:
            schema: { $ref: "#/components/schemas/User" }
      responses:
        "200":
          description: OK
          content:
            application/json:
              schema: { $ref: "#/components/schemas/User" }
        "400":
          description: Bad request
          content:
            application/json:
              schema:
                type: object
                properties:
                  code: { type: integer }
                  message: { type: string }
  /user/{id}/activate:
    post:
      operationId: activateUser
      summary: Activate a user
      parameters:
        - name: id
          in: path
          required: true
          schema: { type: integer }
      responses:
        "200":
          description: OK
components:
  securitySchemes:
    bearer:
      type: http
      scheme: bearer
  schemas:
    User:
      type: object
      properties:
        id: { type: integer }
        emailAddress: { type: string }
        displayName: { type: string, nullable: true }
        isActive: { type: boolean }
```
