---
name: design-error-responses
description: Use when designing or reviewing how an HTTP API reports failures, including choosing status codes, defining the error body, reporting validation errors on several fields, and writing the error handler or the error section of an OpenAPI document. Covers the problem details format (RFC 9457), stable error types that clients can branch on, and errors produced by gateways and proxies in front of the API.
---

# Design Error Responses

An error response has two readers. Client code reads the status code and a stable identifier to decide what to do next. A person reads the message to fix the request. Most error designs serve the second reader and leave the first to match on message text, which breaks the first time someone rewords a message.

Use the problem details format from [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457.txt) for every error the API returns. It gives each reader its own fields, and clients and tooling already know its shape.

RFC 9457 leaves several choices open, and this skill closes them. Where it says MUST or MUST NOT, treat the rule as a requirement of the design, including where the RFC only recommends it or permits something else.

## One Shape for Every Error

Send every `4xx` and `5xx` response with `Content-Type: application/problem+json` and the same top-level members:

```http
HTTP/1.1 409 Conflict
Content-Type: application/problem+json

{
  "type": "https://api.example.com/problems/bike-unavailable",
  "title": "Bike Unavailable",
  "status": 409,
  "detail": "Bike 4417 is rented until 14:30 UTC.",
  "instance": "3b4dcb40-0b6b-4820-bfaa-41267b3826ea"
}
```

| Member | Reader | Rule |
| --- | --- | --- |
| `type` | Client code | A URI that identifies the kind of problem. It is the only member clients branch on, so it MUST NOT change once published. |
| `title` | People | A short summary of the type. It MUST be the same for every occurrence of that type. |
| `status` | Both | It MUST be a status code registered with IANA, and it MUST equal the code on the HTTP status line. |
| `detail` | People | What went wrong in this occurrence and what would fix it. It MUST NOT be written for a program to parse. |
| `instance` | Support | The unique identifier for the request, sent as a bare value. Its format MUST NOT carry meaning. |

A problem details object MUST NOT have a top-level `code` member, or any other top-level member that says what kind of problem occurred. That is the job of `type`, and with two identifiers, clients branch on whichever they saw first, so both become permanent.

Define the shape once, in shared middleware or a base exception handler, so that an endpoint can't return anything else. In an OpenAPI document, define one `Problem` schema and reference it from every error response.

