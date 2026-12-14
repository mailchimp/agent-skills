# Links in Responses

This reference covers the formats for the links that `name-resources-and-urls` requires: links in a JSON body, `Link` header fields, and URI Templates.

## Links in a JSON Body

[RFC 8288](https://www.rfc-editor.org/rfc/rfc8288.txt) defines a link as a target, a relation type, and optional attributes, and it leaves the JSON form open. Two published formats cover most needs. Choose one, name its member as you like, and use it in every response.

| Format | Shape | Suits |
| --- | --- | --- |
| Link objects in an array | `[{ "rel": "self", "href": "..." }]` | APIs where one target has several links, or where links carry a method or a schema |
| An object keyed by relation type | `{ "self": { "href": "..." } }` | APIs where a client looks up one relation by name |

### Link Objects in an Array

Each entry states its relation type and target. The members come from the Link Description Object in [JSON Hyper-Schema](https://www.ietf.org/archive/id/draft-handrews-json-schema-hyperschema-02.txt), an Internet-Draft, which defines `rel`, `href`, and attributes such as `title`, `targetMediaType`, and `targetSchema`. In that specification, `href` is always a URI Template.

Mailchimp's APIs use this shape, in a member named `_links`, and new Mailchimp endpoints follow it. The format follows an earlier draft of JSON Hyper-Schema, so its link objects also have `method` and `schema`:

```json
{
  "_links": [
    {
      "rel": "self",
      "href": "https://api.mailchimp.com/3.0/lists",
      "method": "GET",
      "targetSchema": "https://api.mailchimp.com/schema/3.0/Definitions/Lists/CollectionResponse.json",
      "schema": "https://api.mailchimp.com/schema/3.0/Paths/Lists/Collection.json"
    },
    {
      "rel": "create",
      "href": "https://api.mailchimp.com/3.0/lists",
      "method": "POST",
      "targetSchema": "https://api.mailchimp.com/schema/3.0/Definitions/Lists/Response.json",
      "schema": "https://api.mailchimp.com/schema/3.0/Definitions/Lists/POST.json"
    },
    {
      "rel": "next",
      "href": "https://api.mailchimp.com/3.0/lists?offset=10&count=10",
      "method": "GET",
      "targetSchema": "https://api.mailchimp.com/schema/3.0/Definitions/Lists/CollectionResponse.json",
      "schema": "https://api.mailchimp.com/schema/3.0/Paths/Lists/Collection.json"
    }
  ]
}
```

| Member | Meaning |
| --- | --- |
| `rel` | The relation type |
| `href` | A fully qualified URL for the target |
| `method` | The HTTP method to use with `href` |
| `targetSchema` | The URL of the schema that the response conforms to |
| `schema` | The URL of the schema that the request conforms to: its body for a POST, PUT, or PATCH, and its parameters for a GET |

Because each link names its method, one resource can list several links to the same URL.

This is Mailchimp's format, shown as one worked example of link objects in an array. A new API doesn't need to copy it. Keep `rel` and `href`, and add only the attributes your clients will use.

### An Object Keyed by Relation Type

The Internet-Draft [JSON Hypertext Application Language](https://www.ietf.org/archive/id/draft-kelly-json-hal-11.txt) (HAL) defines this shape. Each key is a relation type, and each value is a link object or an array of them:

```json
{
  "_links": {
    "self": { "href": "/campaigns/8f3a1c0e2b" },
    "search": { "href": "/campaigns{?status,created_since}", "templated": true }
  }
}
```

A link object has a required `href` and optional members that include `templated`, `type`, `title`, and `deprecation`. `templated` is `true` when `href` is a URI Template.

HAL also defines its own media type, `application/hal+json`, and an `_embedded` member for copies of related resources. An API that takes HAL's link shape and serves it under its own vendor media type isn't serving HAL, so say in the documentation which parts you adopted.

### Rules for Either Format

- Use a relation type registered with IANA when one fits: `self`, `next`, `prev`, `first`, `last`, `collection`, `item`, `up`, `related`. IANA keeps the [registry of link relations](https://www.iana.org/assignments/link-relations/link-relations.txt).
- For anything else, use a lowercase, hyphenated name that matches the path segment of the target collection, such as `merge-fields`.
- A relation type is part of the API's contract. It MUST NOT change once published.
- Don't mix formats. Every response in one API uses the same member name and the same shape.

## Link Header Fields

RFC 8288 defines the `Link` header field. Use it in two cases:

- **Paging.** Send `next`, `prev`, `first`, and `last` as header links, so that a client can page without parsing the body.
- **Representations with no place for links.** A CSV or a file download can still say where it came from.

```http
HTTP/1.1 200 OK
Content-Type: text/csv
Content-Location: /lists/57afe96172/members.csv
Link: </lists/57afe96172/members.csv?cursor=b3JkZXI6MTAw>; rel="next",
      </lists/57afe96172>; rel="up"
```

The target goes in angle brackets, and `rel` is required. When a response has both a body link and a header link for the same relation type, they MUST have the same target.

## URI Templates

[RFC 6570](https://www.rfc-editor.org/rfc/rfc6570.txt) defines URI Templates. Use one whenever a link has a part that the client supplies, and mark it the way your link format provides.

| Template | Expands to |
| --- | --- |
| `/lists/{list_id}` | `/lists/57afe96172` |
| `/lists{?count,cursor}` | `/lists?count=50&cursor=b3JkZXI6MTAw` |
| `/lists/{list_id}/members{?status,since_last_changed}` | `/lists/57afe96172/members?status=subscribed` |

- `{name}` substitutes a value into the path.
- `{?a,b}` adds a query string from whichever of the named variables the client supplies, and omits the rest.
- Variable names are `snake_case`, and they match the query and path parameter names in the API's documentation.

A client expands a template with a library that implements RFC 6570. It doesn't build the URL with string concatenation, which gets the encoding of reserved characters wrong.

Templates are also the answer for clients that hold an identifier and no link, such as a job that stores a contact's ID. Publish the template for each resource in the API's root response, and the client expands it instead of hardcoding the path.
