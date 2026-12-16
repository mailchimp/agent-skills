---
name: choose-media-types
description: Use when deciding what an HTTP API puts in Content-Type and how it handles Accept, including naming a media type for the API's own JSON, serving an alternate format such as CSV, and answering a request for a format the API doesn't have.
---

# Choose Media Types

A path names a resource, and a media type names a representation of it. Most APIs label everything `application/json`, which says the body is JSON and nothing about whose format it is. This skill covers the name to give your representations and how to negotiate them. Where it says MUST or MUST NOT, treat the rule as a requirement of the design.

## Give Representations a Vendor Media Type

A public API SHOULD name its own JSON representations with a media type in the vendor tree that [RFC 6838](https://www.rfc-editor.org/rfc/rfc6838.txt) defines, with the `+json` structured syntax suffix from [RFC 6839](https://www.rfc-editor.org/rfc/rfc6839.txt):

```http
HTTP/1.1 200 OK
Content-Type: application/vnd.example+json
```

Here `example` is the organization. The name tells a client whose format it is reading, and it gives the organization a place to distinguish formats later without changing paths.

- Use one vendor type for the whole API. Don't define a type per resource.
- To say which resource or which version of a format a body holds, the type MAY take a `profile` parameter, as in `application/vnd.example+json; profile="https://api.example.com/profiles/campaign"`. [RFC 6906](https://www.rfc-editor.org/rfc/rfc6906.txt) describes profiles. Define the parameter when you register the type.
- The suffix MUST be `+json` when the body is JSON, so that generic clients and tools can parse it.
- Register the type with IANA. Registration in the vendor tree needs no standards review.
- Error responses keep `application/problem+json`. They are not the API's own format.

## Negotiate with Accept

| Request | Answer |
| --- | --- |
| No `Accept`, or `Accept: */*` | `200` with the vendor type |
| `Accept: application/vnd.example+json` | `200` with the vendor type |
| `Accept: application/json` | `200` with the same body, labeled with the vendor type. Generic clients send this, and the API MUST keep answering them. |
| `Accept` names only formats the API doesn't have | `406`, with a problem details body that lists the available types |
| A request body in a `Content-Type` the API doesn't read | `415` |

A client that asks for `application/json` gets `Content-Type: application/vnd.example+json`, not `application/json`. The suffix says the body is JSON, so the client can parse it, and the API has one name for its format whatever the client asked for.

Every response whose format depends on `Accept` MUST carry `Vary: Accept`, or a cache can hand one client the format another asked for.

## Serve Alternate Representations

When a resource has a second format, such as CSV, give that representation an address of its own, which is the resource's path with the format's extension: `/invoices.csv`. A person can paste that address into a spreadsheet or a browser, neither of which can set an `Accept` header.

The `.csv` path isn't a second switch on the same resource. It is the address of one representation, and two things tie it to the resource:

- **A link.** The JSON representation SHOULD carry a link with the relation type `alternate`, the address as its target, and the media type in `type`:

  ```json
  { "rel": "alternate", "href": "/invoices.csv", "type": "text/csv" }
  ```

- **`Content-Location`.** A client can also ask the resource itself for the format with `Accept`, and the response says which representation it sent:

  ```http
  GET /invoices
  Accept: text/csv

  HTTP/1.1 200 OK
  Content-Type: text/csv
  Vary: Accept
  Content-Location: /invoices.csv
  ```

  `Content-Location` gives the address of the representation in the body, as Section 8.7 of [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.txt) defines it. Don't redirect to it, which costs the client a second request.

An API MUST NOT choose a representation with a query parameter, such as `?format=csv`. Query parameters filter and page a resource. The media type says which representation of it the client gets, and the path says where that representation lives.

## Before You Ship

Each rule has a level. A Critical rule, when broken, makes a correct client fail in use, or exposes internals or data to someone who shouldn't see them. A Major rule is hard to change once clients depend on the API. A Minor rule is easy to fix at any time.

### Critical

- A client that sends `Accept: application/json` still gets a `200`, with the vendor type in `Content-Type`.
- Responses that vary by `Accept` say so with `Vary`.

### Major

- Success responses carry one vendor media type with the `+json` suffix.
- An unsatisfiable `Accept` gets `406`, and an unreadable request body gets `415`.
- An alternate representation has its own address, an `alternate` link points to it, and a request with `Accept` gets `200` with `Content-Location`, not a redirect.
- No query parameter selects the format.

### Minor

- The vendor media type is registered.
