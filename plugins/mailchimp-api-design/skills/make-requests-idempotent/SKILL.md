---
name: make-requests-idempotent
description: Use when designing or reviewing a write in an HTTP API that a client might send more than once, such as a create or a payment that is retried after a timeout, a dropped connection, or a redelivery from a queue. Covers choosing a method that is safe to repeat, accepting an idempotency key on POST, what the server stores, and the response to each kind of repeated request.
---

# Make Requests Idempotent

A client that sends a write and gets no answer can't tell whether the write happened. It has to retry, and a retried POST that creates a second order, charge, or message is the server's fault, not the client's. An idempotent request has the same effect whether it arrives once or five times.

This skill states one answer for each choice. Where it says MUST or MUST NOT, treat the rule as a requirement of the design.

## Prefer a Method That Is Already Idempotent

Section 9.2.2 of [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.txt) defines PUT and DELETE as idempotent, along with the safe methods. When the client can name the resource before it exists, with an identifier it supplies or derives, design the write as a PUT to that path. Repeating it replaces the resource with the same state, and no key is needed.

The Mailchimp Marketing API does this for contacts. A client computes the contact's identifier from the email address and sends `PUT /lists/{list_id}/members/{subscriber_hash}`, which creates the contact or updates it, however many times it is sent.

| Method | Rule |
| --- | --- |
| PUT | MUST be idempotent in effect. The same request twice leaves the same state. The status may differ: `201` when it creates, `200` when it replaces. |
| DELETE | MUST be idempotent in effect. A repeat finds the resource gone and returns `404`, which a client treats as done. It never returns a `5xx`. |
| PATCH | Idempotent only when it sets values. A PATCH that increments, appends, or toggles isn't, and it needs a key like a POST. |
| POST | Not idempotent. It needs a key whenever its effect shouldn't happen twice. |

## Accept an Idempotency Key on POST

Every POST that creates a resource, or has any effect that shouldn't happen twice, MUST accept the `Idempotency-Key` request header. The header comes from the Internet-Draft [The Idempotency-Key HTTP Header Field](https://www.ietf.org/archive/id/draft-ietf-httpapi-idempotency-key-header-09.txt).

```http
POST /payments
Idempotency-Key: "8e03978e-40d5-43e8-bc93-6894a57f9324"
Content-Type: application/json

{ "amount": 4200, "currency": "USD" }
```

- The client generates the key, one per operation, and sends the same key on every retry of that operation.
- The key SHOULD be a UUID ([RFC 9562](https://www.rfc-editor.org/rfc/rfc9562.txt)), and the documentation tells clients to send one. The server accepts any string, and it MUST NOT reject a key for its form.
- The header's value is a quoted string, as the draft defines it.
- The server MUST NOT read meaning into the key. It is an opaque value to compare.
- The operation SHOULD require the header when a duplicate would cost money or send something, such as a payment or a message. A request without it gets `400`. On other operations the header is optional.

## Store the Key with the Request and the Response

For each key, the server keeps three things: the key, a fingerprint of the request, and the response it sent.

- Scope the key to the caller and the operation. The same UUID from two accounts, or on two endpoints, is two keys.
- The fingerprint is a digest of the method, the path, and a normalized form of the body. It is how the server tells a retry from a different request that reuses the key. Normalize before hashing, so that the same request with different white space or member order still matches. For a JSON body, the JSON Canonicalization Scheme ([RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.txt)) defines the normalized form.
- Save the key and make the change as one step that either happens completely or doesn't happen at all, such as a single database transaction. If the server can save one without the other, a crash in between leaves a payment with no key, which a retry then duplicates, or a key with no payment, which blocks the retry.
- Store the response once the operation completes, whether it succeeded or failed with a `4xx`. A `4xx` is a final answer for that key: the same request would fail the same way, so a repeat gets the stored failure. A client that corrects the problem sends a new request with a new key.
- When the operation fails with a `5xx` before it has any effect, release the key, so that the retry runs.

Keys expire. The server SHOULD keep a key for at least 24 hours, which has to be longer than any client's retry schedule, and the documentation MUST state the period.

## Answer Each Kind of Repeat

| The request arrives with | Answer |
| --- | --- |
| A key the server hasn't seen | Run the operation, store the result, and return it |
| A known key and the same fingerprint, after the first request finished | Return the stored response, with its original status code and body. Don't run the operation again. |
| A known key and the same fingerprint, while the first request is still running | `409`. The client waits and retries. |
| A known key and a different fingerprint | `422`. The client reused a key for a different operation, and retrying won't help. |

Send each error as problem details with its own `type`, so that a client can tell the two apart without reading `detail`.

A stored response is the same response. Don't add a header or a member that marks it as a repeat, because a client shouldn't need to care which attempt produced the answer it received.

## Tell Clients How to Retry

The server's design is only half of this. The documentation MUST tell clients three things:

- Generate the key before the first attempt, and store it with the operation, so that a retry after a crash uses the same one.
- Retry on a timeout, a dropped connection, a `5xx`, or a `409` for a request in progress, always with the same key.
- Never retry a `422` for a reused key, and never reuse a key for a new operation.

## Before You Ship

Each rule has a level. A Critical rule, when broken, makes a correct client fail in use, or exposes internals or data to someone who shouldn't see them. A Major rule is hard to change once clients depend on the API. A Minor rule is easy to fix at any time.

### Critical

- A repeated PUT or DELETE leaves the same state.
- A POST requires `Idempotency-Key` where a duplicate costs money or sends something.
- Keys are scoped to the caller and the operation.
- The key and the operation's effect are saved together or not at all.
- A repeat returns the stored response unchanged, a request in progress gets `409`, and a reused key with a different request gets `422`.

### Major

- Writes that can name their resource are PUT requests.
- Every POST whose effect shouldn't happen twice accepts `Idempotency-Key`.
- The fingerprint is taken from a normalized form of the request.

### Minor

- The documentation tells clients to send a UUID.
- The server accepts any string as a key.
- The retention period is at least 24 hours.
- The retention period is documented.
- The documentation tells clients when to retry and with which key.
