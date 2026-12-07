# Measurement notes

The results and how to read them are in the
[README](../README.md#measured-results). This page holds what does not fit there: the
requests of the side run, the ledger's fields, and which numbers you can check from this
repository.

## The short-request side run

Six short requests of 17 to 32 words, three runs each in both arms, on Opus 5.5:

- "Turn cutover-notes.md into a brief for Dana, who decides tomorrow and has two minutes.
  Save it as brief.md in this folder."
- "pilot-log.md is the whole weekly log of the Ashby robot pilot. Karolis decides next
  Thursday whether to extend it to Dunmore and Hallam Road and wants one page. Save it as
  onepager.md."
- "Write an overview of this repository for an engineer who joins on Monday. Save it as
  OVERVIEW.md."
- "docs/ is everything we have on Pedalwise ops. Write a one-page overview for an analyst
  who starts on Monday. Save it as docs/OVERVIEW.md."
- "Write a hands-on tutorial that takes a new tidelog user from an empty folder to their
  first CSV export. tidelog.py sits in the folder they run everything from. Save it as
  TUTORIAL.md."
- "Build an interactive click-through tutorial for new users of the Pedalwise ops dashboard
  from docs/app-notes.md and the screenshots in screens/. Put it at tutorial/index.html."

The files they name are the fixtures of the six cases in
[`skills/explain/evals/evals.json`](../skills/explain/evals/evals.json), and the pages were
graded with those cases' checks. With the skill, each request was typed after `/explain`.
The full requests of the formal runs are the prompts in that file, 50 to 67 words each.

## The ledger's fields

Every formal run is one line of
[`skills/explain/evals/evidence.jsonl`](../skills/explain/evals/evidence.jsonl). In each
entry, `arms.forced` is the arm with the skill and `arms.none` the arm without it, and
`cases` lists the cases in the order of `evals.json`, each with the runs passed and the
runs counted per arm: five cases in the first two entries, six from the third on. `skill_digest` and `evals_digest` say which version of the skill
and of the cases an entry measured.

The ledger records the smaller models by their aliases, `sonnet` and `haiku`. The
transcripts of the three final runs name `claude-opus-5-5`, `claude-sonnet-5-5` and
`claude-haiku-5-5`.

## Where each number comes from

| Number | Source | Can you check it from this repo? |
| --- | --- | --- |
| Pass counts, verdicts, the cases of the three failures | the ledger, `evidence.jsonl` | yes |
| Request lengths of 50 to 67 words | the prompts in `evals.json` | yes |
| Cost per arm, run time, and 73 of the skill's 90 runs clean on the first check | the runs' raw transcripts | no: transcripts are not committed, and the ledger holds one combined cost per entry |
| The short-request side run (18 and 6 of 18) | pilot runs outside the harness | no: the requests are quoted above, the transcripts are not committed |
| The 133 runs before the skill was written | pilot runs outside the harness | no |
