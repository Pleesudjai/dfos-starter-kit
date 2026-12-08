---
description: WISC session start, load the project context and report the state
---
# /prime, session start (WISC)

1. Read CLAUDE.md.
2. Read docs/decisions.md, docs/handoff.md and docs/todo.md, if present.
3. List the top level of the folder, two levels deep. Name the subfolders of `results/`, one per settings file run.
4. Check the key without showing it. Run
   `python -c "import os; print('RD_KEY is set' if os.environ.get('RD_KEY') else 'RD_KEY is NOT set')"`
   and report the line it prints. Never print the value.
5. Tier 3. Read only the Purpose and When to use lines of each file in `.claude/docs/`. Keep the headers, not the files.
6. If the folder is a git repository, run `git log --oneline -10`. Otherwise say there is no git history.

Report in under 200 words: what is done, what is in progress, the next task, the blockers.
Do NOT preload `.claude/rules/`. Path matching loads them when a matching file is touched.
If the folder has no CLAUDE.md and no docs/, say so and offer the `wisc-setup` skill.
