<h1 align="center">colophon</h1>

<p align="center">
  Read one Python file through three separate lenses — <b>concept</b>, <b>syntax</b>, <b>logic</b> —<br/>
  and get back six lines per function that a learner will actually finish reading.
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg">
    <img src="assets/hero-light.svg" alt="One Python file passes through three lenses — concept, syntax, logic — and comes out as one compact review" width="880">
  </picture>
</p>

<p align="center">
  <a href="LICENSE"><img alt="license: MIT" src="https://img.shields.io/badge/license-MIT-blue"></a>
  <img alt="version 0.1.0" src="https://img.shields.io/badge/version-0.1.0-informational">
  <img alt="Python 3.9+ (3.12 recommended)" src="https://img.shields.io/badge/python-3.9%2B%20(3.12%20recommended)-3776AB?logo=python&logoColor=white">
  <img alt="4 platforms" src="https://img.shields.io/badge/platforms-claude--code%20%7C%20claude--desktop%20%7C%20codex--cli%20%7C%20codex--desktop-6f43e8">
  <a href=".github/workflows/ci.yml"><img alt="ci" src="https://github.com/SWHee/colophon/actions/workflows/ci.yml/badge.svg"></a>
</p>

<p align="center">
  <a href="README.md">한국어</a> · <b>English</b>
</p>

---

A normal code review looks for **things to fix**. colophon looks for **things to learn**.
It is not a linter and not a bug hunter — it is a reading tutor for code you did not write.

> A *colophon* is the note at the back of a book recording how the book was made —
> press, typeface, paper, date. This one records how a function was made.

```
one file path  →  per-function review
                  concept — why does this function exist
                  syntax  — what Python is being used here
                  logic   — what actually happens at runtime
```

## What the output looks like

```markdown
## `load_config(path: str, *, strict: bool = False) -> dict`  L42-58

**concept** — Single entry point for config loading. Callers never learn whether
              the file on disk is JSON or YAML.
**syntax**  — `strict` sits after `*`, so it is keyword-only. That blocks the
              meaningless `load_config(p, True)` call at the call site.
**logic**   — 1) open path → 2) parse JSON → 3) check required keys → 4) merge defaults
**⚠ empty file** — if `path` is empty, L47 `json.loads("")` raises `JSONDecodeError`.
                   `strict=False` does not catch it.
```

Every review ends with **"3 things to take away"** — the patterns that only become
visible after reading all the per-function notes, and the one part a learner is
expected to remember whole.

> **Output language:** the reviewer prompts currently instruct the agents to write in
> Korean (identifiers and technical terms stay in English). The block above is
> translated to show the shape. If you need English output, say so in your request —
> a first-class language switch is not implemented yet.

## Why three lenses

One reviewer reading one function only sees the axis they are strongest on.
Someone fluent in syntax reviews syntax; someone fluent in algorithms reviews logic.
A learner needs all three, and **you only get all three if you force them apart.**

| Lens | The question it answers | What the learner walks away with |
|------|------------------------|----------------------------------|
| **concept** | Why does this function exist? | Design sense that transfers to other code |
| **syntax** | What Python is being used here? | Searchable names for language features |
| **logic** | What actually happens? | The ability to trace execution in their head |

Three reviews concatenated is 12 lines per function, and nobody reads that.
So there is a separate editing pass whose job is not to write but to **cut**.
Target: **6 lines per function**, everything else deleted.

## Install in 30 seconds

**Claude Code**

```bash
/plugin marketplace add SWHee/colophon
/plugin install colophon@colophon
```

From a local clone (`dist/` is committed, so no build step is required):

```bash
git clone https://github.com/SWHee/colophon
# then, inside Claude Code:
/plugin marketplace add ./colophon
/plugin install colophon@colophon
```

**Claude Desktop**

```bash
python3 scripts/build.py --platform claude-desktop
# → dist/claude-desktop-skills-v0.1.0.zip
```

Upload the zip in Settings → Capabilities → Skills. Desktop has no subagents, so the
build folds each agent definition into the skill body instead.

**Codex CLI / Codex Desktop**

```bash
python3 scripts/build.py --platform codex-cli   # or: --platform codex-desktop
mkdir -p ~/.codex/prompts
cp -R dist/codex-cli/prompts/. ~/.codex/prompts/   # copies scripts/ too — the prompts need it
cat dist/codex-cli/AGENTS.md >> ~/.codex/AGENTS.md
```

Codex has no skill frontmatter triggers, so the build promotes each `description` into
the first paragraph of the prompt.

No dependencies anywhere. `python3` 3.9 or newer is the only requirement, and it runs
on the stock macOS Python (3.9) with nothing to install.

> **3.12 or newer is recommended.** The parser only understands syntax that the
> interpreter running it knows. On 3.9, a file using 3.10+ syntax such as `match`
> cannot be reviewed and exits with code 3. Run it on a newer Python if you plan to
> read modern code.

## Usage

```
review this file for me: src/config.py
```

Terminal markdown is the default. To keep it:

```
review src/config.py and save it to a file     →  reviews/config.md
review src/config.py, print it and save it     →  both
```

Intermediate artifacts land in `.colophon/{filename}/`, which is what makes partial
re-runs work — ask for `"redo just the syntax lens"` and only that lens runs again.

## How it works

```
.colophon/config/
├── 01_analyst_inventory.json   AST facts: signatures, decorators, calls, branches
├── 02_concept.md               concept lens
├── 02_syntax.md                syntax lens        ← these three run in parallel
├── 02_logic.md                 logic lens
└── 03_review.md                edited down to 6 lines per function
```

The inventory is extracted deterministically with `ast`, not by reading the file by eye —
decorated functions, nested closures, `async def` and class methods get missed otherwise,
and two reviewers working from two different function lists produce reviews that cannot
be merged. You can run that step alone:

```bash
python3 skills/python-structure-extraction/scripts/extract_functions.py FILE.py
```

## What it does not do

- **Does not run your code.** The review is static analysis. colophon does not know what
  side effects the file under review has.
- **Does not edit files.** Suggestions appear as code fragments inside the review document.
- **Does not report what a formatter would fix.** Line length, whitespace and import
  order belong to `ruff` / `black`.
- **Does not hunt bugs.** Real bugs get reported when they are found, but finding them
  is not the goal, and "no findings" is a valid review.

## Repo layout

```
agents/     6 role definitions — the single source
skills/     5 skills — the single source
scripts/    build.py: agents/ + skills/ → dist/ for 4 platforms
dist/       build output (never edit by hand — the next build overwrites it)
VERSION     the single source of truth for the version number
```

Only `agents/`, `skills/` and `VERSION` are edited by hand. Every version string in
`plugin.json`, `marketplace.json` and `dist/**` is filled in by the build.

```bash
python3 scripts/build.py --check   # validate frontmatter and agent mapping only
python3 scripts/build.py           # build all 4 platforms
```

CI runs both on Python 3.9 and 3.12 and fails if `dist/` has drifted from the source.

## Status

v0.1.0, no users yet. The pipeline runs end to end and CI is green; nothing here has
been validated against a large or unusual codebase. Bug reports on real files are the
most useful thing you can send.

See [CHANGELOG.md](CHANGELOG.md) for the release history.

## License

[MIT](LICENSE)
