---
description: WISC feature planning, a written spec before any change
argument-hint: <feature-name>
---
# /plan-feature, plan before changing anything (WISC)

Argument: the feature name.

1. Clarify with the engineer the inputs, the outputs, the success check, the scope and the files touched.
2. Research in a subagent when a file is long. The subagent returns three to five bullets, never a file dump.
3. Write specs/<feature-name>.md with the sections
   What and why, Inputs, Outputs and success check, Steps in order, Open questions, Out of scope, How to undo.
4. Review the spec with the engineer before any change.
5. Hand off with "fresh session, then /execute specs/<feature-name>.md".

A feature here changes instructions, settings or calling programs. A method change is a request to the group.
