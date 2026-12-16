---
name: design-pagination
description: Use when designing or reviewing a list endpoint in an HTTP API, including how a client asks for a page, how it gets the next one, the page size limits, the sort order, and what the response says about the collection as a whole.
---

# Design Pagination

A list endpoint that works on a test database of fifty rows fails in two ways in production. A client that pages while the data changes skips some items and sees others twice, and a client that asks for everything gets a response the server can't build in time. This skill states one answer for each choice in a list endpoint. Where it says MUST or MUST NOT, treat the rule as a requirement of the design.

## Page with a Cursor

A list endpoint MUST page with a cursor. It MUST NOT use an offset for a collection that can change between requests.

An offset counts rows from the start, so it means something different after every insert or delete. When a row is added ahead of a client on page three, the last item of page three appears again on page four. When one is removed, an item is skipped, and nothing tells the client. A cursor marks a position in the sort order, so it points at the same place whatever happens around it.

```http
GET /audiences/{audience_id}/contacts?count=50
GET /audiences/{audience_id}/contacts?count=50&cursor=b3JkZXI6NTA
```

- The cursor MUST be opaque. Clients MUST NOT parse or construct it, and the documentation says so, which leaves the server free to change what it encodes.
- A cursor is valid only with the filters and sort order of the request that produced it. Encode them in the cursor, or a digest of them, and answer `400` when a client sends a cursor with different ones. If the cursor is only a position, such as the identifier of an item, the server can't detect the mismatch, so document that changing filters partway through gives pages that may overlap or skip.
- A cursor that has expired or can't be read gets `400`, with a problem type that tells the client to start again from the first page.

The Mailchimp Marketing API pages its older endpoints with `offset` and `count`, and its newer ones with a cursor: the [list contacts](https://mailchimp.com/developer/marketing/api/audiences/contacts/get-audience-contact-list.md) endpoint takes `cursor` and returns `next_cursor`.

## Set a Default and a Maximum Page Size

Every list endpoint MUST have a default page size and a documented maximum, and the maximum SHOULD be no more than 100. Without a maximum, one request can ask for the whole collection, and a large one makes every response slow to build and slow to parse. A client that wants more pages through the results.

| Parameter | Rule |
| --- | --- |
| `count` | The number of items to return. Document the default and the maximum. |
| A `count` above the maximum | `400`, with the maximum in `detail`. Don't lower it silently, or the client believes it received everything it asked for. |
| A `count` below 1, or not a number | `400` |

## Say Where the Next Page Is

The response MUST carry the way to get the next page, and its absence MUST mean that this is the last page. Clients MUST NOT detect the end by counting items, because a full final page looks the same as any other.

```json
{
  "contacts": [],
  "next_cursor": "b3JkZXI6MTAw",
  "_links": [
    { "rel": "self", "href": "/audiences/8f3a1c0e2b/contacts?count=50&cursor=b3JkZXI6NTA" },
    { "rel": "next", "href": "/audiences/8f3a1c0e2b/contacts?count=50&cursor=b3JkZXI6MTAw" },
    { "rel": "info", "href": "/audiences/8f3a1c0e2b/contacts/info" }
  ]
}
```

- Return the cursor as `next_cursor`, and also return a `next` link that already contains it. A client that follows the link never builds a URL.
- Send the same `next` link as a `Link` header field ([RFC 8288](https://www.rfc-editor.org/rfc/rfc8288.txt)), so that a client can page without parsing the body.
- On the last page, omit `next_cursor` and the `next` link. Don't send them with an empty or null value.
- A page with no items is `200` with an empty array. It is never `404`.
- To let clients page backward, add a `prev` link whose cursor is the position of the first item on this page.

Name the array after the collection, as in `contacts`, and keep every other member of the response about the page.

## Fix the Sort Order

Every list MUST have a documented, stable sort order that ends in a unique key. If two items can tie, their order can differ between requests, and items move across page boundaries. Sorting by `created_at` alone isn't stable, because two items can share a timestamp. Sort by `created_at` and then by the identifier.

When clients can choose the sort, give them a fixed set of fields, and append the unique key yourself.

## Put the Total in an Info Resource

A list response MUST NOT include a total count. Counting a filtered collection gets slower as it grows, and the count is out of date by the time the client reads it.

When clients need a total, give the collection an info resource, such as `/campaigns/info`, and link to it from every page with the relation type `info`. It accepts the same filters as the collection, and the link on a filtered page carries those filters. It returns facts about the whole collection:

```json
{ "total_items": 18420, "counted_at": "2026-12-14T22:10:00Z" }
```

The count may be computed on request, or refreshed in the background and cached. Either way, `counted_at` tells the client how old it is. Reserve `info` so that it can't be used as an item's identifier.

## Before You Ship

Each rule has a level. A Critical rule, when broken, makes a correct client fail in use, or exposes internals or data to someone who shouldn't see them. A Major rule is hard to change once clients depend on the API. A Minor rule is easy to fix at any time.

### Critical

- The sort order ends in a unique key, such as the identifier, so that no two items tie.

### Major

- The endpoint pages with an opaque cursor.
- `count` has a maximum of 100 or less, and a value outside the range is a `400`.
- The response has `next_cursor` and a `next` link in the body and in a `Link` header, and the last page has neither.
- An empty page is `200` with an empty array.
- No page carries a total count. A total, when offered, comes from an info resource that every page links to, with the time it was counted.

### Minor

- The documentation says clients must not interpret the cursor.
- `count` has a documented default.
- The sort order is documented.
