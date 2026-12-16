# Report Data

A review produces one set of data and presents it as an HTML file, a short summary in the reply, and a full Markdown report when there is no HTML file. Work out the data once, then write each form from it so they agree.

## The HTML Report

The HTML report is [the report template](../assets/report-template.html) with the review's data in its data block. The template holds the layout, the styles, the Prism syntax highlighter, and the script that draws the page. [The report script](../scripts/build_report.py) fills it in.

1. Write the data as JSON to `api-design-review-data.json` in the working directory.
2. Run the report script with the command the skill gives. It checks that the file is a JSON object with every required field, and adds the local time of the build as `time`. It then writes the report beside the data file and moves the data to a file named to match:

   | File | Name |
   | --- | --- |
   | The report | `api-design-review-<api-name>-<date>-<time>.html` |
   | The data it was built from | `api-design-review-<api-name>-<date>-<time>.json` |

   `<api-name>` is the `api` field in lowercase with hyphens, and the date and time are local, as `YYYY-MM-DD-HHMMSS`. The script prints both paths.
3. Give the person the HTML file's path as the script printed it. Don't commit either file, and don't delete the files from earlier reviews.

A regrade is a new review: write the data again and run the script again. The earlier pair of files stays, and its JSON file holds what "Since the Last Review" needs.

Write the JSON plainly. The script writes every `<` in it as `\u003c`, so that a finding that quotes markup can't end the data block early.

If you can write files but can't run the script, don't rebuild the template by hand. Write the full Markdown report, laid out as below, to `api-design-review-<api-name>-<date>.md`, where `<api-name>` is the API's name in lowercase with hyphens and the date is written as `YYYY-MM-DD`. If that file exists, add `-2`, or the next free number, before the extension.

## Fields

