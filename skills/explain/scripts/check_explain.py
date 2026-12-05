#!/usr/bin/env python3
"""Check the mechanics of a layered explainer: its layers, its word budgets, its quotes.

    python3 check_explain.py PAGE --shape brief|project|domain|tutorial [--root DIR]
                                  [--minutes N | --words N] [--no-sources]
    python3 check_explain.py TUTORIAL.md --shape tutorial --transcript RUN.txt
    python3 check_explain.py TUTORIAL.html --shape tutorial
    python3 check_explain.py --self-test

What it proves: the two top layers exist and fit their word limits; every source
entry names a file and line under the source folder and the quoted words are there;
every marker has an entry and every entry is used; figures in the top layers carry a
marker; relative links resolve; the page fits the reader's word budget. For a tutorial:
every step says what the learner sees or says it was not run, and with `--transcript`
that output is in the saved run. For an HTML click-through: nothing loads from the network, local assets
exist, arrow keys and saved progress are wired.

What it does not prove: that a quote supports the sentence it is attached to, that
the page is right, or that a tutorial's shown output is real. Those stay with the
author. The one hint it gives: a `NOTE` when a figure in the top layers is not in the
lines cited beside it.

Exit 0 = clean, 1 = problems (one `ERROR <where>: <fix>` line each), 2 = cannot run.
`NOTE` lines never change the exit code. Standard library only. It reads files under
the folders it is given and runs nothing.
"""

from __future__ import annotations

import argparse
import itertools
import re
import sys
import tempfile
import urllib.parse
from pathlib import Path

WPM = 238  # adults reading English non-fiction silently (Brysbaert 2019); an average, not a promise
ONE_LINE_MAX = 30
ONE_MINUTE_MAX = 240
MIN_QUOTE = 12  # characters: anything shorter matches by accident, unless it is the whole line
MIN_LINE = 4  # a whole line shorter than this (`}`, `---`) is evidence of nothing
MAX_SOURCE_BYTES = 50_000_000
MAX_RANGE = 10  # lines: a wider range matches almost any quote
TAIL = ("sources",)  # the source list is reference matter, outside the reading budget
SHAPES = ("brief", "project", "domain", "tutorial")

