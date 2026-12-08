---
description: WISC implementation, a clean build from one spec file
argument-hint: <spec-file-path>
---
# /execute, build from a spec (WISC)

Argument: the spec file path.

1. Read CLAUDE.md and the named spec file only. Rules in `.claude/rules/` load by path as files are touched.
2. Run the sample first, steps 1 to 4 on `sample/sample_settings.json`, and compare with the expected values in
   CLAUDE.md. Stop if a value differs.
3. Make the changes in the order of the spec. Tick each step as it is done.
4. Report a blocker within five minutes of being stuck.
5. Run the sample again, then /commit.
