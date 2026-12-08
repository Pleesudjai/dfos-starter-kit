---
description: WISC, log the decision, then git commit when the folder is a git repository
---
# /commit, log the work and the decisions (WISC)

0. FIRST run `git rev-parse --show-toplevel`. If it fails, or the top level is the home folder or a cloud sync
   folder, this folder is NOT a git project. Do step 1 only, skip step 2, and say "no git repo here, decision
   logged only". Never run `git init` or `git add -A` over a cloud sync folder.
1. Append to docs/decisions.md:
   ## [date], [title]
   **What:** ...  **Why:** ...  **Ruled by:** ...  **Files:** ...  **Next:** ...
   A setting chosen by the engineer is written with the name of the engineer as the one who ruled it.
2. Git commit, type feat, fix, docs, data, test or chore. Never commit `my_settings.json`, `my_data/`, `results/`
   or any file with a key. If CLAUDE.md, `.claude/rules/` or `.claude/commands/` changed, add a `Context:` line
   to the body that says which instruction changed and why.
3. If a new convention was found, update the matching file in `.claude/rules/`.
