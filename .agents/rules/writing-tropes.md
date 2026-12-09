---
description: Avoid the habits of machine-generated prose (preamble, recaps, counting, not-X-but-Y framing, em-dash drama, filler words, inflated stakes) in skills, docs, comments, commit messages, and replies
alwaysApply: true
---

# Avoid AI Writing Tropes

Generated prose drifts toward a recognizable set of habits. They waste the reader's attention, and in a skill they waste the context window of every agent that loads it. Check what you write against this list before you hand it over: skills and their references, READMEs, comments, commit messages, pull request descriptions, and replies.

Accuracy, safety, and required steps come first. If following a rule here would make the output wrong or skip something the task needs, break the rule and say which one in a single line.

## Replies and Summaries

- Start with the answer, the result, or the change. Don't announce what you're about to do, and don't restate the question.
- Stop when the answer is complete. Don't recap it or tie it back to the request.
- Give reasoning only when asked. Keep your planning and deliberation out of the output.
- Match the length and detail of the answer to the question. Offer to go deeper instead of going deeper unasked.
- Ask before investigating or changing something outside the task.
- When something you wrote is wrong, remove or replace it. Don't append a correction after it.
- Don't turn documentation into a changelog or a diary of what you did.
- Be direct. Don't soften an answer to manage the reader's feelings.

## Structure

- Make the point, then give the evidence. Don't build up supporting detail before the claim or question it supports.
- Don't announce the shape of what follows: "Two constraints shape the design."
- Don't count items before listing them, or count things in prose, as in *for three reasons*.
- Don't defend an uncontroversial point against an objection nobody raised.
- Don't summarize each section, and don't close with *In conclusion*, *To sum up*, or a restatement.
- Make each argument once, with the best example. Don't restate it in new words later, and don't repeat a paragraph.
- Don't ask a rhetorical question and answer it: "The result? Downtime."
- Don't set up a reveal with *Here's the thing*, *Here's the catch*, or *Here's what most people miss*.
- Don't disguise a list as paragraphs that open *The first* and *The second*. Write the list.
- Don't start several sentences in a row the same way.

## Sentences

- Don't frame points as *it's not X, it's Y*, *not because X but because Y*, or *X doesn't just Y, it Z*. Don't negate two things before revealing a third: "Not a bug. Not a feature. A design flaw."
- Don't use em dashes for drama, asides, or pivots. Use a comma, parentheses, a colon, or a new sentence.
- Don't use one-line fragments as paragraphs for emphasis.
- Don't group things in threes by habit. One triplet in a piece is plenty.
- Don't end a sentence with a short trailing tail after a comma, or stack clause after clause at the end. Land the point and stop.
- Don't add an *-ing* clause to claim significance, such as *highlighting its importance* or *reflecting broader trends*.
- Don't raise a problem only to dismiss it with *Despite these challenges*.
- Use *is* and *are*. Don't substitute *serves as*, *stands as*, *marks*, or *represents*.
- Use *from X to Y* only for a real scale with a middle.

## Word Choice and Tone

- Pick one noun for a thing and keep it. A dashboard stays a dashboard, not an interface, then a portal.
- Don't reuse an earlier phrase of your own as a callback.
- Don't coin labels, such as *the supervision paradox* or *the context trap*, and use them as if they were established terms.
- Don't reach for similes, metaphors, or *Think of it as* analogies unless asked. Don't turn a word from the request into a metaphor.
- Don't write lines designed to sound quotable when they carry no information.
- Don't inflate the stakes. An API pagination change isn't a turning point for the industry.
- Don't sell. Describe what something does without promotional language.
- Don't attribute claims to unnamed experts, reports, or *many developers*. Name the source or drop the claim.
- Don't borrow consensus with *famously*, *a classic*, *notoriously*, or *as we all know*.
- Don't open with *Imagine a world where*, or list famous companies to build authority.
- Don't perform self-awareness or admit a bias for effect.
- Don't switch to *we* in a document someone else wrote. Keep the author's voice.
- Cut significance adverbs: *quietly*, *deeply*, *fundamentally*, *remarkably*, *arguably*.
- Cut filler transitions: *It's worth noting*, *It bears mentioning*, *Importantly*, *Interestingly*, *Notably*.
- Cut the teaching voice: *Let's break this down*, *Let's dive in*, *Let's explore*.
- Replace these words with plain ones: *delve*, *certainly*, *utilize*, *leverage* (as a verb), *streamline*, *harness*.
- Don't use ornate nouns as decoration where a plain word says the same thing: *tapestry*, *landscape*, *paradigm*, *synergy*. Ordinary software terms such as *framework*, *ecosystem*, *robust*, and *gated* are fine; don't write around them.
- Don't build headings on *What*, *Why*, *Where*, or *How*.
- Don't describe the real cause of something as the place it *actually lives*.
- Type straight quotes and `->`. Don't use smart quotes or Unicode arrows.

Adapted from Ossama Chaib's "[AI Writing Tropes](https://gist.github.com/ossa-ma/dae6f9571534f3fbd1266a384be00e11)."
