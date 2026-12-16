---
name: review-api-design
description: Use when asked to review, audit, grade, or critique the design of an HTTP API or a change to one: a new API, new or changed operations on a published API, or a pull request that touches an API, given an OpenAPI description, source code, or written documentation. Reviews only what is being changed, grades it by how serious the open findings are, and produces a report with the changes to make.
allowed-tools: Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/build_report.py" *)
---

# Review an API Design

A review reads the part of an API that someone is building or changing, judges it against the rules in this plugin's skills, and reports what to change, most serious first. The output is a graded report and an offer to make the changes. Don't edit anything while you review.

## Use a Subagent When You Have One

A review of a large OpenAPI description or a source tree can fill the conversation's context before the report is written. When the material is large, and you can delegate work to a subagent, run the review in one. Review a small change or a short description in place. Give it this skill, the material to review, and what you learned about the scope. Have it judge the rules and return the report data as JSON, as the report data reference describes it, and nothing else. You then build the report file from that data and write the summary yourself. The material stays out of this conversation, and the report script is run by the agent the person can grant permissions to. If you can't delegate, review in place and read the material in sections.

## Find Out What Is under Review

Before you judge any rule, settle these:

- Which operations are under review: all of them, or the new and changed ones.
- Whether the API is published, meaning clients outside the team already call it.

When the request or the material makes both plain, proceed. A pull request diff, "review the new export operation," and an API with nothing released yet all settle them. When either is unclear, ask before you review. People often hand over a description without saying which parts are new.

| Material | How to use it |
| --- | --- |
| An OpenAPI description | Read all of it. List every operation, and mark the ones under review. |
| Source code | Derive the API from the code: routes, methods, parameters, bodies, status codes, and headers. Say in the report that the API was inferred from code. |
| Written documentation, including a link to public docs or an internal document | Review what it states. What it leaves out is not judged. |
| A description and code together | Review the description, and compare the code with it. A disagreement is a finding under the two code rules in the rubric's OpenAPI section. |

If there is no description, code, or documentation that defines the operations, you have nothing to review. Say so, and ask for a file or a link. Don't invent an API to grade. The other skills in this plugin help someone who is starting a design.

## Review Only the Change

| What | Treatment |
| --- | --- |
| The change: new operations, and the parts of existing operations being changed | Judged against the rubric and graded |
| Problems already present in an operation the change touches | Offered as optional suggestions, apart from the findings, with no effect on the grade |
| Operations the change doesn't touch | Not graded and not mentioned |

- When someone adds one field to an existing operation, the field is under review. That operation's older problems, such as a verb in its path, become suggestions.
- Read the rest of the API as context: whether a new path collides with an existing one, whether a new schema repeats one already defined. Don't report on what you read there.
- A new operation follows the rubric even when the rest of the API doesn't. If the existing lists page with `offset`, the new list still pages with a cursor. Never recommend matching the existing API where it breaks a rule.
- When the person asks for a review of a whole API, everything is in scope. An API with nothing published is all new, so everything the person hands over is in scope unless they name a part.

## Judge the Rules

The rules are in [the rubric](references/rubric.md), grouped by the skill they come from and by level. For a published API, also apply [the compatibility reference](references/compatibility.md), which holds the rules for breaking changes.

Give every rule that could apply to the change one of these results:

| Result | Meaning |
| --- | --- |
| Open finding | Some part of the change doesn't follow the rule |
| Satisfied | Every part of the change the rule applies to follows it |
| Not applicable | The change has nothing the rule applies to, such as no list operation |
| Not judged | The material doesn't show it, such as how the server stores idempotency keys |

- Cite where you saw each finding: the operation, path, schema, or line.
- Report one finding for each rule the change breaks, however many places break it. Split a rule into two findings only when the places need different changes. Two different rules are always two findings, even when one change would fix both.
- When the material is silent, the result is not judged. Silence is never a finding and never satisfied.
- "The vendor media type is registered" is judged by looking the type up at https://www.iana.org/assignments/media-types/ when you can reach the web. It is not applicable to an unpublished API, and not judged when you can't look.
- The two rules about code and the description, in the rubric's last section, apply only when both code and a description are under review. Otherwise they are not applicable.
- To explain why a rule exists, load the skill named at the top of its rubric section, if it is installed. Get the reason from there.

## Levels

| Level | Meaning |
| --- | --- |
| Breaking | Breaks existing clients |
| Critical | Fails in use |
| Major | Hard to change later |
| Minor | Easy to fix |

A finding takes the level of its rule. Breaking comes only from the compatibility reference and only on a published API. Critical also covers a rule whose breach exposes internals or data to someone who shouldn't see them, such as a stack trace in an error body.

## Grade

| Grade | Open findings |
| --- | --- |
| A | None |
| B | Minor only |
| C | At least one Major, no Critical |
| D | At least one Critical |
| F | Any Breaking, or Critical findings in more than half of the areas in scope when at least three areas are in scope |