# Typographic quotes and dashes are written as escapes: editors and models swap them in.
ENTRY_RE = re.compile(
    r"^\s*(?:[-*+]\s+)?(?:\[(?P<n>\d+)\]|(?P<n2>\d+)[.)])\s+"
    # the place: in backticks, or one token, or (a file name with spaces) anything up to `:line`
    r"(?:`(?P<ticked>[^`]+)`|(?P<where>\S+?|[^`\"\u201c]+?:\d+(?:[-\u2013]\d+)?))"
    r"\s*(?:[\u2014\u2013:-]\s*)?"
    r"(?:[\"\u201c](?P<quote>.+)[\"\u201d]|`(?P<code>.+)`)\s*$"
)
PLACE_RE = re.compile(r"^(?P<path>.+?):(?P<a>\d+)(?:[-\u2013](?P<b>\d+))?$")
MARK_RE = re.compile(r"\[(\d+)\](?!\()")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)")
STEP_RE = re.compile(r"^#{2,4}\s+Step\s+\d+", re.I | re.M)
# A figure the author counted or estimated has no source line; it says so instead.
OWN_RE = re.compile(r"\([^()]*\b(?:my|own) (?:count|estimate|arithmetic|run)\b[^()]*\)", re.I)
CODE_RE = re.compile(r"```.*?```|~~~.*?~~~|`[^`\n]+`", re.S)
FENCE_RE = re.compile(r"^[ \t]*(```|~~~).*?^[ \t]*\1[ \t]*$", re.M | re.S)
# A step is marked as not run at the start of a line (`Unverified: ...`) or in its heading.
UNRUN_RE = re.compile(r"^[\W_]*unverified\b|\(unverified\)", re.I | re.M)
# What the learner is told they will see: code right after the label, or the block under it.
SEEN_RE = re.compile(
    r"you should see(?::?\*{0,2}:?[ \t]*`([^`\n]+)`"
    r"|\b[^\n`]*\n+[ \t]*(?:```|~~~)[^\n]*\n(.*?)\n?[ \t]*(?:```|~~~))",
    re.I | re.S,
)
GAP_RE = re.compile(r"[\[(]?(?:\.{3}|\u2026)[\])]?")  # a line that only marks lines left out
# A sentence ends at . ! ? before a capital: not after `a.m.`, `U.S.` or a day number (`19. Juni`).
SPLIT_RE = re.compile(
    r"(?<=[.!?])(?<!\b\w\.)(?<!\D\d\.)(?<!\D\d\d\.)\s+"
    r"(?=[*_\"'\u201c(\[]*[A-Z\u00c0-\u00de\u0150\u0170])|\n"
)
LOAD_RE = re.compile(
    r"<(?:script|img|iframe|video|audio|source|embed)\b[^>]*?\bsrc\s*=\s*[\"']([^\"']+)"
    r"|<(?:link|image|use)\b[^>]*?\bhref\s*=\s*[\"']([^\"']+)"
    r"|(?<![\w.])(?-i:url)\(\s*[\"']?([^\"')\s]+)"  # CSS url(), not the URL() constructor
    r"|@import\s+[\"']([^\"']+)",
    re.I,
)
FETCH_RE = re.compile(
    r"(?:\bfetch\s*\(\s*|\bimport\b[^;\n\"'`]*|\.src\s*=\s*"
    r"|\bnew\s+(?:WebSocket|EventSource)\s*\(\s*)"
    r"[\"'`]((?:https?:|wss?:)?//[^\"'`\s]+)"
)
SAFE_ENV = (".example", ".sample", ".template", ".dist")
IMAGE_RE = re.compile(r"[\"'`]([^\"'`\s<>]+\.(?:png|jpe?g|gif|svg|webp))[\"'`]", re.I)
REMOTE_RE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:)?//", re.I)
PLAIN = {
    "\u201c": '"',
    "\u201d": '"',
    "\u2018": "'",
    "\u2019": "'",
    "\u2013": "-",
    "\u2014": "-",
    "\u2026": "...",
}


def count_words(text: str) -> int:
    """Tokens a reader reads: table rules and bare punctuation are not words."""
    return sum(1 for tok in text.split() if re.search(r"\w", tok))


def norm(text: str) -> str:
    for fancy, plain in PLAIN.items():
        text = text.replace(fancy, plain)
    return " ".join(re.sub(r"[*_`\\]", "", text).lower().split())


def load(page: Path) -> str:
    """The page text. A `## main` or `## comment` line inside a code block is not a heading."""
    text = page.read_text(encoding="utf-8", errors="replace")
    return FENCE_RE.sub(lambda m: m.group(0).replace("\n#", "\n #"), text)


def heading(line: str) -> str | None:
    """The name of a `## Heading`, lower-cased, without a trailing comment, colon or bold."""
    m = re.match(r"^##\s+(.+?)\s*$", line)
    return re.sub(r"\s*<!--.*?-->|[*`:]", "", m.group(1)).strip().lower() if m else None


def sections(text: str) -> dict[str, str]:
    """`## Heading` -> body, keyed by lower-cased heading. The part before the first is ''."""
    out, key, buf = {}, "", []
    for line in text.splitlines():
        name = heading(line)
        if name is not None:
            out[key] = "\n".join(buf)
            key, buf = name, []
        else:
            buf.append(line)
    out[key] = "\n".join(buf)
    return out


def above_tail(text: str) -> str:
    """The page without its Sources section: what the word budget counts."""
    keep, skip = [], False
    for line in text.splitlines():
        name = heading(line)
        if name is not None:
            skip = name in TAIL
        if not skip:
            keep.append(line)
    return "\n".join(keep)


def sentences(layer: str) -> list[str]:
    """A hard-wrapped line continues its sentence; a list item or table row starts a new one."""
    flat = re.sub(r"\n(?!\s*(?:$|[-*+]\s|\||\d+[.)]\s))", " ", layer, flags=re.M)
    return SPLIT_RE.split(flat)


