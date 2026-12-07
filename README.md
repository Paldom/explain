<p align="center">
  <img src="assets/icon.svg" alt="explain icon" width="128"/>
</p>

# Explain

**One command in your coding agent turns notes, docs or code into a page its reader can act on, with every source quoted by file and line.**

[Quick start](#quick-start) · [Features](#features) · [Measured results](#measured-results) · [How it works](#how-it-works) · [Limits](#limits)

[![CI](https://github.com/Paldom/explain/actions/workflows/ci.yml/badge.svg)](https://github.com/Paldom/explain/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![skills.sh](https://skills.sh/b/Paldom/explain)](https://skills.sh/Paldom/explain)

<p align="center">
  <img src="assets/overview.png" alt="Your material and one line from you go to the agent; it writes one page, a script checks it, the reader acts on it" width="720">
</p>

`/explain` is an [Agent Skill](https://agentskills.io) for Claude Code and other agents that load skills. It is for whoever has to hand someone a page: a lead briefing a decision-maker, an engineer onboarding a teammate, a maintainer documenting a tool. Given a long prompt, the three models tested show no measured difference without it; `/explain` saves you the prompt, and a bundled script checks the quotes and word limits before the agent reports back.

## What you get

- 🎯 **The reader gets the answer first.** One line, then one minute, each complete on its own.
- ⚠️ **The caveat is not buried.** A limit that could reverse the answer goes on top, beside the claim.
- 🧾 **Figures from your material trace to a line.** Briefs and overviews quote file, line and exact words, and a script checks each quote.
- ⏱️ **The page fits the reader's time.** Name the minutes they have, and the words are counted against them.
- ⌨️ **A short request replaces a long prompt.** On Opus 5.5 a request of 17 to 32 words passed 18 of 18 runs with it and 6 of 18 without: [side run](#compared-with-a-long-prompt).

## Quick start

You need Node.js for `npx` and Python 3 for the bundled check.

```bash
npx skills add Paldom/explain
```

Then, in your agent, name the material and the reader:

```text
/explain cutover-notes.md for Dana, who decides tomorrow and has two minutes
```

![Mocked agent session: /explain writes EXPLAIN.md, the check reports 0 errors, the reply says Tuesday, not Friday](assets/demo/demo.gif)

Illustrative session, compiled from [`assets/demo/demo.json`](assets/demo/demo.json); nothing was executed. It condenses a real run on fictional notes. [The page it wrote](assets/demo/EXPLAIN.md), [its reply](assets/demo/reply.md) and [the notes](assets/demo/cutover-notes.md) are committed unedited.

The agent writes `EXPLAIN.md` beside the notes. In that run, 73 lines of project notes say "GO for Friday". The page recommends Tuesday: the load test the notes call "passed" ran 200 users, and last year's first holiday Saturday peaked at 4,800 sessions. This is the top of the page, with two of its eleven sources:

> **Move the cutover to Tuesday 16 June, not Friday 12 June**
>
> **In one line:** Go Tuesday 16 June [1]: Friday puts an untested payment system and a 6-hour rollback [2] on the year's busiest Saturday [3].
>
> [2] cutover-notes.md:42 "It took 6 h 10 min end to end"
>
> [3] cutover-notes.md:56 "last year's first holiday Saturday peaked at 4,800 concurrent checkout sessions around 09:40, the weekday baseline is about 350"

Other ways to install:

| With | Command |
| --- | --- |
| skills CLI, chosen agents | `npx skills add Paldom/explain -a codex -a pi` |
| GitHub CLI 2.90 or later | `gh skill install Paldom/explain` |
| GitHub CLI, pinned release | `gh skill install Paldom/explain explain --pin v0.1.2` |
| Claude Code plugin | `/plugin marketplace add Paldom/explain`, then `/plugin install explain@explain` |

## Skills

| Skill | Ask it when | Invoke |
| --- | --- | --- |
| [explain](skills/explain/) | There is more material than the reader will read, and they have to decide, start work or learn from it | `/explain <material> for <reader>` |

The one command writes four shapes of page:

| Shape | The reader must | You type |
| --- | --- | --- |
| Brief | decide or act | `/explain cutover-notes.md for Dana, who decides tomorrow and has two minutes` |
| Project overview | work in a repository or system | `/explain this repository for an engineer who joins on Monday` |
| Domain overview | get oriented in a subject or a doc folder | `/explain docs/ for an analyst new to the team` |
| Tutorial | learn by doing | `/explain tidelog.py as a tutorial for a first-time user` |

Ask for an interactive tutorial and you get one click-through HTML file that opens from disk: `/explain the ops dashboard as an interactive tutorial, from docs/app-notes.md and screens/`.

## Features

![Layers of a brief or overview: In one line on top, then In one minute, Body, Coverage, and Sources at the base](assets/page-anatomy.png)

These are the layers of a brief or an overview. A tutorial keeps the two top layers and replaces the rest with steps backed by a saved run.

| Feature | What you get |
| --- | --- |
| **A body for the shape** | The reasons behind a brief, the map of the parts in an overview, or the steps of a tutorial. |
| **Sources you can open** | In briefs and overviews, figures, dates and statuses taken from the material carry a marker to a source line you can open, and the script rejects an unmarked figure in the two top layers. A number the agent counted itself is labelled as its own. |
| **Stated coverage** | Briefs and overviews say what was skimmed, never opened or missing from the sources, so silence is not read as full coverage. |
| **Limits that are counted** | One line of at most 30 words, one minute of at most 240, and everything above the source list against the minutes or word limit you give. |
| **Tutorials backed by a run** | Each step shows what the learner should see, taken from a saved run. A step that was not run is marked unverified. |
| **Material treated as data** | The skill tells the agent to report instructions found inside the material, never to follow them, and to run commands taken from it only on your own project or with your agreement. It is told to ask before anything that installs software, deletes data, needs elevated rights or connects beyond your machine. |

## Compared with a long prompt

The alternative is asking your agent for the same page in your own words.

| | `/explain` | The same ask without it |
| --- | --- | --- |
| A short request (17 to 32 words) gives a passing page | 18 of 18 runs | 6 of 18 runs |
| Quotes and word limits verified | by the bundled script, before the agent reports | no script is bundled |
| Cost of a run on Opus 5.5, full request | $0.40 | $0.32 |

The first row is a side run on Opus 5.5 that is not in [the ledger](skills/explain/evals/evidence.jsonl). Read it as typing saved, not quality gained: its gap is by construction, as the next section explains.

Given the full request of 50 to 67 words, there is no measured difference, and the plain ask costs less. If you already write that request each time, skip this skill.

## Measured results

Six cases, five runs each, measured with this repo's harness on 5 December 2026, with the same written requirements given to both arms. The arm without the skill has neither its text nor its script.

| Model | With `/explain` | Without | Verdict |
| --- | --- | --- | --- |
| Opus 5.5 | 30 of 30 | 30 of 30 | No measured effect |
| Sonnet 5.5 | 30 of 30 | 28 of 30 | No measured effect |
| Haiku 5.5 | 30 of 30 | 29 of 30 | No measured effect |

| Question | Answer |
| --- | --- |
| Does it make a strong model smarter? | No. Before the skill was written, the unassisted agent was run 133 times on tasks of this kind. Claude Haiku 5.5, Sonnet 5.5 and Opus 5.5 already led with the answer, found a caveat buried in a 3,600-line transcript and kept two competing definitions apart. Every case sits near the ceiling for these models, so the table can show harm more easily than gain. |
| What failed without it? | Three runs of 90. Two briefs left the caveat out of their first 240 words (the 200 users in one, the 4,800 peak in the other), and one overview joined three quoted lines with slashes. That gap does not clear the harness's bar on any model. |
| What does it cost? | About a quarter more on Opus 5.5, a third more on Sonnet 5.5, and more than twice as much on Haiku 5.5, which also takes more than twice as long. The extra goes into running the check and fixing what it flags: 73 of the skill's 90 runs were clean on the first check and all 90 at the end. |
| Why does a short request pass more often with it? | By construction. All 12 misses are the four document cases, where a short request never asks for source lines; both tutorial cases pass either way. |
| How do I read the ledger? | Every formal run is in [`evidence.jsonl`](skills/explain/evals/evidence.jsonl); the side runs are not. It has 15 entries, and only the last three measure this version. The earlier ones measured drafts, or were graded before a blind spot in a grader was corrected: every failure in both arms was read after each round, and six blind spots were fixed, some against each arm. |
| Which entries should I ignore? | The two that read HELPS. The first was traced to a check that favoured the skill's layout and to two grader bugs. The other is a Haiku run of 5 December (30 of 30 against 25 of 30), where two of the five no-skill failures were grader misses. |

The six short requests, and which numbers you can check from this repo: [docs/measurements.md](docs/measurements.md).

## How it works

The agent's workflow has seven steps. Test the top is where a buried caveat is found, and Check is where the script runs.

| Step | What the agent does |
| --- | --- |
| Frame | Notes the reader, their first question, the time they have and the shape of page. |
| Survey | Lists everything before reading any of it in depth. |
| Collect | Keeps the file, the line and the exact words of each fact it may use. |
| **Test the top** | Tests each claim the answer rests on against the conditions the reader's case will meet. Where they differ, that is the caveat, and it goes on top. |
| Write | Fills the frame: one line, one minute, then the body for the shape. |
| **Check** | Runs the bundled script and fixes what it flags, in three passes at most. |
| Report | Gives the answer, what was left out, what is unverified and where it differs from the source's own conclusion. |

The script verifies that:

- the two top layers are within their word limits, and the page fits the reader's budget
- every quote is at the line it names, give or take two lines
- every marker has a source and every source is used
- links resolve
- a tutorial's shown output is in the saved run
- a click-through file loads nothing from the network

## Limits

- It explains; it does not research. The page reports what the sources say and lists what they lack.
- The script checks where a quote is, not whether it supports its sentence. Its one hint is a note when a figure in the top layers is missing from the lines cited beside it. The rest is still reading.
- Word limits count space-separated words, so they mean nothing for Japanese or Chinese text.
- The frame is a convention, not a proven effect. Putting the answer first is required by many institutions and has barely been tested: [`skills/explain/references/evidence.md`](skills/explain/references/evidence.md).
- It is not for a question a paragraph of general knowledge answers, polishing a finished text, diagrams, slide decks or videos.

## Repository structure

```text
skills/explain/      the skill: SKILL.md, references/, scripts/, evals/
assets/              icon, demo storyboard and GIF, two illustrations, the social card, their specs
docs/                measurement notes, authoring guide, eval methodology, README standard, deployment
scripts/             the gate: validator, eval scorer, live harness, self-checks
skills.sh.json       skills.sh repo-page customization (groupings)
.claude/             hooks and the bundled add-skill and publish-repo skills
.claude-plugin/      plugin and marketplace manifests (makes this repo installable)
.local/              gitignored working area: sources, research, PROMPT.md
```

This repo is agent-native. `make check` runs the full gate, hooks validate and lint every write, and CI enforces the same on every pull request; `make hooks` installs the commit-time layer. Agent instructions live in [AGENTS.md](AGENTS.md), which CLAUDE.md imports. The bundled `add-skill` skill walks the eval-first workflow in [docs/skill-authoring.md](docs/skill-authoring.md), and the README shape is [docs/readme-standard.md](docs/readme-standard.md). Maintainers drive sessions with their own gitignored `.local/PROMPT.md`.

The illustrations and the demo regenerate from the sources committed beside them, in one theme: [assets/README.md](assets/README.md).

## Contributing and support

Contributions are welcome. [CONTRIBUTING.md](CONTRIBUTING.md) has the skill-proposal process, the authoring workflow and the pull request checklist; please note the [Code of Conduct](CODE_OF_CONDUCT.md).

Questions start with [SUPPORT.md](SUPPORT.md). Bugs and skill proposals have [issue templates](../../issues/new/choose). Security concerns go through [SECURITY.md](SECURITY.md), never a public issue.

[Changelog](CHANGELOG.md) · [Releases](../../releases)

## License

[MIT](LICENSE) © 2026 Paldom

<!-- attribution:start -->
---

[![Built with skillskit](https://img.shields.io/badge/built%20with-skillskit-F5A623)](https://github.com/Paldom/skillskit)

Scaffolded with [skillskit](https://github.com/Paldom/skillskit) — eval-first Agent
Skills tooling. This line is yours to delete; nothing checks for it.
<!-- attribution:end -->
