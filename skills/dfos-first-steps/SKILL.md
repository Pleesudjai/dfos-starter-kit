---
name: dfos-first-steps
description: Walk an engineer through the seven step programs of the DFOS starter project and the hosted dfos_ and preview_ tools, on the synthetic sample first and then on the files of the engineer. Use when the engineer says run step 1, read my Luna header, place my fiber, process my scan, run the sample, check the expected values, make my settings file, moment-curvature of a slab section or a card, fit my C1609 PDF, show my slab in 3D, run step 7, fill the viewer tables, or asks a question on the stored slab tests such as the load points or the first bottom crack.
---

# DFOS first steps

The methods run on the hosted server `research-diffusion`. This skill runs the calling programs of the
starter project and reports what they print. It holds no method.

## Rules

1. The key lives in `RD_KEY`. Never print it, never ask for it in the chat, never write it in a file.
2. Never invent a setting. Ask the engineer for each missing setting, one at a time, and read the `_note`
   beside it in `my_settings_TEMPLATE.json`. Never copy a value from `sample/`.
3. Large files go through the programs. Never paste a header, a scan or a PDF into a tool argument.
4. Every result is draft, preview only, not for design. Say so in every report.
5. Report only what the tool answered. Quote the printed summary. Add no cause and no guess.
6. Never invent slab geometry. Ask for each value of `viewer3d_inputs/`, one at a time, as `VIEWER_INPUTS.md` says.

## Order of work

| When | Do | Check |
|---|---|---|
| First time | Run steps 1 to 4 on `sample/sample_settings.json` | Every value against "Expected values on the sample" in CLAUDE.md. Stop on a difference. |
| Own files | Copy `my_settings_TEMPLATE.json` to `my_settings.json`, then ask for each null | The program names every setting still missing. |
| Steps 1 to 4 | `python step<N>_<name>.py my_settings.json` in order | The checks of each step in CLAUDE.md. |
| Step 5 | `python step5_universal_hrc.py <settings>.json` for the slab section, `--card TYPE_VI_PS_DEMO` for the extra I-section, or `--list` first | The card status and the `material characterized` line. |
| Step 6 | Pass 1 without `--confirm`. The engineer checks the record. Pass 2 with `--confirm` | One paid read per PDF. Ask before a second read. |
| Step 7, the sample | `python step7_view_3d.py sample/sample_settings.json`, no key | The DEMO line, every value invented. Give the path of `index.html`. |
| Step 7, own slab | Fill `viewer3d_inputs/` with the engineer, one value at a time, then `python step7_view_3d.py my_settings.json` | The tie check of each fiber, found equals agree. |
| A question on the stored slab tests | Call the `dfos_` tool directly, for example `dfos_list_load_points` | Quote the answer. It is raw strain with no filter. |

## Report format

Name the step, the settings file, and the printed values in a short table. End with the line
"Draft, preview only, not for design." When a program stops, quote the STOPPED line and the fix from the
table "When something fails" in CLAUDE.md.