def check_source(n: str, where: str, quote: str, page: Path, root: Path) -> str:
    """`ok:` and the lines around the cited place when the quoted words are there; `?` and
    the reason when the entry cannot be checked; else the `ERROR ...` line that says the fix."""
    if "://" in where:
        return "?is a URL, so it is unchecked"
    place = PLACE_RE.match(where)
    if not place:
        if re.search(r"[./\\]", where):  # a file, but not in a form this script can open
            return f"ERROR source [{n}]: write {where} as plain `path:line`, like `notes.md:12`"
        return "?is not a file:line, so it is unchecked"
    name = Path(place.group("path")).name
    if (name.startswith(".env") and not name.endswith(SAFE_ENV)) or name.endswith((".pem", ".key")):
        return f"ERROR source [{n}]: {name} holds secrets; do not quote it"
    bases = (root.resolve(), page.parent.resolve())
    # The path may be written from the source folder or from any folder above it
    # (`docs/a.md` while checking inside `docs/`): try each, nearest first. A source is
    # something in the folder being explained: never a path that climbs out of it
    # (resolve() follows symlinks too), and never the page that is citing it.
    src = None
    for up in (up for b in bases for up in (b, *b.parents)):
        try:
            found = (up / place.group("path")).resolve()
            if found.is_file() and any(b in found.parents for b in bases):
                src = found
                break
        except OSError:  # a folder that cannot be read, a name too long: not this one
            continue
    if src is None:
        return (
            f"ERROR source [{n}]: no file {place.group('path')} under {root}; "
            "write the path from the source folder"
        )
    if src == page.resolve():
        return f"ERROR source [{n}]: the page cannot cite itself; cite the material"
    if src.stat().st_size > MAX_SOURCE_BYTES:
        return "?is too large to check, so it is unchecked"
    # Lines as an editor numbers them: split on newlines only, not on form feeds or U+2028.
    lines = src.read_bytes().decode("utf-8", "replace").split("\n")
    a, b = int(place.group("a")), int(place.group("b") or place.group("a"))
    if not 1 <= a <= b <= len(lines):
        return f"ERROR source [{n}]: {where} is outside the file ({len(lines)} lines)"
    if b - a >= MAX_RANGE:
        return f"ERROR source [{n}]: cite the line that says it, not {b - a + 1} lines"
    near = lines[max(0, a - 3) : b + 2]
    window = norm(" ".join(near))
    wanted = norm(quote).strip(" .")
    whole = len(wanted) >= MIN_LINE and wanted in {norm(ln).strip(" .") for ln in near}
    if len(quote) < MIN_QUOTE and not whole:
        return (
            f"ERROR source [{n}]: quote at least {MIN_QUOTE} characters of the line, "
            "or all of it when the line is shorter"
        )
    if wanted not in window:
        return (
            f"ERROR source [{n}]: those words are not at {where}; copy them from the file "
            "as written, on one line, and fix the line number"
        )
    return "ok:" + window


def digit_runs(text: str) -> set[str]:
    """Figures of two digits or more, thousands separators removed: `4,800` -> `4800`."""
    return set(re.findall(r"\d{2,}", re.sub(r"(?<=\d)[,\u202f](?=\d{3})", "", text)))


