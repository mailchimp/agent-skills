# mailchimp-api-design

Skills for designing and building RESTful APIs, drawn from how Mailchimp designs its public APIs.

These skills are for anyone designing an API. They aren't about integrating with Mailchimp; for that, use the `mailchimp-marketing-api` plugin. This plugin bundles no MCP server.

## Skills

<!-- skills:mailchimp-api-design:start -->
| Skill | Use it when |
| --- | --- |
| [`design-error-responses`](skills/design-error-responses/SKILL.md) | Defining how an API reports failures: status codes, one error body for every endpoint, stable error types, and validation errors that name every failing field. |
| [`name-resources-and-urls`](skills/name-resources-and-urls/SKILL.md) | Laying out an API's resources: naming paths and fields, nesting, choosing identifiers, linking resources, and placing an operation that isn't a plain create, read, update, or delete. |
| [`design-pagination`](skills/design-pagination/SKILL.md) | Designing a list endpoint: how a client asks for a page and gets the next one, page size limits, sort order, and what the response says about the whole collection. |
| [`choose-media-types`](skills/choose-media-types/SKILL.md) | Deciding what an API puts in Content-Type and how it handles Accept: a media type for its own JSON, alternate formats such as CSV, and requests for a format it doesn't have. |
| [`make-requests-idempotent`](skills/make-requests-idempotent/SKILL.md) | Designing a write that a client might send more than once: a method that is safe to repeat, an idempotency key on POST, what the server stores, and the response to each repeat. |
| [`author-openapi-descriptions`](skills/author-openapi-descriptions/SKILL.md) | Designing or building an API, or writing or reviewing its OpenAPI description: operation names, schemas and their examples, error responses, values with several shapes, and security. |
| [`review-api-design`](skills/review-api-design/SKILL.md) | Reviewing an API or a change to one, from its OpenAPI description, source code, or documentation: a grade set by how serious the open findings are, a report of what to change first, and an offer to make the changes. |
<!-- skills:mailchimp-api-design:end -->

## Install

See the [repository README](../../README.md#install).
