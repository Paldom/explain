<p align="center">
  <img src="assets/icon.svg" alt="explain icon" width="128"/>
</p>

# Explain

One command, `/explain`, that turns a pile of notes, docs or code into a page a specific reader can act on, with every source quoted by file and line.

[![CI](https://github.com/Paldom/explain/actions/workflows/ci.yml/badge.svg)](https://github.com/Paldom/explain/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![skills.sh](https://skills.sh/b/Paldom/explain)](https://skills.sh/Paldom/explain)

## Demo

![Typing /explain on 73 lines of cutover notes, then the brief it wrote](assets/demo.gif)

73 lines of project notes go in. The page that comes out recommends against the team's own plan, because the load test the notes call "passed" ran 200 users and the weekend after the cutover peaks at 4,800. Each figure carries a marker that points at the line it came from.

The recording replays a real run: [`assets/demo/EXPLAIN.md`](assets/demo/EXPLAIN.md) is what `/explain` wrote from [`assets/demo/cutover-notes.md`](assets/demo/cutover-notes.md), committed unedited, and [`assets/demo.tape`](assets/demo.tape) regenerates the GIF.

## Quick start

```bash
npx skills add Paldom/explain
```

Then, in your agent:

```text
/explain cutover-notes.md for Dana, who decides tomorrow and has two minutes
```

It takes a repository, a folder of documents or a tool the same way:

```text
/explain this repository for an engineer who joins on Monday
/explain docs/ for an analyst new to the team
/explain tidelog.py as a tutorial for a first-time user
/explain the ops dashboard as an interactive tutorial, from docs/app-notes.md and screens/
```

### Other ways to install

```bash
npx skills add Paldom/explain -a codex -a pi   # target specific agents
gh skill install Paldom/explain                # GitHub CLI >= 2.90
gh skill install Paldom/explain explain --pin <tag>
```

```text
/plugin marketplace add Paldom/explain
/plugin install explain@explain
```

## Skills

| Skill | Ask it when | Invoke |
| --- | --- | --- |
| [explain](skills/explain/) | There is more material than the reader will read, and they have to decide, start work or learn from it | `/explain <material> for <reader>` |

## What you get

Every page has the same two top layers, in one of four shapes: a brief, a project overview, a domain overview or a tutorial.

- **One line and one minute on top.** 30 and 240 words, each complete on its own. A caveat that could reverse the answer sits there, beside the claim it limits.
- **A body for the shape.** The reasons, the map of the parts, or the steps.
- **Coverage and sources**, for briefs and overviews. What was read, skimmed and never opened, then one line per source: file, line and the exact words.
- **A run behind every tutorial.** Each step shows what the learner should see, taken from a saved run. Ask for an interactive tutorial and you get a click-through HTML file that opens from disk.

A bundled script then checks the mechanics. The layers are within their word limits, every quote is at the line it names, every marker has a source and every source is used, links resolve, the page fits the reader's word budget, a tutorial's shown output is in the saved run, and a click-through file loads nothing from the network.

## What it does not do

It does not make a strong model smarter. Before the skill was written, the unassisted agent was run 133 times on tasks of this kind. Claude Haiku 5.5, Sonnet 5.5 and Opus 5.5 already led with the answer, found a caveat buried in a 3,600-line transcript and kept two competing definitions apart.

Measured with this repo's harness on six cases, five runs each, with the same written requirements given to both arms. The arm without the skill has neither its text nor its script.

| Model | With `/explain` | Without | Verdict |
| --- | --- | --- | --- |
| Opus 5.5 | 30 of 30 | 30 of 30 | No measured effect |
| Sonnet 5.5 | 30 of 30 | 28 of 30 | No measured effect |
| Haiku 5.5 | 30 of 30 | 29 of 30 | No measured effect |

With the skill, all 90 runs passed. Without it, three did not: two briefs left the caveat out of their first 240 words (the 200 users in one, the 4,800 peak in the other), and one overview joined three quoted lines with slashes. That gap does not clear the harness's bar on any model. Every case sits near the ceiling for these models, so this table can show harm more easily than gain.

What the command saves is the prompt. The requests above run to 50 to 67 words each. Typed as a short request of 17 to 32 words, `/explain` produced a passing page in 18 of 18 side runs on Opus 5.5; the same short request without it did so in 6 of 18. That gap is by construction, because the short request never asks for source lines: all 12 misses are the four document cases, and both tutorial cases pass either way. Read it as typing saved, not quality gained.

The skill costs more to run. With the full requests it is about a quarter more on Opus 5.5 ($0.40 against $0.32 a run), a third more on Sonnet 5.5, and more than twice as much on Haiku 5.5, which also takes more than twice as long. The extra goes into running the check and fixing what it flags: of those 90 runs, 73 were clean on the first check and all 90 at the end.

The script checks where a quote is, not whether it supports the sentence it is attached to. Its one hint is a note when a figure in the top layers is missing from the lines cited beside it. The rest is still reading. Its word limits count space-separated words, so they mean nothing for Japanese or Chinese text.

Every formal run is in [`skills/explain/evals/evidence.jsonl`](skills/explain/evals/evidence.jsonl); the side runs are not. The ledger has 15 entries, and only the last three measure this version. The earlier ones measured drafts, or were graded before a blind spot in a grader was corrected. After each round every failure in both arms was read, and six such blind spots were fixed, some against each arm. Two entries read HELPS and should be ignored. The first was traced to a check that favoured the skill's layout and to two grader bugs. The other is a Haiku run of 5 December (30 of 30 against 25 of 30), where two of the five no-skill failures were grader misses.

Why the frame looks the way it does, and what research does and does not support, is in [`skills/explain/references/evidence.md`](skills/explain/references/evidence.md). In short: putting the answer first is required by many institutions and has barely been tested.

## Repository structure

```
skills/                  # the skill: SKILL.md, references/, scripts/, evals/
assets/                  # icon, demo GIF, its tape and the demo material
docs/                    # authoring guide, eval methodology, README standard, deployment
scripts/                 # the gate: validator, eval scorer, live harness, self-checks
skills.sh.json           # skills.sh repo-page customization (groupings)
.claude/                 # agentic dev setup: hooks + bundled add-skill / publish-repo skills
.claude-plugin/          # plugin + marketplace manifests (makes this repo installable)
.local/                  # gitignored working area: sources, research, PROMPT.md
```

## Working on this repo with an agent

This repo is agent-native: canonical agent instructions live in
[AGENTS.md](AGENTS.md) (CLAUDE.md imports it), hooks validate and lint every write,
`make check` runs the full gate, and CI enforces the same on every PR. The bundled
`add-skill` skill walks the eval-first authoring workflow in
[docs/skill-authoring.md](docs/skill-authoring.md); the README shape is
[docs/readme-standard.md](docs/readme-standard.md). `make hooks` installs the
commit-time layer. Maintainers drive sessions with their own gitignored
`.local/PROMPT.md`.

## Contributing

Contributions welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) for the skill-proposal
process, the authoring workflow, and the PR checklist. Please note the
[Code of Conduct](CODE_OF_CONDUCT.md).

## Support

Questions, ideas, or something not working? Start with [SUPPORT.md](SUPPORT.md) —
bugs and skill proposals have [issue templates](../../issues/new/choose), and
security concerns go through [SECURITY.md](SECURITY.md) (never a public issue).

## License

[MIT](LICENSE) © 2026 Paldom

<!-- attribution:start -->
---

[![Built with skillskit](https://img.shields.io/badge/built%20with-skillskit-F5A623)](https://github.com/Paldom/skillskit)

Scaffolded with [skillskit](https://github.com/Paldom/skillskit) — eval-first Agent
Skills tooling. This line is yours to delete; nothing checks for it.
<!-- attribution:end -->
