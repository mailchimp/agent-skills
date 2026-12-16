# Report Data

A review produces one set of data and presents it as an HTML file, a short summary in the reply, and a full Markdown report when there is no HTML file. Work out the data once, then write each form from it so they agree.

## The HTML Report

The HTML report is [the report template](../assets/report-template.html) with the review's data in its data block. The template holds the layout, the styles, the Prism syntax highlighter, and the script that draws the page. [The report script](../scripts/build_report.py) fills it in.

1. Write the data as JSON to `api-design-review-data.json` in the working directory.
2. Run the report script with the command the skill gives. It checks that the file is a JSON object with every required field. It then writes the report beside the data file and renames the data file to match:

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
| `departures` | array | No | Accepted departures: `text`, `rule_level`, and `counted_as` |
| `suggestions` | array | No | Optional suggestions for operations the change touches: `text` |
| `not_judged` | array | No | Rules the material couldn't settle: `rule` and `needs` |
| `previous` | object | No | The earlier review: `date`, `grade`, and arrays `closed` and `open` of `text` and `level` |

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
```

Write each finding as the short block shown: the rule, its level, where, and the change. Don't put findings in a table, and don't add explanation to them. In the real report, show each example in a fenced code block with its language; the indented block above stands in for one.
