---
name: name-resources-and-urls
description: Use when laying out the resources of an HTTP API or reviewing its URL design, including naming collections, paths, fields, and query parameters, deciding how resources nest, choosing identifiers, linking resources to each other, and finding a place for an operation such as pause, send, or duplicate that isn't a plain create, read, update, or delete.
---

# Name Resources and URLs

Every path in an API names a resource, and a media type is a representation of that resource. A client changes a resource by using an HTTP method to transfer a representation of the new state. It never calls a verb that the API made up.

Most URL design mistakes come from treating paths as function names. This skill states one answer for each choice. Where it says MUST or MUST NOT, treat the rule as a requirement of the design.

## Name Collections and Items

| Part | Rule | Example |
| --- | --- | --- |
| Collection | MUST be a plural noun | `/campaigns` |
| Item | MUST live under its collection's plural name | `/campaigns/{campaign_id}`, never `/campaign/{campaign_id}` |
| Path segment | MUST be lowercase, with hyphens between words | `/merge-fields` |
| JSON member | MUST be `snake_case` | `"email_address"` |
| Query parameter | MUST be `snake_case` | `?since_last_changed=` |
| Path parameter | MUST be `snake_case` and name the resource, which keeps parameters distinct in an OpenAPI description | `{list_id}`, not `{id}` |

Apply one convention to the whole API. A client that has seen one endpoint should be able to guess the spelling of the next.

## Change State, Don't Invent Verbs

A path MUST NOT contain a verb, and an API MUST NOT group operations under a segment such as `actions`. `POST /campaigns/{campaign_id}/pause` treats "pause" as a resource, and it isn't one. It is a change in the state of the campaign.

Find the state that the operation changes, give it a member, and let the client set it:

```http
PATCH /campaigns/{campaign_id}
Content-Type: application/json

{ "status": "paused" }
```

The response is the campaign in its new state. Resuming is the same request with a different value, so the design needs no second endpoint. When a transition isn't allowed, such as pausing a campaign that has finished sending, answer `409`.

Some operations don't set a state. Verifying a domain, sending a test message, and duplicating a campaign all produce something new. Model the thing that is produced as a resource, and create it with POST:

| Operation | Design |
| --- | --- |
| Duplicate a campaign | `POST /campaigns` with the full representation of the new campaign, plus `"source_campaign_id"` |
| Verify a domain | `POST /domains/{domain_id}/verifications` |
| Send a test message | `POST /campaigns/{campaign_id}/deliveries` with `"test": true` in the body |
| Search contacts | `GET /contacts?email_address=` |

To duplicate a resource, the client reads the original and sends its full representation in the body of the POST, changed however the copy should differ. `source_campaign_id` records which campaign it was duplicated from. It doesn't tell the server to do the copying. The request is then an ordinary create: the body is the state of the new resource, and the server doesn't fill in members that the client never saw.

Name the resource after what the operation produces, and follow these rules:

- Use the noun form of the word, which usually differs from the verb: *verification* for *verify*, *cancellation* for *cancel*, *approval* for *approve*, *delivery* for *deliver* or *send*.
- Don't put a qualifier in the name. `test-deliveries` can be read as "deliveries that are tests" or as "test the deliveries." The collection is `deliveries`, and whether a delivery is a test is a member of its representation.
- Check the name with a GET. `GET /domains/{domain_id}/verifications` lists the verifications that have happened, so the name is a noun. If a GET on the path makes no sense, the name is still a verb.

The Mailchimp Marketing API has endpoints under an `actions` segment, such as `/automations/{workflow_id}/emails/{id}/actions/pause`. That is a legacy pattern, and Mailchimp no longer follows it for new endpoints.

## Nest by Ownership

Nest a resource under another only when the child can't exist without the parent. A note belongs to one contact, so `/lists/{list_id}/members/{subscriber_hash}/notes/{note_id}` is right. A resource that is merely related to another gets its own top-level collection and a link.

A path SHOULD hold no more than three identifiers and MUST NOT hold more than five. Long paths are acceptable when clients follow links to reach them, but generated SDKs and people reading logs still handle them directly.

