---
description: Write in American English and follow MLA style for capitalization (headings included), punctuation, numbers, titles, and words used as words
alwaysApply: true
---

# American English and MLA Style

Write in American English and follow the conventions of the *MLA Handbook* for capitalization, punctuation, numbers, and titles. This applies to all prose in the repository: skills and their references, READMEs, comments, commit messages, pull request descriptions, and replies.

Code, commands, file paths, identifiers, API fields, and other literal values keep their exact form in code formatting. MLA style governs the prose around them.

## Spelling

Use American spelling, with *Merriam-Webster* (https://www.merriam-webster.com/) as the reference: *behavior*, *color*, *catalog*, *center*, *license* (noun and verb), *canceled*, *analyze*, *organization*. Keep the original spelling in quotations, proper names, and external identifiers.

## Capitalization

Capitalize headings like the titles of works, as MLA directs for headings and subheadings (https://style.mla.org/styling-headings-and-subheadings/):

- Capitalize the first and last words and all principal words: nouns, pronouns, verbs, adjectives, adverbs, and subordinating conjunctions such as *because*, *if*, and *when*.
- Capitalize each part of a hyphenated compound: *Self-Hosted Servers*.
- Lowercase articles, prepositions, coordinating conjunctions, and the *to* in an infinitive when they fall in the middle of a heading.
- Capitalize the first word after a colon.

| Heading | Why |
| --- | --- |
| Before You Open a Pull Request | *a* is an article |
| Setting Up OAuth for a Web App | *Up* belongs to the verb; *for* is a preposition |
| Agents without Skills Support | *without* is a preposition |
| Comments Are Brief | *Are* is a verb |

Keep headings short and consistent. Don't write a heading in all capitals, and don't number headings. Don't give a heading level only one instance within a section, and put text under every heading.

## Punctuation

- Use the serial comma: *skills, docs, and comments*.
- Put commas and periods inside closing quotation marks. Put colons and semicolons outside. Put a question mark or exclamation point inside only when it belongs to the quoted text.
- Use double quotation marks, and single quotation marks for a quotation inside a quotation.
- Punctuation that follows a code span goes outside it, because it isn't part of the literal value: set `status` to `pending`, not `subscribed`.

## Words, Titles, and Abbreviations

- Italicize a word or phrase discussed as a word: replace *whitelist* with *allow list*.
- Italicize the titles of self-contained works, such as books, websites, and journals: the *MLA Handbook*. Put the titles of parts of a work, such as articles, chapters, and individual web pages, in quotation marks: "Styling Headings and Subheadings."
- Spell out an abbreviation that isn't widely known the first time you use it, followed by the abbreviation in parentheses. Commonly known abbreviations, such as API, HTTP, and OAuth, need no expansion.

## Numbers

- Spell out numbers that can be written in one or two words (*two*, *twenty-five*, *one hundred*), and use numerals for the rest (*125*).
- Use numerals for technical values: limits, sizes, versions, status codes, counts that sit next to units or symbols, and anything a reader may compare (*64 characters*, *HTTP 429*, *Python 3.10*, *1,024 characters*).
- Don't start a sentence with a numeral. Rewrite the sentence or spell out the number.
- Write dates one way throughout a document. MLA prefers day, month, year: *9 December 2026*. Use ISO 8601 (`2026-12-09`) in code, file names, and frontmatter.