- The areas are the six rubric sections, plus Compatibility for a published API. Compatibility holds every Breaking finding.
- A rubric area is in scope when at least one of its rules applies to the change. A new operation always puts resource names and media types in scope.
- Compatibility is always in scope for a published API, with a grade of A when nothing breaks. It doesn't count toward the "more than half of the areas" test for F, because it can't hold a Critical finding.
- Grade each area in scope on the same scale from its own findings. Only Compatibility can be F. Show an area out of scope as not part of the change, never as a pass.
- An area gets a grade only when you could judge at least one of its rules. When every rule that applies is not judged, because the material is silent, show the area as not judged, with no grade. It doesn't count as an area in scope for the F test. Don't explain on the area what is missing; the Not Judged section at the end of the report holds that.
- State the grade with one sentence of plain meaning, built from the level descriptions: "C. Nothing fails in use, but one choice will be hard to change later."

## Deliberate Departures

When the person says a departure from a rule is deliberate, it still counts, one level lower: Critical counts as Major, and Major counts as Minor. Minor stays Minor, and Breaking is never lowered.

- Count it at the lower level in the overall grade, its area's grade, and the level counts.
- List it once under "Accepted Departures," with the rule's level and the level it counted at, and no recommendation.
- Don't ask whether anything is deliberate. Record what the person tells you. If they say so after the report, regrade and give them the report again.

## Recommend Only Additive Changes

- Anything clients already call must keep working. For a published operation, member, or parameter, give the additive form from the compatibility reference: accept `cursor` beside `offset`, serve the problem details body beside the old one.
- Anything new in the change has no clients yet, even on a published API. For a new operation, member, or parameter, recommend the correct design outright: page the new list with a cursor and no `offset`, and rename the new member.
- Recommend a breaking change to something published only when the API already has a versioning scheme, and say which version the change belongs in.
- On an unpublished API, recommend the correct design outright.
- Write an optional suggestion as an offer: "If you're open to it, ..." Name the practice, give its additive form, name the skill in this plugin that covers it, and stop. Make at most three suggestions, the most serious ones, and leave out any that has no additive form: a suggestion that would replace or remove something clients already use isn't a suggestion to make.

## Write the Report

| Output | When |
| --- | --- |
| An HTML report | Whenever you can write files and run the report script, and the person hasn't asked you not to |
| The full report as a Markdown file | When you can write a file but can't run the script |
| A short summary in the reply | Always |
| The full report in Markdown, in the reply | When you can't write files, or the person asked you not to |

[The report data reference](references/report-data.md) gives the data the report is built from, the limits that keep the report short, and the layout of the summary and of the Markdown report. Follow it exactly.

To build the HTML report, write the data as JSON to `api-design-review-data.json` in the working directory. Then run the report script from the working directory:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/build_report.py" api-design-review-data.json
```

The script names the report `api-design-review-<api-name>-<date>-<time>.html`, moves the data to a file named to match, and prints both paths. It also adds the time of the build to the data, so the report shows it beside the date. Every review gets its own pair of files, so an earlier review is never replaced, and two reviews from one day can be compared.

- The script is [`scripts/build_report.py`](scripts/build_report.py) in this skill's folder. If the path in the command wasn't filled in for you, put this skill's folder there.
- The data includes `design`, which lays out every operation under review as the material states it. The report shows it last, so that a reader who has only the report can see what the findings are about.
- It needs Python 3.8 or later. It checks the data, copies [the report template](assets/report-template.html), and puts the data in the copy. It reads and writes nothing else, and it uses no network.
- Don't open the template, copy it yourself, or write the HTML by hand. The template draws the page, and you supply only data.
- When the script reports a problem with the data, fix the JSON file and run it again.
- When you can't run it, because there is no shell, no Python, or the command is refused, write the Markdown file. Say in the reply that the HTML report needs the script, and give the command so the person can run it.

When the person gives you an earlier report, or one is in the conversation, add "Since the Last Review": the grade then and now, the findings closed, and the findings still open.

## Voice

Write to the developer as a colleague who wants the API to be good.

- Explain why a rule exists, in a sentence or two, and show the corrected design.
- Keep the finding firm. Don't soften a grade, don't praise the design to offset a finding, and don't open or close with praise.
- State a rule as the rubric states it. Don't describe the rules as one set of conventions among several, and don't send the person to another style guide.
- A fact about cost is welcome: that an unpublished API can change freely, or that a published rename would break clients. Say it once, after the list of what to change first. Keep it out of the sentence that gives the grade and out of the grade's meaning, where it reads as an excuse for the grade.

## Offer to Make the Changes

When the report has findings, end by asking whether to make the changes under them. When it has optional suggestions, offer those separately. Make the changes when the person says yes. With a grade of A and no suggestions, there is nothing to offer.