The Mailchimp Marketing API reports errors this way. Its [Errors](https://mailchimp.com/developer/marketing/api-concepts/errors.md) page shows a `405` sent as `application/problem+json` with these five members.

## Make `instance` an Opaque Identifier

`instance` is the unique identifier for the request, and nothing more. RFC 9457 defines it as a URI reference, which leads designs to fill it with the request path, a URL, or a `urn:uuid:` value. Don't use any of those. Send the bare identifier, as the Mailchimp Marketing API does:

```json
"instance": "3b4dcb40-0b6b-4820-bfaa-41267b3826ea"
```

- Generate one identifier per request and propagate it through the whole life of the request: every service, queue, and job the request reaches. Each of them writes it to its log entries, so that one search returns every log for the request, whichever systems handled it.
- Put that identifier in `instance`, with no scheme, host, path, or prefix around it. A developer who reports a problem quotes it, and you search for it.
- Document that the value is opaque. Clients MUST NOT parse it, and its format MUST NOT be construed as having any meaning, so that you can change how it is generated.
- Don't add a second member, such as `request_id` or `trace_id`, that carries the same value.

## Choose the Status Code First

The status code is the part of an error that every HTTP client, proxy, and monitoring tool understands, so it has to be right before the body matters. Section 15 of [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.txt) defines each code, and IANA maintains a [registry of HTTP status codes](https://www.iana.org/assignments/http-status-codes/http-status-codes.txt).

Never return a `2xx` status with an error in the body. Retries, caches, alerting, and client libraries all treat the response as a success.

| Situation | Code | Commonly sent instead |
| --- | --- | --- |
| The body isn't parseable, or the request is malformed | `400` | `500`, when the parser's exception isn't caught |
| No credential, or a credential that isn't valid | `401` | `403` |
| A valid credential that isn't allowed to do this | `403` | `401`, which tells the client to authenticate again and changes nothing |
| The resource doesn't exist | `404` | `400` |
| The request is well formed, but the resource's current state rules it out | `409` | `400` |
| The body parses, but its values fail validation | `422` | `400`, which works if you use it for every validation failure and never mix the two |
| The client is sending too many requests | `429`, with `Retry-After` | `403` or `503` |
| A fault in the server | `500` | `400`, which sends the developer looking for a mistake in a correct request |
| A dependency is down or the server is overloaded | `503`, with `Retry-After` when you can estimate it | `500` |

There is one case for sending `404` where the table says `403`. A `403` confirms that the resource exists, and sometimes that is more than the caller should learn: that an account uses a given email address, or that a private project has a given name. When existence is itself private, return `404` to a caller who isn't allowed to see the resource, with the same body an ID that was never assigned would get. Section 15.5.4 of RFC 9110 permits this. Apply it to a whole resource type, not case by case, and say so in the documentation, because a developer who lacks a permission otherwise spends time looking for a wrong ID.

A client decides whether to retry from the class of the code. A `4xx` means the same request fails again until something changes, and a `5xx` means it may succeed later. A server fault reported as `4xx` stops clients from retrying, and a client mistake reported as `5xx` makes them retry a request that can't succeed.

## Give Each Problem a Stable Type

`type` is the contract. Give each distinct problem that a client could handle differently its own URI, and keep the list short: a client can't write a branch for each of two hundred types.

- Use an absolute URI that you control, such as `https://api.example.com/problems/bike-unavailable`. RFC 9457 allows relative URIs and warns that clients resolve them inconsistently.
- Serve documentation at that URI when you can. A developer who sees the error pastes the value into a browser.
- When the status code says everything there is to say, omit `type` or set it to `about:blank`. `title` then MUST be the reason phrase that the IANA registry gives for the status code, such as "Not Found" for `404`. RFC 9457 only recommends this.
- Before you define a type, check IANA's [registry of HTTP problem types](https://www.iana.org/assignments/http-problem-types/http-problem-types.txt), and use a registered type when one describes the problem.
- Removing or renaming a type is a breaking change. Adding one is not, provided that clients fall back on the status code for types they don't recognize, so document that fallback.

## Report Every Validation Failure in One Response

A response that names only the first invalid field makes the developer fix and resend once per field. Validate the whole request and return every failure together, in an extension member:

```http
HTTP/1.1 422 Unprocessable Content
Content-Type: application/problem+json

{
  "type": "https://api.example.com/problems/validation-failed",
  "title": "Validation Failed",
  "status": 422,
  "detail": "Two fields are invalid.",
  "instance": "0c6f2a1e-58d3-4b7a-9e41-7d2b8a6c3f10",
  "errors": [
    { "pointer": "#/start_time", "detail": "Must be a time in the future." },
    { "pointer": "#/rider/email", "detail": "Must be an email address." }
  ]
}
```

The members of each entry are yours to choose, and the rules for the top-level object don't apply to them. An entry may carry its own `code`, for example, so that a client can tell a missing value from one that is out of range. This example uses `pointer` and `detail`, which is the form RFC 9457 uses in its own example.

`pointer` is a JSON Pointer ([RFC 6901](https://www.rfc-editor.org/rfc/rfc6901.txt)) into the request body. It locates a nested field or an array element without ambiguity, where a bare field name such as `email` doesn't say which object it belongs to. For a query or header parameter, name it in a separate key such as `parameter`.

The Mailchimp Marketing API does the same with an `errors` list whose entries carry `field` and `message`, as its "Invalid Resource" example shows. Whichever key names you choose, use them on every endpoint.

When the failures don't share a type, such as an invalid field and a suspended account, return the one the client has to resolve first. Don't invent a container type that wraps unrelated problems, and don't use `207`.

## Keep Internals Out of the Body

`detail` is for the person correcting the request, and RFC 9457 says that problem details are not a debugging tool for the implementation. Hold the design to these rules:

- `detail` MUST NOT contain debugging information: no stack trace, exception text, SQL, file path, or internal hostname.
- No other member may carry that information either. A problem details object MUST NOT have a member such as `trace`, `stack`, `exception`, or `debug`, in any environment that clients can reach.
- Consumers MUST NOT parse `detail`, so don't write one that invites it. When a client needs a value from the error, such as the time a bike becomes available, put it in a named extension member with a documented type.
- For a `500`, send a fixed `detail`. Whatever the exception says belongs in the log, under the `instance` value.

## Errors That Don't Come from Your Code

A load balancer, gateway, or content delivery network in front of the API produces its own `413`, `429`, `502`, `503`, and `504` responses. By default they are HTML or plain text, and a client that parses every error as JSON throws on them.

- Configure each layer to return `application/problem+json` for the errors it generates. Most gateways support custom error responses or templates.
- Make sure the framework's own fallbacks follow the format too: the unmatched route, the unsupported method, the body that fails to parse, and the unhandled exception.
- Where you can't control a layer, document that some `5xx` and `429` responses may have no JSON body, so that clients branch on the status code before they parse.

## Before You Ship

Each rule has a level. A Critical rule, when broken, makes a correct client fail in use, or exposes internals or data to someone who shouldn't see them. A Major rule is hard to change once clients depend on the API. A Minor rule is easy to fix at any time.

### Critical

- No error is returned with a `2xx` status, and `status` in the body is a registered code that matches the status line.
- No stack trace, query, or internal name appears in any member.
- Errors generated by the gateway or proxy use the same format, or the documentation says which ones don't.

### Major

- Every `4xx` and `5xx` response, including the framework's fallbacks, is `application/problem+json` with the same members.
- Each problem type is an absolute URI that is documented and treated as part of the API's contract. Where `type` is `about:blank` or absent, `title` is the reason phrase for the status code.
- No problem details object has a top-level `code` member.
- `instance` is the bare, opaque identifier for the request, with no URL, path, or `urn:` prefix, and it appears in the logs. No other member repeats it.
- Nothing in `detail` is meant to be parsed.

### Minor

- Validation responses list every failing field, each with a pointer to its location.
- The OpenAPI document references one shared problem schema from every error response.
