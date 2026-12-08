---
name: wisc-setup
description: Set up or run the WISC context layout (Write, Isolate, Select, Compress) in a project folder, a CLAUDE.md, path-scoped rules, a Tier 3 docs folder, docs/ for decisions, handoff and todo, and the five session commands. Use when the engineer says set up WISC, create the project structure, create CLAUDE.md, set up the slash commands, organise this folder for Claude, or start a new slab project like the starter project.
---

# WISC context setup

WISC keeps the context of Claude Code lean across many sessions. The framework is published openly at
https://github.com/coleam00/context-engineering-intro. The starter project in `templates/slab_project/` of this
kit is a worked example of the layout below.

| Letter | Strategy | Meaning |
|---|---|---|
| W | Write | Keep memory in files, `docs/decisions.md`, `docs/handoff.md`, commit messages |
| I | Isolate | Send a subagent to read long material. It returns three to five bullets, never a dump |
| S | Select | Load only what the task needs, rules by path, one spec at a time |
| C | Compress | At about 50 messages run `/handoff`, then start a fresh session with `/prime` |

## Three tiers of context

**Tier 1, `CLAUDE.md`, always loaded.** The folder map, the standing rules, the commands. Keep it short. If
removing a line would not cause a mistake, remove it.

**Tier 2, `.claude/rules/*.md`, loaded by path.** Each file starts with a `paths:` block. Claude Code loads the
file only when a matching file is touched.

```markdown
---
paths:
  - "my_data/**"
  - "**/*.tsv"
---

# Data files
- Never write into my_data/.
```

**Tier 3, `.claude/docs/*.md`, never loaded by itself.** Long reference, or short pointer files that name the
live source. A file here is read only because something that does load names it. Wire it in three places,
a line in CLAUDE.md, a step in `/prime` that reads the Purpose and When to use lines, and a step in `/handoff`.
Each file starts with this header.

```markdown
# Topic
**Purpose:** one line on what the file covers
**When to use:** the question that sends a subagent here
**Size:** ~N lines
```

Check the Tier 3 folder with the gate script of this skill, from the project folder.

```
python <folder of this skill>/scripts/docs_gate.py .
```

It must end with `RESULT PASS, 5 of 5 checks`. `--self-test` proves that each check fires.

## Mode A, set up a new project

1. Ask what the project is, which files it holds, and who rules the settings.
2. Make the folders.

```
<project>/
  CLAUDE.md
  .claude/commands/    prime.md, plan-feature.md, execute.md, handoff.md, commit.md
  .claude/rules/       one file per kind of file, each with paths:
  .claude/docs/        at least one file, with the header block
  docs/                decisions.md, handoff.md, todo.md
  specs/               written by /plan-feature
```

3. Write CLAUDE.md, the project in three lines, the folder map, the standing rules, the commands, and one line
   that names `.claude/docs/` as Tier 3.
4. Copy the five commands from `commands/` of this kit.
5. Write one rule file per kind of file, each with a `paths:` block.
6. Write one Tier 3 pointer file and run the gate.
7. Seed `docs/decisions.md` with the setup entry, what, why, files, next.

## Mode B, run a session

```
/prime                       start of a session
/plan-feature <name>         a spec before a change of more than an hour
/execute specs/<name>.md     in a fresh session, one spec only
/handoff                     end of a session
/commit                      log a decision, and commit when the folder is a git repository
```

## What goes where

| Content | Where |
|---|---|
| Folder map, standing rules, commands | `CLAUDE.md` |
| Rules for one kind of file | `.claude/rules/<kind>.md` with `paths:` |
| Long reference or a pointer to it | `.claude/docs/<topic>.md` with the header block |
| A plan | `specs/<feature>.md` |
| Decisions with who ruled them | `docs/decisions.md` |
| Where the last session stopped | `docs/handoff.md` |