def check_html(page: Path) -> list[str]:
    """A click-through tutorial: opens from disk, finds its pictures, keeps its place."""
    errors: list[str] = []
    text = page.read_text(encoding="utf-8", errors="replace")
    for groups in LOAD_RE.findall(text):
        target = next(g for g in groups if g)
        if target.startswith(("data:", "#")):
            continue
        if REMOTE_RE.match(target) or target.lower().startswith(("http:", "https:")):
            errors.append(f"ERROR network: {target[:70]} loads from the network; bundle it")
        elif (
            "${" not in target  # a path the script builds at run time cannot be checked here
            and "+" not in target
            and not (
                page.parent / urllib.parse.unquote(target.split("#")[0].split("?")[0])
            ).exists()
        ):
            errors.append(f"ERROR asset: {target} does not exist next to {page.name}")
    for target in FETCH_RE.findall(text):
        errors.append(f"ERROR network: {target[:70]} loads from the network; bundle it")
    listed: set[str] | None = None
    for name in sorted({urllib.parse.unquote(found) for found in IMAGE_RE.findall(text)}):
        if REMOTE_RE.match(name) or name.lower().startswith(("http:", "https:", "data:")):
            continue
        if (page.parent / name).exists():
            continue
        if listed is None:
            # ponytail: the page's folder (first 20,000 entries) and one level into the
            # folders beside it; an image kept anywhere else is reported as missing.
            listed = {p.name for p in itertools.islice(page.parent.rglob("*"), 20_000)}
            listed |= {p.name for p in itertools.islice(page.parent.parent.glob("*/*"), 20_000)}
        if Path(name).name not in listed:
            errors.append(f"ERROR asset: no image named {Path(name).name} near {page.name}")
    if not re.search(r"Arrow(?:Right|Left)|keydown|keyup", text):
        errors.append("ERROR keys: no arrow-key handler; next and previous must work by key")
    if not re.search(r"localStorage|sessionStorage|location\.hash|history\.\w+State", text):
        errors.append("ERROR progress: nothing keeps the reader's place across a reload")
    return errors


