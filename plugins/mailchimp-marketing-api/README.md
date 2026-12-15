# mailchimp-marketing-api

Mailchimp is how a business stays in touch with the people who care about it. A coffee roaster, a nonprofit, a software company: each one keeps a list of customers, donors, or subscribers, and uses Mailchimp to send that list email and SMS: newsletters, product launches, order updates, or a discount for people who haven't bought anything since spring.

The [Marketing API](https://mailchimp.com/developer/marketing/) is how you do that from code instead of from the Mailchimp app. You might be building an integration that connects another platform to the Mailchimp accounts its users already have, running Mailchimp for clients, or automating your own marketing.

This plugin gives an AI coding agent skills for building on the Marketing API.

Each skill covers a task where the approach that seems correct causes a problem, such as adding contacts without their consent. For everything else, the API reference is enough.

## Skills

<!-- skills:mailchimp-marketing-api:start -->
| Skill | Use it when |
| --- | --- |
| [`set-consent-correctly`](skills/set-consent-correctly/SKILL.md) | Adding or updating contacts from a signup form, checkout, or CRM sync, when the write has to record what the person chose without overwriting consent they already gave. |
| [`set-up-oauth`](skills/set-up-oauth/SKILL.md) | Implementing OAuth 2 to connect other people's Mailchimp accounts: the authorize redirect, the callback and code exchange, and token storage per account. |
| [`subscribe-to-webhooks`](skills/subscribe-to-webhooks/SKILL.md) | Creating a webhook, verifying delivery signatures, and keeping a handler that survives duplicate deliveries without echoing its own writes back into the audience. |
| [`run-bulk-jobs`](skills/run-bulk-jobs/SKILL.md) | Running a job too large for one request: choosing between the bulk endpoints, polling a batch without hitting the connection limit, and telling a partial failure from a success. |
<!-- skills:mailchimp-marketing-api:end -->

## MCP Server

This plugin bundles the Mailchimp developer docs MCP server (`https://mailchimp.com/developer/_mcp/server`). It searches the published documentation. It doesn't read or change a Mailchimp account, and it needs no credential. See "[Docs MCP Server](https://mailchimp.com/developer/marketing/build/ai-tools/mcp-server)."

## Install

See the [repository README](../../README.md#install).
