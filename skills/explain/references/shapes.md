# Shapes

The body sections for each of the four shapes, and the frame they share. Open this
after choosing the shape and read all of it once, with the Read tool rather than in
slices through the shell: the frame, your shape and the last section all apply.

**Contents:** [The frame](#the-frame-every-shape) · [Brief](#brief) ·
[Project overview](#project-overview) · [Domain overview](#domain-overview) ·
[Tutorial](#tutorial) · [When the answer does not go first](#when-the-answer-does-not-go-first)

## The frame (every shape)

```markdown
# <Title>

**In one line:** <30 words at most>

## In one minute
<240 words at most. Complete on its own: a reader who stops here still has the point.>

## <Body sections of the shape>

## Coverage                  <!-- briefs and overviews only -->
Read: … · Skimmed: … · Not opened: … · Not in the sources: …

## Sources                   <!-- as Coverage; always last -->
[1] path/to/file.md:68 "exact words from that line"
[2] src/app/routes.py:22 `raise HTTPException(status_code=501)`
```

- **Title.** For a brief, the answer itself ("Wait until Tuesday"). For the other shapes,
  the thing being explained.
- **One line.** Always present. It carries the answer, or in the cases at the end of
  this file, the conflict or the question.
- **Markers.** `[1]` after the fact it supports, two together as `[1][2]`. In the two
  top layers every sentence that brings in a figure or a date has one (a figure already
  marked above may recur without it); below them, at least every status, definition
  and trap. A number you counted, estimated or saw in
  your own run carries `(my count)`, `(my estimate)` or `(my run)` instead: no source
  line shows it, so none is cited. A tutorial has no Sources, so it has no markers.
- **Source entries.** One line each: the path from the folder you were given, the line
  number as the Read tool shows it, then at least 12 characters copied from that line
  exactly (all of it when the line is shorter, such as `make dev`), in double quotes or
  (for code) in backticks. Cite one line; when a fact runs over several, cite the first.
  List only entries the text cites, one per number.
- **Sources that are not files.** A web page, a PDF or pasted text is first saved as
  text (Safety in SKILL.md) and cited by line like any file. Only what the user said in
  the conversation is listed without a line, as `[4] user "their words"`, and the
  checker reports it as unchecked.
- **Coverage.** Name what you read in full, what you only skimmed, what you never
  opened, and what the reader will want that the sources do not contain.
- **The 30 and 240 word limits** are defaults that keep the top readable in a minute.
  When they bind, keep in this order: the answer, the caveat, a contested definition,
  the parts. When the reader has under two minutes, the one-minute layer gets half.
- **A word budget** covers everything above `## Sources`, headings and Coverage included.
  Write a tenth under it; when the checker says to cut, it lists the words per section.

## Brief

A document someone decides or acts from: a decision memo, a status update, a handover,
an incident summary, a report.

- **One line:** the recommendation, status or ask — yours, after testing the source's
  own conclusion against its evidence. Say so when you differ from it.
- **One minute:** the answer; the two to four reasons; the caveat that could reverse it,
  with both numbers side by side; what happens next and by when.
- `## Why` — the reasons, each a full sentence that supports the one-line answer on its
  own. Same kind of statement at the same level, ordered by weight, each followed by
  its evidence and marker.
- `## What would change this` — the conditions under which the answer flips, and what
  is unverified.
- `## Options` — only when a choice is being asked: option, what it costs, what it risks.
- `## Next` — who does what by when.

Rules: one summary per level (never a TL;DR, a summary and a conclusion that restate
each other); one value per figure wherever it appears, and where the source gives two
values for one quantity, show both together and say which the counts support; in a long
document restate the answer in one closing line; give how likely and how sure in
separate sentences.

Variants:

- A **status update** leads with the state and the decision needed, then what is live,
  what is not, and known issues, grouped by what the reader experiences.
- A **handover** leads with the path that gets the thing running, then the map, then debt.
- A **research synthesis** (several reports or model answers on one question) groups
  findings by question, never by source. Sources that repeat one origin count once, and
  a claim whose only backer gains from it is marked as that. Disagreements go side by
  side, and the weakest evidence the answer rests on is named.
- A **decision log** from a meeting or a thread lists each decision with who made it and
  the line that shows it, marks any that a later line reversed, then what was left open.

## Project overview

A repository or system, for someone who has to work in it.

- **One minute:** what it is and for whom; the one command that starts it; the parts,
  each named once with its job (or the groups they fall into, when there are more than
  about seven); the file to read first.
- `## Run it` — the exact commands, taken from what executes (Makefile targets, package
  scripts, compose files, CI steps), never from prose. Run them in a scratch copy when
  the Safety rules in SKILL.md allow it, and mark what you saw `(my run)`; say so when
  you did not run them. End with the check that proves it is up.
- `## The map` — part, job, entry file, how it runs. Then one request or one record
  traced end to end.
- `## Where the docs are wrong` — what a document claims, what the code does, source.
  Leave the section out only when you looked and found none.
- `## Real, stubbed, planned` — status of each feature a reader would assume exists.
- `## Read next` — three files, one reason each.

## Domain overview

A subject area, a team's working knowledge or a folder of documents, for a newcomer.

- **One minute:** the question this page answers; the one term or fact that unlocks the
  rest; how the pieces relate; the trap most likely to bite in week one.
- `## The pieces` — entities, roles and how they relate, each named once. A small
  text diagram when the relation is a flow.
- `## Terms` — one definition per term. Where sources define a term differently, give
  both side by side with who uses which. Never pick one silently.
- `## Numbers` — metric, how it is counted, source, status: live, derived, sampled or
  illustrative.
- `## Traps` — what goes wrong and the check that avoids it.
- `## Start here` — reading order with a reason per item. Link only to files that exist;
  when a source points at one that does not, say so.

Keep the page to the map. Lookups (the full glossary, the full metric list) stay flat
and one hop away rather than nested inside it.

## Tutorial

A lesson: the learner does things and sees them work. Not a reference and not a tour
of every option. It has no Sources or Coverage section; its proof is that it runs.

- **One minute:** where the learner ends up, what they need (system, tool versions,
  accounts), how long it takes, and any caveat about the material (a stale README, a
  step that could not be run).
- `## Before you start` — the three to seven names they will meet, one line each.
- `### Step N: <what you do>` — one action, its command alone in a code block the
  learner can copy, then `You should see:` and what really came back. At most one
  sentence of why. One idea per step.
- `## Check yourself` — two to four questions answered from memory, answers at the end.
- `## Where next` — the reference and how-to material this lesson left out.

Rules:

- One path, no alternatives. Take commands from the code, not from a README.
- **No undeclared failure.** Every command gives what the page says it gives. A command
  that fails on purpose is allowed when the failure is the lesson (the failing test
  before the fix, the mistake everyone makes): say it will fail and show the real
  message. Any other error a first-timer may hit goes in an `If you see …` note.
- Run every command in order in a scratch copy before writing the outputs (the Safety
  rules in SKILL.md decide whether you may), keep what the run printed in a file inside
  that scratch copy, and paste from it; the checker compares each `You should see`
  against that file. For a server that never exits, wait for its ready line, then stop it.
- What a command printed goes in code format, as whole lines copied from that file.
  Leave lines out rather than shorten one; a line of `...` marks the gap. What is not
  printed output (a changed prompt, a command that prints nothing, a file that appears)
  is described in words, without code format right after the label.
- Cut the whole line that holds a secret, from the page and from the saved run.
- A step you did not run (no consent, or it needs credentials, a paid account, another
  machine) starts a line with `Unverified:` and shows no output. A command the session
  refuses makes that one step unverified; it is not a reason to stop. Go on with the rest.

**Click-through variant.** When the user asks for an interactive or click-through
tutorial of an app, keep the same steps and write one self-contained HTML file: no
network and no build, next and previous by button and arrow keys, progress kept across
reloads, one claim per step, numbered callouts on screenshots placed in reading order,
and each page's data caveat on the step that shows it. Use screenshots the user gave
you or ones captured in this session, inlined in the file (SVG as markup, other images
as data URIs); when they are too large to inline, keep them in a folder beside the HTML
and say the two travel together. Never point at an image that does not exist; a step
without one uses text or an inline diagram. Vocabulary steps come before the screens
that use the words. Run the checker
on the HTML file with `--shape tutorial`: it fails scripts, styles, images, fetches and
imports that load from the network, a local image that is not there, missing arrow-key
handling and progress that is not kept.
It cannot click, so open the file and step through it when you can.

## When the answer does not go first

Answer-first is the default, not a law (see `evidence.md`). The one line stays; what
it says changes.

- **The headline's definition is contested.** Two teams mean different things by one
  label: the one line states the conflict, both definitions and both values go in the
  top layer, and the page names who settles it.
- **The reader lacks the context, or will resist the answer.** Open the one-minute
  layer with the situation, the change that upset it and the question this raises, and
  answer after that.
- **Lay readers of explanatory material.** A told-in-order account can be easier to
  follow. Keep the one-line answer, then tell it in order.
- **The source has already decided.** Do the survey before you adopt its conclusion;
  a brief that only gathers support for a fixed answer is the failure this shape exists
  to prevent.
