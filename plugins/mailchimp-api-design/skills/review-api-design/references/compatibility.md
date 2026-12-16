# Compatibility

These rules apply only to an API that is published, meaning clients outside the team already call it. On an API that isn't published yet, nothing here applies, because no client can break.

## Breaking Changes

Every rule in this section has the level Breaking. A change that fails one of them stops clients that work today, and the review's grade is F.

- No published path, operation, parameter, header, member, or enum value has been renamed or removed.
- No published member or parameter has changed its type or format.
- No constraint on a request has been tightened: a narrower range, a shorter maximum length, a value removed from an enum, or a member or parameter that is newly required.
- No request that succeeded before now fails, and none returns a different status code, media type, or problem type than it did.
- No default has changed, such as the page size or the sort order.
- No existing operation has gained an authentication requirement or a scope.
- No member that was always present in a response has become optional or nullable.
- No value has been added to an enum that clients receive, unless the documentation already told clients to expect values they don't recognize.

Judge these against what clients can observe. A change inside the server that leaves every request and response the same breaks nothing.

## Changes That Are Safe

These don't break a client that was written correctly:

- A new operation or a new path.
- A new optional member or parameter on a request.
- A new member in a response.
- A new media type offered beside the existing one.
- A new link relation.
- A loosened constraint on a request, such as a longer maximum length.

## Making a Change Additively

For anything clients already call, recommend the additive form of the change. The old form keeps working, the documentation marks it deprecated, and both stay. A new operation, member, or parameter has no clients yet, so it gets the correct design outright.

| Instead of | Recommend |
| --- | --- |
| Renaming a member or parameter | Add the new name beside the old one, and accept or return both |
| Replacing `offset` with a cursor | Accept `cursor` beside `offset`, and return `next_cursor` in every page |
| Replacing the error body | Serve `application/problem+json` to clients that ask for it with `Accept`, and keep the old body for the rest |
| Moving a path | Add the new path, and keep the old one working with the same responses |
| Changing a member's type | Add a new member with the new type, and keep the old member |
| Making an optional request member required | Keep it optional, and document the value the server assumes when it is absent |
| Removing a member or an operation | Mark it deprecated in the description with `deprecated: true`, and leave it in place |

## When a Versioning Scheme Exists

When the API already has a versioning scheme, a breaking change may be recommended for the next version, and the recommendation says which version it belongs in. The current version still gets the additive form.

Don't recommend that an API introduce a versioning scheme. That decision is outside a review.
