---
description: WISC end of session summary, written for a clean handoff
---
# /handoff, end of session (WISC)

Write a new block at the top of docs/handoff.md so a fresh session continues with no clarifying questions.

- Completed this session
- Current state, working, in progress or broken
- Next steps in priority order, each tagged ENGINEER or AGENT
- Settings given by the engineer this session, with the name of the setting. Never a key.
- Dead ends to avoid
- Open questions
- Commands, every one run and confirmed, with the folder it ran from
- Files changed

Target under 60 lines.

## Honesty gate

Every number in the handoff comes from a printed summary or a saved answer in `results/` of this session.
If no program ran this session, say so plainly. Every result is draft, preview only, not for design.

## Executability gate, run it, do not read it

1. Every backticked path in the handoff must exist. Check it with a command, not by eye.
2. The first next step must run as written, from the folder the handoff names.

## Actor gate

A step that needs a setting, a file or a judgement from the engineer is an ENGINEER step. Say at the top of the
list which is the highest step an agent can start alone.

## Rules

Before finishing, add any new convention found this session to the matching file in `.claude/rules/`.
