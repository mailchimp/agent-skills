---
name: review-api-design
description: Use when asked to review, audit, grade, or critique the design of an HTTP API, given its OpenAPI description, its source code, or a written design. Produces a report that grades the API in each area this plugin's skills cover (error responses, resource and URL naming, pagination, media types, idempotency, and the OpenAPI description itself) and recommends the changes that would raise each grade.
---

# Review an API Design

A review reads an API as its clients will meet it and reports where it departs from the rules in this plugin's skills. The output is a graded report with a recommendation for each finding. Review only. Don't change the API unless the person asks for that afterward.

## Use a Subagent When You Have One

A review reads a whole OpenAPI description or a source tree, which can fill the conversation's context before the report is written. If you can delegate work to a subagent, run the review in one. Give it this skill, the material to review, and the instruction to return only the report. If you can't delegate, review in place and read the material in sections.

## Establish What You Are Reviewing

| Given | Do this first |
| --- | --- |
| An OpenAPI description | Read all of it. List every operation, with its method, path, and `operationId`. |
| Source code | Derive the API from the code: the routes, the methods, the parameters, the request and response bodies, the status codes, and the headers. Then review what you derived. Say in the report that the API was inferred from code, and name anything you couldn't determine. |
| A written design | Review what the document states. List what it leaves out as open questions, and don't grade those rules. |

When both an OpenAPI description and source code are available, review the description, and report any place where the code disagrees with it.

## Apply the Rubric

The rules are in [the rubric](references/rubric.md), one section for each area. Judge every rule in every section, and give each one of these results:

| Result | Meaning |
| --- | --- |
| Met | Every part of the API that the rule applies to follows it |
| Partly met | Some parts follow it and some don't |
| Not met | No part follows it, or the one place it applies doesn't |
| Not applicable | The API has nothing the rule applies to, such as no list endpoints |
| Can't tell | The material doesn't show it, such as how a server stores idempotency keys |

- Cite evidence for every result other than "Not applicable": the operation, path, schema, or line where you saw it.
- For a rule that fails in many places, name up to three and give the count of the rest.
- Don't mark a rule as met because nothing contradicts it. If the material is silent, the result is "Can't tell."
- When a rule's meaning is unclear, load the skill named at the top of its rubric section, if it is installed. The skill explains the rule and the reason for it.

## Grade Each Area

Score an area from the rules that have a result of met, partly met, or not met. A met rule counts 1, a partly met rule counts one half, and a rule that isn't met counts 0. Rules that are not applicable, or that you can't tell, don't count either way.

| Share of the score | Grade |
| --- | --- |
| 90% or more | A |
| 75% to 89% | B |
| 60% to 74% | C |
| 40% to 59% | D |
| Under 40% | F |

An area where no rule applies has no grade; report it as not applicable. The overall grade is the same calculation over every rule in every area.

Give the numbers with each grade, such as "B (7.5 of 9)," so that the person can see what a grade rests on.

## Write the Report

Use this structure:

```markdown
# API Design Review: <name of the API>

Reviewed from: <OpenAPI description | source code | written design>
Overall grade: <grade> (<score> of <rules counted>)

| Area | Grade | Rules met | Partly met | Not met | Not counted |
| --- | --- | --- | --- | --- | --- |
| Error responses | ... | ... | ... | ... | ... |

## Changes That Would Raise the Grade Most

1. <The change, the area it affects, and the rules it would satisfy>

## Findings

### <Area>: <grade>

| Rule | Result | Where | Recommendation |
| --- | --- | --- | --- |

## Not Reviewed

<Rules that couldn't be judged from the material, and what would be needed to judge them>
```

- Order "Changes That Would Raise the Grade Most" by how many rules each change satisfies, and list no more than five. One change often clears several findings, such as moving every error to one shared problem details response.
- Write each recommendation as the change to make, with the corrected path, member, header, or schema where you can show it.
- Quote a rule as the rubric states it, and state each result plainly.
- Don't soften a grade. Don't add a sentence that makes a low grade sound better than it is, such as "the fixes are cheap" or "this is a good start," and don't open or close the report with praise. The grade and the findings are the assessment.
- Don't defer to other standards. Don't describe the rules as one set of conventions among several, and don't tell the person to follow a different style guide where it disagrees. The review is against this rubric, and the report says what the rubric requires.
- Say what each change costs the API's clients, and say it in "Changes That Would Raise the Grade Most," not beside the grade. When the API is already published, a rename or a removal breaks clients, so recommend adding the corrected form beside the old one. When it isn't published yet, say that the changes break nobody. Either statement is a fact about the recommendation, not a comment on the grade.