def check(
    page: Path,
    root: Path,
    shape: str,
    word_limit: int | None = None,
    sources: bool = True,
    notes: list[str] | None = None,
    transcript: Path | None = None,
) -> list[str]:
    if page.suffix.lower() in (".html", ".htm"):
        return check_html(page)
    errors: list[str] = []
    notes = [] if notes is None else notes
    text = load(page)
    parts = sections(text)
    body = above_tail(text)
    sourced = sources and shape != "tutorial"

    # --- the two top layers ---
    m = re.search(r"^\*\*In one line:?\*\*:?\s*(.+?)(?=\n[ \t]*\n|\n#|\Z)", text, re.M | re.S)
    one_line = " ".join(m.group(1).split()) if m else ""
    if not m:
        errors.append("ERROR one-line top: add `**In one line:** ...` under the title")
    elif (over := count_words(one_line) - ONE_LINE_MAX) > 0:
        errors.append(
            f"ERROR one-line top: {over + ONE_LINE_MAX} words, limit {ONE_LINE_MAX}; cut {over}"
        )
    minute = parts.get("in one minute")
    # A reader with under two minutes cannot spend one of them on this layer alone.
    minute_max = min(ONE_MINUTE_MAX, word_limit // 2) if word_limit else ONE_MINUTE_MAX
    if minute is None:
        errors.append("ERROR one-minute top: add a `## In one minute` section")
    elif (over := count_words(minute) - minute_max) > 0:
        errors.append(
            f"ERROR one-minute top: {over + minute_max} words, limit {minute_max}; cut {over}: "
            "keep the answer, the caveat and both definitions, move detail to the body"
        )

    # --- sources: every entry is at the place it names, says those words, and is used ---
    entries: dict[str, tuple[str, str]] = {}
    unread: set[str] = set()
    for line in (parts.get("sources") or "").splitlines():
        e = ENTRY_RE.match(line)
        if e:
            key = e.group("n") or e.group("n2")
            if key in entries:
                errors.append(f"ERROR source [{key}]: listed twice; one entry per number")
            entries[key] = (
                (e.group("ticked") or e.group("where")).strip(),
                e.group("quote") or e.group("code"),
            )
        elif bad := re.match(r"\s*(?:[-*+]\s+)?\[(\d+)\]", line):
            unread.add(bad.group(1))
            errors.append(
                f"ERROR source [{bad.group(1)}]: cannot read this entry; keep it on one line, "
                f'like `[{bad.group(1)}] path/file.md:12 "exact words from that line"`'
            )
    windows: dict[str, str] = {}
    for n, (where, quote) in sorted(entries.items(), key=lambda kv: int(kv[0])):
        result = check_source(n, where, quote, page, root)
        if result.startswith("?"):
            notes.append(f"NOTE  source [{n}]: {where} {result[1:]}")
        elif result.startswith("ok:"):
            windows[n] = result[3:]
        else:
            errors.append(result)
    checked = len(windows)
    # `argv[1]` in a code block is not a citation; `make serve  # port 8080 [3]` is one.
    in_prose = set(MARK_RE.findall(CODE_RE.sub(" ", body)))
    used = in_prose | (set(MARK_RE.findall(body)) & set(entries))
    for n in sorted(in_prose - set(entries) - unread, key=int):
        errors.append(f"ERROR marker [{n}]: used in the text, missing from Sources")
    for n in sorted(set(entries) - used, key=int):
        errors.append(f"ERROR source [{n}]: listed, never cited; cite it or drop it")
    if sourced:
        if not checked:
            errors.append(
                "ERROR sources: no checked source; one line each under `## Sources`, like "
                '`[1] path/file.md:12 "exact words from that line"`'
            )
        if "coverage" not in parts:
            errors.append("ERROR coverage: add a `## Coverage` section (read, skimmed, not opened)")
        marked: set[str] = set()  # figures cited so far: one may recur without its marker
        for name, layer in (("one-line", one_line), ("one-minute", minute or "")):
            for sentence in sentences(layer):
                marks = MARK_RE.findall(sentence)
                figures = digit_runs(MARK_RE.sub("", sentence))
                if marks or OWN_RE.search(sentence):
                    marked |= figures
                if OWN_RE.search(sentence):
                    continue
                if figures - marked and not marks:
                    errors.append(
                        f"ERROR {name} top: a figure with no source marker "
                        f"({sentence.strip()[:50]!r}); cite the line that shows it, or mark "
                        "your own with `(my count)`, `(my estimate)` or `(my run)`"
                    )
                cited = digit_runs(" ".join(windows.get(n, "") for n in marks))
                if marks and all(n in windows for n in marks):
                    for figure in sorted(figures - cited):
                        notes.append(
                            f"NOTE  {name} top: {figure} is not in the lines cited beside it "
                            f"({sentence.strip()[:40]!r}); wrong marker, or your own arithmetic?"
                        )

    # --- a tutorial answers to what the learner sees ---
    if shape == "tutorial":
        steps = STEP_RE.split(text)[1:]
        if not steps:
            errors.append("ERROR steps: a tutorial needs `### Step 1: ...` headings")
        ran = norm(transcript.read_text(encoding="utf-8", errors="replace")) if transcript else ""
        for i, step in enumerate(steps, 1):
            step = re.split(r"^##\s", step, maxsplit=1, flags=re.M)[0]
            seen = SEEN_RE.findall(step)
            if UNRUN_RE.search(step):
                if seen:
                    errors.append(
                        f"ERROR step {i}: marked unverified yet it shows output; "
                        "a step you did not run shows none"
                    )
                else:
                    notes.append(f"NOTE  step {i}: marked unverified, so nothing was checked")
            elif not re.search(r"you should see", step, re.I):
                errors.append(
                    f"ERROR step {i}: say what the learner sees (`You should see:`), or start "
                    "a line with `Unverified:` when you did not run it"
                )
            elif transcript and not seen:
                notes.append(
                    f"NOTE  step {i}: nothing in code format after `You should see`, "
                    f"so nothing was compared with {transcript.name}"
                )
            elif transcript:
                shown = [
                    norm(ln)
                    for inline, block in seen
                    for ln in (inline or block).splitlines()
                    if ln.strip() and not GAP_RE.fullmatch(ln.strip())
                ]
                if any(ln not in ran for ln in shown):
                    errors.append(
                        f"ERROR step {i}: the output shown is not in {transcript.name}; paste "
                        "whole lines the run printed, and describe anything else in words"
                    )

    # --- links and budget ---
    for target in LINK_RE.findall(CODE_RE.sub(" ", body)):  # a quoted source line is not a link
        target = urllib.parse.unquote(target.split("#")[0])
        if not target or re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
            continue  # an anchor on this page, or a URL: nothing on disk to check
        if not (page.parent / target).exists():
            errors.append(f"ERROR link: {target} does not exist next to {page.name}")
    if word_limit is not None:
        total = count_words(body)
        if total > word_limit:
            where = ", ".join(
                f"{name or 'title and one line'} {count_words(part)}"
                for name, part in sections(body).items()
            )
            errors.append(
                f"ERROR budget: {total} words above Sources, the limit is {word_limit}; cut "
                f"{total - word_limit} or more, in one go, to about {word_limit * 19 // 20}. "
                f"By section: {where}. Cut the body first, never the caveat or the sources"
            )
    return errors


GOOD = """# Wait until Tuesday

**In one line:** Cut over on Tuesday: the load test covered 200 users, Saturday peaks at 4,800 [1][2].

## In one minute
The test that passed ran 200 virtual users [1]. The first holiday Saturday peaked at 4,800 [2].

## Why
Rollback takes six hours [3].

## Coverage
Read: notes.md (14 lines).

## Sources
[1] notes.md:3 "LT-3 config: 200 virtual users"
[2] notes.md:12-12 "peaked at 4,800 concurrent"
[3] `notes.md:13` \u2014 `rehearsal took 6 h 10 min`
"""
LESSON = """# First export

**In one line:** You will record two readings and export them as a CSV file.

## In one minute
You need Python 3 and about ten minutes.

### Step 1: create the log
```
python3 tidelog.py init
```
You should see: `initialised empty log`
"""
NOTES = (
    "# notes\n\n- LT-3 config: **200 virtual users**, 30 min\n"
    + "- filler\n" * 8
    + "Last year it peaked at 4,800 concurrent sessions.\n"
    + "The rollback rehearsal took 6 h 10 min.\nContract notice is due by 19 June.\n"
    + "```\nmake dev\n```\nSee [the runbook](runbook.md) first.\n"
)


def self_test() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "notes.md").write_text(NOTES, encoding="utf-8")
        page = root / "brief.md"

        def run(text: str, shape: str = "brief", limit: int | None = None) -> str:
            page.write_text(text, encoding="utf-8")
            return "\n".join(check(page, root, shape, limit))

        assert not run(GOOD, limit=100), run(GOOD, limit=100)
        assert "cut 32 or more, in one go, to about 19. By section: title and one line 21" in run(
            GOOD, limit=20
        )
        assert "one-minute top" in run(GOOD, limit=20), "the top layer shrinks with a short budget"
        assert "ERROR source [1]" in run(GOOD.replace("notes.md:3", "notes.md:8"))
        assert "ERROR marker [1]" in run(GOOD.replace("[1] notes.md:3", "[9] notes.md:3"))
        assert "never cited" in run(GOOD + '[4] notes.md:14 "notice is due by 19 June"\n')
        assert "no source marker" in run(
            GOOD.replace("at 4,800 [2].\n\n## Why", "at 4,900.\n\n## Why")
        )
        again = GOOD.replace(
            "at 4,800 [2].\n\n## Why", "at 4,800 [2]. Nothing tested reaches 4,800.\n\n## Why"
        )
        assert not run(again), "a figure already cited above may recur without its marker"
        assert "cannot cite itself" in run(GOOD.replace("[3] `notes.md:13`", "[3] `brief.md:1`"))
        assert "no file" in run(GOOD.replace("[3] `notes.md:13`", "[3] `../x/notes.md:13`"))
        assert "ERROR coverage" in run(
            GOOD.replace("## Coverage\nRead: notes.md (14 lines).\n\n", "")
        )
        assert "missing.md" in run(
            GOOD.replace("six hours [3].", "six hours [3]; [more](missing.md).")
        )
        quoted_link = GOOD.replace("six hours [3].", "six hours [3]; see the runbook [4].")
        assert not run(quoted_link + '[4] notes.md:17 "See [the runbook](runbook.md) first."\n')
        assert "ERROR sources" in run(LESSON), "a page with steps is still a brief unless declared"
        assert not run(LESSON, "tutorial"), run(LESSON, "tutorial")
        assert "ERROR step 1" in run(LESSON.replace("You should see", "Done"), "tutorial")

        own = GOOD.replace("at 4,800 [2].\n\n## Why", "at 4,900 (24 x 200, my estimate).\n\n## Why")
        assert not run(own), run(own)

        # What agents tripped on in saved runs: each of these is a page that should pass.
        short = GOOD.replace("six hours [3].", "six hours [3]; start with `make dev` [4].")
        assert not run(short + "[4] notes.md:16 `make dev`\n"), (
            "a short quote that is the whole line"
        )
        assert "or all of it" in run(short + '[4] notes.md:3 "LT-3 config"\n')
        above = GOOD.replace("[1] notes.md:3", f"[1] {root.name}/notes.md:3")
        assert not run(above), "a path written from the folder above the source folder"
        wrapped = GOOD.replace("ran 200 virtual users [1].", "ran 200 virtual\nusers [1].")
        assert not run(wrapped), "a hard-wrapped sentence is one sentence"
        in_code = GOOD.replace("six hours [3].", "six hours.\n```\nmake rollback  # 6 h [3]\n```")
        assert not run(in_code), "a marker in a code comment cites its source"
        index = LESSON.replace("tidelog.py init\n", "tidelog.py init  # sys.argv[1]\n")
        assert not run(index, "tutorial"), "an index in code is not a marker"
        assert not run(GOOD.replace("## Sources", "## Sources   <!-- always last -->"))
        (root / "my notes.md").write_text(NOTES, encoding="utf-8")
        assert not run(GOOD.replace("[1] notes.md:3", "[1] my notes.md:3")), "a path with a space"
        bare = run(GOOD.replace('"LT-3 config: 200 virtual users"', "LT-3 config: 200 virtual"))
        assert "cannot read this entry" in bare and "missing from Sources" not in bare, bare
        unrun = LESSON.replace("You should see: `initialised empty log`", "Unverified: not run.")
        assert not run(unrun, "tutorial"), "a step marked as not run shows no output"
        assert "yet it shows output" in run(LESSON + "Unverified: not run.\n", "tutorial")

        # What an independent review broke: each of these used to pass, or to fail, wrongly.
        for place in ("notes.md#L12", "**notes.md:12**", "notes.md"):
            fake = GOOD.replace(
                '[2] notes.md:12-12 "peaked at 4,800', f'[2] {place} "peaked at 9,999'
            )
            assert "plain `path:line`" in run(fake), place
        assert "not 16 lines" in run(GOOD.replace("notes.md:12-12", "notes.md:1-16"))
        assert "listed twice" in run(GOOD + '[3] notes.md:14 "notice is due by 19 June"\n')
        (root / "paged.txt").write_text("page one\x0cpage two\nthe penalty is 1,500 EUR\n", "utf-8")
        paged = GOOD.replace("six hours [3].", "six hours [3]; the penalty is 1,500 EUR [4].")
        assert not run(paged + '[4] paged.txt:2 "the penalty is 1,500 EUR"\n'), (
            "a form feed is no line"
        )
        for date in (
            "is at 10 a.m. on Friday [3].",
            "2026. j\u00fanius 19 [3].",
            "am 19. Juni [3].",
        ):
            assert not run(
                GOOD.replace("six hours [3].", "x [3].").replace(
                    "at 4,800 [2].\n\n", f"at 4,800 [2]. It {date}\n\n"
                )
            ), date
        (root / ".env").write_text("STRIPE_SECRET_KEY=sk_live_not_a_real_key\n", encoding="utf-8")
        leak = GOOD.replace("six hours [3].", "six hours [3]; the key is set [4].")
        assert "holds secrets" in run(
            leak + "[4] .env:1 `STRIPE_SECRET_KEY=sk_live_not_a_real_key`\n"
        )
        ported = GOOD.replace("six hours [3].", "six hours [3]; the wiki agrees [4].")
        assert not run(ported + '[4] http://wiki.internal:8080 "rollback is six hours"\n')
        log = root / "run.txt"
        log.write_text("$ python3 tidelog.py init\ninitialised empty log in .tidelog/\n", "utf-8")
        page.write_text(LESSON, encoding="utf-8")
        assert not check(page, root, "tutorial", transcript=log)
        page.write_text(LESSON.replace("initialised empty log", "created the log"), "utf-8")
        assert "not in run.txt" in "\n".join(check(page, root, "tutorial", transcript=log))
        bold = LESSON.replace(
            "You should see: `initialised empty log`", "**You should see:** `all made up`"
        )
        page.write_text(bold, encoding="utf-8")
        assert "not in run.txt" in "\n".join(check(page, root, "tutorial", transcript=log))
        fenced = LESSON.replace(
            "You should see: `initialised empty log`",
            "You should see two lines:\n\n~~~\ninitialised empty log in .tidelog/\n...\n~~~",
        ).replace("tidelog.py init\n", "tidelog.py init\n## a comment, not a heading\n")
        page.write_text(fenced, encoding="utf-8")
        assert not check(page, root, "tutorial", transcript=log), check(
            page, root, "tutorial", transcript=log
        )

        hints: list[str] = []
        page.write_text(GOOD.replace("peaks at 4,800 [1][2]", "peaks at 4,900 [1][2]"), "utf-8")
        assert not check(page, root, "brief", notes=hints), "a wrong figure is a note, not an error"
        assert any("4900" in h for h in hints), hints

        (root / "shot.svg").write_text("<svg/>", encoding="utf-8")
        tour = root / "tour.html"
        good_tour = (
            '<img src="shot.svg"><a href="https://example.org/docs">more</a>'
            "<script>onkeydown=e=>e.key=='ArrowRight'&&next();localStorage.step=1</script>"
        )
        tour.write_text(good_tour, encoding="utf-8")
        assert not check(tour, root, "tutorial"), check(tour, root, "tutorial")
        tour.write_text(good_tour + '<script src="https://cdn.example.org/x.js"></script>', "utf-8")
        assert "ERROR network" in "\n".join(check(tour, root, "tutorial"))
        tour.write_text(good_tour.replace("shot.svg", "gone.svg"), encoding="utf-8")
        assert "ERROR asset" in "\n".join(check(tour, root, "tutorial"))
        tour.write_text(good_tour.replace("localStorage.step=1", ""), encoding="utf-8")
        assert "ERROR progress" in "\n".join(check(tour, root, "tutorial"))
        api = "<script>history.replaceState(null, '', new URL(location.href))</script>"
        tour.write_text(good_tour + api, encoding="utf-8")
        assert not check(tour, root, "tutorial"), "the URL constructor is not a CSS url()"
        tour.write_text(
            good_tour + '<script>fetch("https://api.example.org/steps.json")</script>', "utf-8"
        )
        assert "ERROR network" in "\n".join(check(tour, root, "tutorial"))
    print("self-test ok")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("page", nargs="?", type=Path)
    ap.add_argument("--shape", choices=SHAPES, help="what the page is; decides which rules apply")
    ap.add_argument("--root", type=Path, default=Path.cwd(), help="folder the sources live in")
    ap.add_argument(
        "--minutes", type=float, help="the reader's time, converted at 238 words a minute"
    )
    ap.add_argument("--words", type=int, help="a word limit for everything above Sources")
    ap.add_argument(
        "--no-sources",
        action="store_true",
        help="only when there is no material on disk to cite; say so under Coverage",
    )
    ap.add_argument("--transcript", type=Path, help="tutorial: the saved output of your run")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.page or not args.page.is_file() or not args.shape:
        print(
            "ERROR usage: check_explain.py PAGE --shape brief|project|domain|tutorial",
            file=sys.stderr,
        )
        return 2
    limit = args.words if args.words else (round(args.minutes * WPM) if args.minutes else None)
    notes: list[str] = []
    if args.transcript and not args.transcript.is_file():
        print(f"ERROR usage: no transcript at {args.transcript}", file=sys.stderr)
        return 2
    errors = check(
        args.page, args.root, args.shape, limit, not args.no_sources, notes, args.transcript
    )
    for line in errors + notes:
        print(line)
    if limit and args.page.suffix.lower() not in (".html", ".htm"):
        counted = count_words(above_tail(load(args.page)))
        print(f"words above Sources: {counted} of {limit}")
    print(f"{'FAIL' if errors else 'OK'}: {len(errors)} error(s), {len(notes)} note(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
