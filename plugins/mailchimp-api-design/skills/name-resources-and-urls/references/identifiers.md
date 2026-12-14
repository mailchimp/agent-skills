# Identifiers

This reference covers the form of the identifiers that appear in paths and bodies, and who generates them.

## Form

An identifier is an opaque string. Clients MUST NOT infer anything from its format, and the documentation says so, which leaves the API free to change how identifiers are generated.

Identifiers MUST NOT be sequential integers. A sequence reveals how many records exist and lets a caller walk through them. Time-ordered forms are fine, because their order doesn't expose a count:

| Form | Notes |
| --- | --- |
| UUID version 4 | Random |
| UUID version 7 | Time-ordered, which keeps database indexes compact |
| ULID | Time-ordered, and shorter in text than a UUID |
| Snowflake ID | Time-ordered, with the generating machine encoded in the value |

## Who Generates Them

The API generates the identifiers for the resources it creates. There are three cases where it MAY accept one from the client:

- **Records that originate in another system.** A store that syncs its products already holds an ID for each one and needs to retrieve the record by that ID. Accept the other system's identifier, treat it as opaque, validate its form, and reject a duplicate with `409`.
- **An agreed form.** When both sides generate the same kind of identifier, such as a UUID, the API may accept one from the client after validating the form and checking for a duplicate.
- **An agreed algorithm.** When both sides can derive the identifier from data they share, neither needs a lookup. The Mailchimp Marketing API addresses a contact by the MD5 hash of the lowercase email address, so a client can reach a contact it has never fetched.

Don't accept an identifier from outside when its form depends on the machine that generates it, as a Snowflake ID does. The exception is an identifier that is meaningful only to the other system, such as its order number, which the API stores and treats as opaque.
