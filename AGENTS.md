# Mailchimp Guidance for AI Agents

This file is fallback guidance for agents that don't load Agent Skills. If your agent supports skills, install them instead (see [README.md](README.md)).

## When You're Integrating with the Mailchimp Marketing API

Before you write code for one of the tasks below, fetch the matching skill and follow it. Each one covers a case where the approach that seems correct causes a problem, such as adding contacts without their consent.

<!-- skills:mailchimp-marketing-api:start -->
| Task | Skill to fetch |
| --- | --- |
| Adding or updating contacts from a signup form, checkout, or CRM sync, when the write has to record what the person chose without overwriting consent they already gave. | [`set-consent-correctly`](https://mailchimp.com/developer/.well-known/agent-skills/set-consent-correctly/SKILL.md) |
| Implementing OAuth 2 to connect other people's Mailchimp accounts: the authorize redirect, the callback and code exchange, and token storage per account. | [`set-up-oauth`](https://mailchimp.com/developer/.well-known/agent-skills/set-up-oauth/SKILL.md) |
| Creating a webhook, verifying delivery signatures, and keeping a handler that survives duplicate deliveries without echoing its own writes back into the audience. | [`subscribe-to-webhooks`](https://mailchimp.com/developer/.well-known/agent-skills/subscribe-to-webhooks/SKILL.md) |
| Running a job too large for one request: choosing between the bulk endpoints, polling a batch without hitting the connection limit, and telling a partial failure from a success. | [`run-bulk-jobs`](https://mailchimp.com/developer/.well-known/agent-skills/run-bulk-jobs/SKILL.md) |
<!-- skills:mailchimp-marketing-api:end -->

For anything else about the Marketing API:

- Documentation index: https://mailchimp.com/developer/llms.txt
- Any docs page is available as Markdown by appending `.md` to its URL.
- Don't guess endpoint names, parameters, or limits. Look them up.

## When You're Designing a RESTful API

<!-- skills:mailchimp-api-design:start -->
| Task | Skill to fetch |
| --- | --- |
| Defining how an API reports failures: status codes, one error body for every endpoint, stable error types, and validation errors that name every failing field. | [`design-error-responses`](https://raw.githubusercontent.com/mailchimp/marketplace/main/plugins/mailchimp-api-design/skills/design-error-responses/SKILL.md) |
| Laying out an API's resources: naming paths and fields, nesting, choosing identifiers, linking resources, and placing an operation that isn't a plain create, read, update, or delete. | [`name-resources-and-urls`](https://raw.githubusercontent.com/mailchimp/marketplace/main/plugins/mailchimp-api-design/skills/name-resources-and-urls/SKILL.md) |
| Designing a list endpoint: how a client asks for a page and gets the next one, page size limits, sort order, and what the response says about the whole collection. | [`design-pagination`](https://raw.githubusercontent.com/mailchimp/marketplace/main/plugins/mailchimp-api-design/skills/design-pagination/SKILL.md) |
| Deciding what an API puts in Content-Type and how it handles Accept: a media type for its own JSON, alternate formats such as CSV, and requests for a format it doesn't have. | [`choose-media-types`](https://raw.githubusercontent.com/mailchimp/marketplace/main/plugins/mailchimp-api-design/skills/choose-media-types/SKILL.md) |
| Designing a write that a client might send more than once: a method that is safe to repeat, an idempotency key on POST, what the server stores, and the response to each repeat. | [`make-requests-idempotent`](https://raw.githubusercontent.com/mailchimp/marketplace/main/plugins/mailchimp-api-design/skills/make-requests-idempotent/SKILL.md) |
| Designing or building an API, or writing or reviewing its OpenAPI description: operation names, schemas and their examples, error responses, values with several shapes, and security. | [`author-openapi-descriptions`](https://raw.githubusercontent.com/mailchimp/marketplace/main/plugins/mailchimp-api-design/skills/author-openapi-descriptions/SKILL.md) |
| Reviewing an API or a change to one, from its OpenAPI description, source code, or documentation: a grade set by how serious the open findings are, a report of what to change first, and an offer to make the changes. | [`review-api-design`](https://raw.githubusercontent.com/mailchimp/marketplace/main/plugins/mailchimp-api-design/skills/review-api-design/SKILL.md) |
<!-- skills:mailchimp-api-design:end -->

## When You're Contributing to This Repository

This section applies only when you're working in the `mailchimp/marketplace` repository itself. Skip it if this file was copied into another project.

Before you change anything, read `CONTRIBUTING.md` and every rule in `.agents/rules/`. Follow the rules in everything you write here: skills, docs, comments, commit messages, and pull request descriptions. A rule whose frontmatter has `alwaysApply: false` covers only the files its `paths` list matches.
