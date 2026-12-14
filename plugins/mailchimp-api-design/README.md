# mailchimp-api-design

Skills for designing and building RESTful APIs, drawn from how Mailchimp designs its public APIs.

These skills are for anyone designing an API. They aren't about integrating with Mailchimp; for that, use the `mailchimp-marketing` plugin. This plugin bundles no MCP server.

## Skills

<!-- skills:mailchimp-api-design:start -->
| Skill | Use it when |
| --- | --- |
| [`design-error-responses`](skills/design-error-responses/SKILL.md) | Defining how an API reports failures: status codes, one error body for every endpoint, stable error types, and validation errors that name every failing field. |
| [`name-resources-and-urls`](skills/name-resources-and-urls/SKILL.md) | Laying out an API's resources: naming paths and fields, nesting, choosing identifiers, linking resources, and placing an operation that isn't a plain create, read, update, or delete. |
| [`design-pagination`](skills/design-pagination/SKILL.md) | Designing a list endpoint: how a client asks for a page and gets the next one, page size limits, sort order, and what the response says about the whole collection. |
<!-- skills:mailchimp-api-design:end -->

## Install

See the [repository README](../../README.md#install).
