# How this skill is written

This note takes `SKILL.md` apart, piece by piece, to show how a skill is built. Claude Code does not read this
note. Only `SKILL.md` is the skill.

## 1. The file and the folder

A skill is a folder with one file named `SKILL.md`. The folder name and the `name` field agree, here
`dfos-first-steps`. A project skill lives in `.claude/skills/<name>/`. A personal skill lives in
`~/.claude/skills/<name>/`. A plugin carries its skills in `skills/<name>/`.

## 2. The frontmatter

The block between the two `---` lines at the top is the frontmatter. It is read before anything else.

| Field | What it does |
|---|---|
| `name` | The name of the skill. Lower case, words joined by hyphens. |
| `description` | The only part Claude Code reads in every session. Claude Code decides from it whether to load the rest. |

The rest of the file loads only when the description matches the request. A short description with the
real words an engineer types works better than a long general one.

## 3. The description and its triggers

The description has two parts. The first sentence says what the skill does. The second part, after
"Use when", lists the phrases that shall load it, for example "run step 1", "read my Luna header",
"fit my C1609 PDF". Write the phrases the engineers actually type. A phrase left out is a request the skill
misses.

## 4. The rules

Rules come first in the body, numbered, one line each. They are the lines Claude Code shall never break.
Each rule names the thing and the action, for example "Never copy a value from `sample/`". A rule with no
concrete object, such as "be careful with data", changes nothing.

## 5. The step table

The table "Order of work" gives each situation, the action and the check. A table is read faster than a
paragraph and leaves no step out. The check column is the part most often missing in a first skill. Without
it Claude Code runs a step and never says whether the answer is right.

## 6. The report format

The last section fixes what the answer looks like. A fixed format makes two runs comparable and keeps the
draft line in every answer.

## 7. Try a change

Change one harmless line and watch the behaviour change. For example, in "Report format", replace
"in a short table" with "as a numbered list". Start a new Claude Code session, ask "run step 1 on the sample",
and compare the answer with the one before. Put the line back afterwards.

## 8. Write your own

1. Make a folder `.claude/skills/<your-skill>/` in your project.
2. Copy the frontmatter of this skill and change `name` and `description`.
3. Write three to five rules, a step table with a check column, and a report format.
4. Start a new session and type one of the trigger phrases. Ask Claude Code which skills it loaded.

## 9. Worked example, adding step 7

Step 7, the 3D view, was added to this skill after the first six steps. Three of the four parts changed, the report format did not.

| Part | What was added |
|---|---|
| `description` | The phrases `show my slab in 3D`, `run step 7` and `fill the viewer tables`, and six became seven |
| Rules | Rule 6, never invent slab geometry, ask for each value of `viewer3d_inputs/` one at a time |
| Order of work | Two rows, step 7 on the sample with its check, and step 7 on the own slab with the tie check |
| Report format | Nothing. The draft line already covers the new step |

The new step brought one new risk, an invented slab outline. The risk became a rule with a concrete object,
and the check column says what a correct run prints. The same four questions extend any skill. Which phrases
call the new step, what may it never do, what does a correct run print, and does the report still hold.