## Link Resources

Every response MUST include links that show how the resource relates to others and where a client can go next. Clients follow those links instead of building URLs from identifiers, which lets a server change a path, or nest a resource more deeply, without breaking them.

[RFC 8288](https://www.rfc-editor.org/rfc/rfc8288.txt) defines what a link is. Whatever format carries them, each link MUST have these parts:

| Part | Meaning |
| --- | --- |
| Target | The URI the link points to |
| Relation type | What the target is to this resource, such as `self`, `next`, or `collection` |
| Attributes | Anything else the format defines about the target, such as its media type or the method to use |

RFC 8288 defines the `Link` header field and no JSON format, so the format of links in a body is yours to choose, and so is the name of the member that holds them. Choose one format and use it in every response. This example uses an array named `_links`:

```json
{
  "id": "8f3a1c0e2b",
  "status": "paused",
  "_links": [
    { "rel": "self", "href": "/campaigns/8f3a1c0e2b" },
    { "rel": "collection", "href": "/campaigns" },
    { "rel": "deliveries", "href": "/campaigns/8f3a1c0e2b/deliveries" }
  ]
}
```

- Every resource MUST have a `self` link.
- Use a relation type from IANA's registry when one fits, and name the rest after the target collection.
- When a link has parts that the client supplies, write it as a URI Template ([RFC 6570](https://www.rfc-editor.org/rfc/rfc6570.txt)), as in `/campaigns{?status,created_since}`.

See [links in responses](references/links.md) for the formats to choose from, including the one Mailchimp's APIs use, and for the `Link` header and template syntax.

## Choose Identifiers

An identifier is an opaque, non-sequential string that the API generates, and clients MUST NOT infer anything from its format. See [identifiers](references/identifiers.md) for the forms to use and for when an API may accept an identifier from another system.

## Treat Names As Permanent

A published name MUST NOT change. Clients have it in code, in logs, and in stored URLs. Change an API by adding to it, and never by renaming or removing.

The Mailchimp Marketing API shows the cost of a name. Its paths still say `/lists`, although the product calls the same thing an audience. Choose names from the domain as customers will describe it in five years, and keep the names of internal systems, teams, and projects out of paths and members.

## Use Extensions Only for Representations

A path names a resource, so it MUST NOT end in an extension that only repeats the default format, such as `/campaigns.json`. An extension is acceptable in two cases:

- **An alternate representation of a resource.** When a client asks for `/lists/{list_id}/members` with `Accept: text/csv`, answer `200` with the CSV, `Vary: Accept`, and `Content-Location: /lists/{list_id}/members.csv`. The `.csv` path is the address of that representation, and a client can also request it directly. Don't redirect to it, which costs the client a second request.
- **A generated file.** An archive of batch results or an export has no other representation, and its path can carry the extension of the file, such as `.zip`.

Published paths and links MUST NOT end in a trailing slash. When a request arrives with one, the server MUST either treat it as the same path without the slash or redirect to that path with `308`. It MUST NOT answer `404` or serve a different resource.

## Before You Ship

Each rule has a level. A Critical rule, when broken, makes a correct client fail in use, or exposes internals or data to someone who shouldn't see them. A Major rule is hard to change once clients depend on the API. A Minor rule is easy to fix at any time.

### Major

- Every collection is a plural noun, and each item's path starts with that plural.
- Path segments are lowercase with hyphens; JSON members, query parameters, and path parameters are `snake_case`.
- No path contains a verb or an `actions` segment. State changes are PATCH or PUT requests that carry the new state.
- An operation that produces something creates a resource named with the noun form of the word, with no qualifier in the name.
- Nesting follows ownership.
- No path has more than five identifiers.
- Every response has links, each with a target and a relation type, in one format across the API. Every resource links to `self`.
- Identifiers are opaque and non-sequential.
- Extensions appear only on alternate representations and generated files, and an alternate representation is served with `Content-Location`.
- No published path ends in a slash.

### Minor

- The documentation says clients must not interpret identifiers.
- A request to a path with a trailing slash is rewritten or redirected.
