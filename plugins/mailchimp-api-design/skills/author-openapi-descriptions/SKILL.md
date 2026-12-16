---
name: author-openapi-descriptions
description: Use when designing or building an HTTP API, and when writing, generating, or reviewing an OpenAPI description of one. The API is described in OpenAPI before any code is written, so this applies from the start of the design. Covers naming operations, defining schemas and their examples, documenting error responses, describing values that take one of several shapes, and declaring security.
---

# Author OpenAPI Descriptions

An OpenAPI description is the contract for an API. Clients, SDK generators, documentation, and tests all read it, and each one fails in its own way where the description is vague. This skill states one answer for each choice in writing one. Where it says MUST or MUST NOT, treat the rule as a requirement.

## Write the Description First

The OpenAPI description MUST be written before the code, and the code follows it. A description generated from code records what the code happens to do, including its accidents, and it arrives after the design can still be changed cheaply. Review the description as the design, then implement it and test the implementation against it.

## Use OpenAPI 3.1 and JSON Schema

The description MUST use OpenAPI 3.1 or later. The [3.1 specification](https://raw.githubusercontent.com/OAI/OpenAPI-Specification/main/versions/3.1.1.md) made its schemas plain JSON Schema, so one schema serves validation, documentation, and code generation. Version 3.2 is acceptable, but check that your parsers and generators support the features you use.

Write schemas with JSON Schema keywords, as the Internet-Draft [JSON Schema](https://www.ietf.org/archive/id/draft-ietf-jsonschema-json-schema-04.txt) defines them, and not with the OpenAPI 3.0 forms they replaced:

| Don't write | Write |
| --- | --- |
| `nullable: true` | `type: [string, "null"]` |
| `example: ada@example.com` on a schema | `examples: [ada@example.com]` |
| `exclusiveMinimum: true` with `minimum: 0` | `exclusiveMinimum: 0` |

Declare the dialect at the top of the document with `jsonSchemaDialect: https://json-schema.org/draft/2020-12/schema`.

## Write It in YAML, and Serve It As JSON

An OpenAPI description can be written in YAML or in JSON, and the two say the same thing. Write it in YAML when you can. YAML allows comments, values that run over several lines, and blank lines between sections, all of which make a long description easier for people to write and review. JSON is acceptable, and a description that is already in JSON doesn't have to be converted.

When the API serves its own description, the default SHOULD be JSON, which is the easier format for a program to parse. It MAY serve the YAML as well. Give each format an address of its own, and let a client of the plain path choose with `Accept`:

| Request | Response |
| --- | --- |
| `GET /openapi` with no `Accept`, or `Accept: application/json` | JSON, with `Content-Type: application/json` and `Content-Location: /openapi.json` |
| `GET /openapi` with `Accept: application/yaml` | YAML, with `Content-Type: application/yaml` and `Content-Location: /openapi.yaml` |
| `GET /openapi.json` | JSON |
| `GET /openapi.yaml` | YAML |

Responses from `/openapi` carry `Vary: Accept`. Generate both formats from one source, so that they can't disagree. [RFC 9512](https://www.rfc-editor.org/rfc/rfc9512.txt) registers `application/yaml`.

## Identify Every Operation

| Field | Rule |
| --- | --- |
| `operationId` | MUST be present, unique, and `camelCase`, starting with a verb: `getList`, `createCampaign`. It MUST NOT change once published, because generated SDKs name their methods after it. |
| `summary` | MUST be present: a short phrase for a list of operations |
| `description` | MUST be present: what the operation does, and anything a caller has to know first |
| `tags` | MUST have at least one, naming the resource the operation belongs to |

Mailchimp's own description of the Marketing API follows these rules, with IDs such as `getRoot` and `postAccountExport`.

## Define Every Property, and Illustrate It with an Example

Every property MUST be fully defined in the schema: its type, a description, whether it is required, and its constraints, such as `enum`, `format`, `minLength`, and `maximum`. Every parameter and every schema has a description too.

An example illustrates a schema. It MUST NOT stand in for one. A reader should never have to infer the contract from an example:

```yaml
# Bad: the example is the only definition
schema:
  type: object
  example:
    email_address: ada@example.com
    status: subscribed

# Good: the schema is the contract, and each property carries an example
schema:
  type: object
  required: [email_address, status]
  properties:
    email_address:
      type: string
      format: email
      description: The contact's email address.
      examples: [ada@example.com]
    status:
      type: string
      enum: [subscribed, unsubscribed, pending]
      description: The contact's subscription status.
      examples: [subscribed]
```

Every property MUST have at least one example. Documentation tools assemble a whole request or response from the property examples, so a separate full example is optional. When you do write one, it MUST validate against its schema.

## Define Each Schema Once

A schema that appears in more than one place MUST be defined once under `components/schemas` and referenced with `$ref`. Inline copies drift apart, and a generator turns each copy into a separate type.

Name schemas with readable nouns in `PascalCase`: `Campaign`, `CampaignList`, `Problem`. Path parameters name the resource they identify, as in `{list_id}`, so that each one is distinct across the document.

## Document the Errors

Every operation MUST list the error responses it can return, each with a description that says when it happens, and MUST also have a `default` response for any error not listed. All of them use the media type `application/problem+json` and reference one problem details schema, defined once under `components`:

```yaml
responses:
  "201":
    description: The campaign was created.
    content:
      application/vnd.example+json:
        schema:
          $ref: "#/components/schemas/Campaign"
  "404":
    description: The list named in `list_id` doesn't exist.
    content:
      application/problem+json:
        schema:
          $ref: "#/components/schemas/Problem"
  "422":
    description: A field failed validation. The body lists each invalid field.
    content:
      application/problem+json:
        schema:
          $ref: "#/components/schemas/Problem"
  default:
    description: Any other error. The body is a problem details object (RFC 9457).
    content:
      application/problem+json:
        schema:
          $ref: "#/components/schemas/Problem"
```

The listed responses tell a developer what this operation can do wrong and why. The `default` response covers what the list leaves out, such as a `429` or a `500`. Write each description for the operation it is on: "The list named in `list_id` doesn't exist" says more than "Not Found."

Mailchimp's description has a `default` problem details response on every operation.

## Tell the Variants of a oneOf Apart

A `oneOf` says that a value matches one of several schemas. Each variant SHOULD carry a member whose value says which variant it is, and the `oneOf` SHOULD name that member in a `discriminator`:

```yaml
oneOf:
  - $ref: "#/components/schemas/TextCondition"
  - $ref: "#/components/schemas/DateCondition"
discriminator:
  propertyName: condition_type
```

Without it, a client has to try each schema in turn, and a code generator usually falls back to an untyped value.

## Declare Security on Every Operation

Define each security scheme once under `components/securitySchemes`. Then state the `security` requirement on every operation, with the scopes that operation needs:

```yaml
paths:
  /campaigns:
    get:
      operationId: listCampaigns
      security:
        - oauth2: [campaigns:read]
```

A top-level requirement alone says that every operation needs the same access, which is rarely true, and it leaves a reader of one operation to look elsewhere for what it requires. An operation that needs no credential says so with `security: []`.

## Before You Ship

Each rule has a level. A Critical rule, when broken, makes a correct client fail in use, or exposes internals or data to someone who shouldn't see them. A Major rule is hard to change once clients depend on the API. A Minor rule is easy to fix at any time.

### Critical

- Nothing the code does contradicts the description.

### Major

- Every operation has a unique `camelCase` `operationId`.
- Every property has a type and its constraints, and no example stands in for a definition.
- The variants of each `oneOf` can be told apart by a named member.

### Minor

- The description was written and reviewed before the code.
- It declares OpenAPI 3.1 or later, and no schema uses `nullable` or a schema-level `example`.
- The source is YAML where possible, and the served description defaults to JSON.
- Every operation has a `summary`, a `description`, and at least one tag.
- Every property has a description and an example.
- Shared schemas are defined once under `components` with `PascalCase` names.
- Every operation lists the errors it can return, each with a description of when it happens, and has a `default` response for the rest. All of them reference the shared problem details schema.
- Every operation states its own security requirement and scopes.
- Everything the code accepts and returns is in the description.