| Field | Type | Required | Holds |
| --- | --- | --- | --- |
| `api` | string | Yes | The API's name |
| `reviewed` | string | Yes | What was reviewed, such as "1 new operation and 1 changed operation on a published API" |
| `source` | string | Yes | The material, such as "OpenAPI description, pull request #482" or "Inferred from source code" |
| `date` | string | Yes | The date of the review, as day, month, year |
| `grade` | string | Yes | `A`, `B`, `C`, `D`, or `F` |
| `meaning` | string | Yes | One sentence saying what the grade means |
| `counts` | object | Yes | The number of open findings at each level, under `breaking`, `critical`, `major`, and `minor` |
| `areas` | array | Yes | One object for every area, whether or not the change reaches it: `name`, `grade`, and `note` |
| `changes` | array | Yes | What to change first: `title`, `level`, `why`, and optional `examples`. A change that covers findings at several levels takes the most serious. |
| `findings` | array | Yes | Every open finding: `area`, `rule`, `level`, `where`, and `change` |
| `design` | object | Yes | The design that was reviewed: `overview` and `operations`. See [The Reviewed Design](#the-reviewed-design). |
| `departures` | array | No | Accepted departures: `text`, `rule_level`, and `counted_as` |
| `suggestions` | array | No | Optional suggestions for operations the change touches: `text` |
| `not_judged` | array | No | Rules the material couldn't settle: `rule` and `needs` |
| `previous` | object | No | The earlier review: `date`, `grade`, and arrays `closed` and `open` of `text` and `level` |
| `time` | string | No | The local time of the build, such as `14:23 EST`. The report script writes it; leave it out. |

- An area's `name` is one of the values in the table below, written exactly. A finding's `area` uses the same value. List `Compatibility` first, and only for a published API. Set `grade` to `null` for an area the change doesn't reach, with the note `Not part of this change`, and for an area where no rule could be judged, with the note `Not judged`.
- A `level` is `Breaking`, `Critical`, `Major`, or `Minor`.
- An example has `code` and a `language` of `json`, `yaml`, or `http`. Leave `language` out for anything else.
- Backticks in any string mark inline code. Nothing else in a string is interpreted, so don't write Markdown or HTML in a value.
- Leave an optional field out when it has nothing to show. Its section then doesn't appear.

| Area `name` | Rules it covers |
| --- | --- |
| `Compatibility` | The compatibility reference |
| `Error responses` | The rubric section from `design-error-responses` |
| `Resource names` | The rubric section from `name-resources-and-urls` |
| `Pagination` | The rubric section from `design-pagination` |
| `Media types` | The rubric section from `choose-media-types` |
| `Idempotency` | The rubric section from `make-requests-idempotent` |
| `OpenAPI description` | The rubric section from `author-openapi-descriptions` |

The example below shows four of the areas to stay short. A real report lists all of them.

```json
{
  "api": "Rental API",
  "reviewed": "1 new operation on a published API",
  "source": "OpenAPI description, pull request #482",
  "date": "15 December 2026",
  "grade": "C",
  "meaning": "Nothing fails in use, but one choice will be hard to change later.",
  "counts": { "breaking": 0, "critical": 0, "major": 1, "minor": 1 },
  "areas": [
    { "name": "Compatibility", "grade": "A", "note": "No breaking changes" },
    { "name": "Pagination", "grade": "C", "note": "1 Major" },
    { "name": "Resource names", "grade": "B", "note": "1 Minor, accepted" },
    { "name": "Idempotency", "grade": null, "note": "Not part of this change" }
  ],
  "changes": [
    {
      "title": "Page `GET /exports` with an opaque cursor",
      "level": "Major",
      "why": "An offset counts rows from the start, so a page skips or repeats items when rows change between requests. Once clients depend on `offset`, you have to support it for good.",
      "examples": [
        { "language": "http", "code": "GET /exports?count=50&cursor=b3BhcXVl HTTP/1.1" }
      ]
    }
  ],
  "findings": [
    {
      "area": "Pagination",
      "rule": "The endpoint pages with an opaque cursor.",
      "level": "Major",
      "where": "`GET /exports`, parameters `offset` and `count`",
      "change": "Replace `offset` with `cursor`, and return `next_cursor` with a `next` link."
    }
  ],
  "departures": [
    { "text": "`Export.id` is a sequential integer.", "rule_level": "Major", "counted_as": "Minor" }
  ],
  "design": {
    "overview": "Adds a list of an account's exports to the Rental API. Nothing else changes.",
    "operations": [
      {
        "method": "GET",
        "path": "/exports",
        "status": "New",
        "summary": "Lists an account's exports",
        "parameters": [
          { "name": "offset", "in": "query", "type": "integer", "required": false, "note": "Number of exports to skip. Defaults to `0`." },
          { "name": "count", "in": "query", "type": "integer", "required": false, "note": "Page size, from 1 to 100. Defaults to `50`." }
        ],
        "responses": [
          { "status": "200", "media_type": "application/vnd.rental.v1+json", "note": "An object with `exports`, an array of `Export`, and `total_items`" },
          { "status": "400", "media_type": "application/problem+json", "note": "A parameter is out of range" }
        ],
        "examples": [
          { "language": "http", "code": "GET /exports?offset=100&count=50 HTTP/1.1" }
        ]
      }
    ]
  },
  "suggestions": [
    { "text": "`GET /rentals/{rental_id}` returns its errors as plain JSON. If you're open to it, you could also serve `application/problem+json` to clients that ask for it." }
  ],
  "not_judged": [
    { "rule": "The sort order is documented.", "needs": "The description of `listExports`" }
  ],
  "previous": {
    "date": "12 December 2026",
    "grade": "D",
    "closed": [ { "text": "Errors returned with a `200` status", "level": "Critical" } ],
    "open": [ { "text": "Offset paging on `GET /exports`", "level": "Major" } ]
  }
}
```

## The Reviewed Design

`design` lays out what was reviewed, so that someone who reads only the report can tell what the findings are about. The HTML report shows it last, under "Design under Review," with each operation closed until the reader opens it.

| Field | Type | Required | Holds |
| --- | --- | --- | --- |
| `overview` | string | Yes | What the change does as a whole, in one or two sentences |
| `operations` | array | Yes | One object for every operation under review, in the order the material gives them |

Each operation has these fields:

| Field | Type | Required | Holds |
| --- | --- | --- | --- |
| `method` | string | Yes | The HTTP method |
| `path` | string | Yes | The path, with its parameters in braces |
| `status` | string | Yes | `New`, or `Changed` for an existing operation the change touches |
| `summary` | string | Yes | What the operation does, in a few words |
| `changes` | array | For `Changed` | Strings, one for each thing the change adds, alters, or removes |
| `parameters` | array | No | Path, query, and header parameters: `name`, `in`, `type`, `required`, and `note` |
| `request` | object | No | The request body: `media_type`, `note`, and `members`, an array of `name`, `type`, `required`, and `note` |
| `responses` | array | No | One object for each response: `status`, `media_type`, and `note` |
| `examples` | array | No | Examples from the material, each with `code` and `language` |

- Describe the design as the material states it, before any recommended change. Don't mention findings, levels, or grades here.
- List only the operations under review. An operation the change doesn't touch stays out.
- For a new operation, give every parameter, the request body's members, and every response. For a changed operation, `changes` holds what is different, and the other fields describe the operation as it stands after the change. When a changed operation is large, give the parameters and members the change touches and say in a `note` how many others are unchanged.
- `required` is `true` or `false`. A `note` is one short phrase: a default, a limit, or what the value means. Name a schema in backticks where the material names one.
- Leave out a field the material doesn't state. Don't fill one in by guessing.
- Keep it short. Give at most one example for an operation, and none when the tables already show the shape.

## Writing the Values

Keep the report short enough to read in one sitting.

- `meaning` is one sentence built from the level descriptions: what is absent, then the worst thing that is present. It says nothing about what the changes cost or whether the API is published. "Nothing fails in use, but two choices will be hard to change later."
- `changes` is ordered by level, most serious first. It lists every Breaking and Critical finding, and holds no more than five items unless the Breaking and Critical findings alone come to more. One change may cover several findings.
- `why` says why the rule exists, in at most two sentences. This is the only place a rule's reason appears, so say it once here and not again under `findings`.
- Give an example in `changes` when the corrected request, response, or schema shows the fix faster than a sentence does.
- A rule that fails in many places is one finding. Its `where` names up to three places and gives the count of the rest: "`Export.status`, `Export.format`, and 2 more."
- `rule` quotes the rule as the rubric states it.
- `change` is the change to make, with the corrected path, member, header, or schema named.
- `suggestions` holds at most three entries. Each entry reads as an offer, names the practice, gives its additive form, and names the skill in this plugin that covers it. It never affects a grade or a count.
- A departure counts at its `counted_as` level in `counts`, in its area's grade, and in the overall grade, and it doesn't appear in `findings`.

## Summary in the Reply

Every review ends with this summary in the reply. When an HTML file was written, the summary is the whole reply. Close with the offer only when there is something to change: leave it out for a grade of A with no suggestions, and mention the suggestions only when the report has some. Keep the summary to the parts shown below. Don't list the areas that weren't judged or what each would need; the report's Not Judged section holds that.

```markdown
**API Design Review: Rental API**

Reviewed 1 new operation on a published API, from the OpenAPI description in pull request #482.

**Grade: C.** Nothing fails in use, but one choice will be hard to change later.

| Level | Open findings |
| --- | --- |
| Breaking: breaks existing clients | 0 |
| Critical: fails in use | 0 |
| Major: hard to change later | 1 |
| Minor: easy to fix | 1 |

What to change first:

1. Page `GET /exports` with an opaque cursor (Major).

The full report is in `api-design-review-rental-api-2026-12-15-142307.html`.

Would you like me to make the changes under Findings? I can also take on the optional suggestions, separately.
```

## Full Markdown Report

When no HTML file is written, the full report is Markdown. Put it in a file when you can write one, and name that file in the summary where the HTML file would go. Otherwise put it in the reply, after the first four parts of the summary and before the closing offer. It has the same sections as the HTML report, in the same order. Leave out a section that has nothing in it.

```markdown
## Grade by Area

| Area | Grade | Open findings |
| --- | --- | --- |
| Compatibility | A | No breaking changes |
| Pagination | C | 1 Major |
| Resource names | B | 1 Minor, accepted |
| Idempotency | | Not part of this change |

## What to Change First

### 1. Page `GET /exports` with an opaque cursor (Major)

An offset counts rows from the start, so a page skips or repeats items when rows change between requests. Once clients depend on `offset`, you have to support it for good.

    GET /exports?count=50&cursor=b3BhcXVl HTTP/1.1

## Findings

### Pagination: C

**The endpoint pages with an opaque cursor.** (Major)
Where: `GET /exports`, parameters `offset` and `count`
Change: Replace `offset` with `cursor`, and return `next_cursor` with a `next` link.

## Accepted Departures

- `Export.id` is a sequential integer. The rule is Major; it counts as Minor because the team chose this deliberately.

## Suggestions for the Operations You Touched

These were already there before your change. They don't affect the grade.

- `GET /rentals/{rental_id}` returns its errors as plain JSON. If you're open to it, you could also serve `application/problem+json` to clients that ask for it.

## Not Judged

- The sort order is documented. Needed: the description of `listExports`.

## Since the Last Review

The grade was D on 12 December 2026 and is C now.

- Closed: errors returned with a `200` status (Critical).
- Still open: offset paging on `GET /exports` (Major).

## Design under Review

Adds a list of an account's exports to the Rental API. Nothing else changes.

### `GET /exports` (New)

Lists an account's exports.

| Parameter | In | Type | Required | Notes |
| --- | --- | --- | --- | --- |
| `offset` | query | integer | No | Number of exports to skip. Defaults to `0`. |
| `count` | query | integer | No | Page size, from 1 to 100. Defaults to `50`. |

| Response | Media type | Notes |
| --- | --- | --- |
| `200` | `application/vnd.rental.v1+json` | An object with `exports`, an array of `Export`, and `total_items` |
| `400` | `application/problem+json` | A parameter is out of range |
```

Write each finding as the short block shown: the rule, its level, where, and the change. Don't put findings in a table, and don't add explanation to them. Under "Design under Review," give each operation a heading, with a "Changes" list first for a changed operation, then a table for each of the parameters, the request body's members, and the responses that it has. Begin the Markdown report with a line that gives the date and the local time of the review. In the real report, show each example in a fenced code block with its language; the indented block above stands in for one.
