# CLAUDE.md, fiber optic strain starter project

Always loaded. A map and the standing rules. Detail lives in `docs/`, `.claude/rules/` and `.claude/docs/`.

## What this project is

- Slab: <name, thickness, plan size>. Fill in for your own slab.
- Fibers: <cables, channel, length>. Fill in for your own slab.
- Who rules the settings: <name>. Fill in.

This folder walks an engineer through a fiber optic (DFOS, Luna ODiSI) strain workflow on the files of the engineer.
The methods run on a hosted MCP server, `research-diffusion`, at https://www.research-diffusion.com/mcp.
The folder holds no method code. It holds six calling programs, a seventh program that draws a 3D page on the
laptop, a settings template and a synthetic sample.
The fiber optic tools of the server carry the prefix `dfos_`. The section and C1609 tools carry the prefix `preview_`.

## Folder map

```
step1_read_header.py ... step6_fit_c1609_pdf.py   the six step programs, each calls one hosted tool chain
step7_view_3d.py            the 3D view, runs on the laptop, no key, nothing sent
viewer3d/                   the page writer, the viewer files and the invented demo slab, display only
viewer3d_inputs/            the slab tables of the 3D view, empty, filled by the engineer
VIEWER_INPUTS.md            every column of those tables, with unit and source
dfos_common.py              shared connection code, no method inside
my_settings_TEMPLATE.json   every setting, null, with a note beside each
my_data/                    the files of the engineer, never edited
sample/                     synthetic files and their example settings, measured on nothing
results/                    made by the programs, one subfolder per settings file
docs/                       handoff.md, decisions.md, todo.md
.claude/rules/              rules that load by folder
.claude/docs/               reference that never loads by itself
```

## Rules that always hold

1. **The key.** The key is read from the environment variable `RD_KEY`. Never print it, echo it, write it to a
   file, put it in a command line, or show it in a reply. Never ask the engineer to paste it into the chat.
   If a program says the key is not set, tell the engineer to type `$env:RD_KEY = "<your key>"` in the terminal.
2. **Never invent a setting.** Every setting comes from the engineer. Never fill in a setting, never propose a
   value as a default, and never copy a value from `sample/` into `my_settings.json`. When a setting is missing,
   ask the engineer for it, and say what the `_note` beside it in `my_settings_TEMPLATE.json` says.
   The values in `sample/` are example inputs for the synthetic files, not recommendations.
3. **Large files go through the programs.** Never pass a Luna header, an ODiSI scan or a PDF as a pasted tool
   argument. Never shorten, retype or edit a data file. Run the step program. It reads the file from disk and sends it.
4. **Results are draft.** Every result is draft, not verified and not stamped by the author. Preview only, not
   for design. Say so when reporting a result.
5. **Report only what the tool answered.** Quote numbers from the printed summary or the saved JSON in `results/`.
   Do not add a cause, an interpretation or a guess the tool did not give. When unsure, say so.
6. **Files stay here.** Do not move, rename or delete anything in `my_data/` or `sample/`.
7. **One paid read at a time.** Step 6 without `--confirm` asks the server to read a PDF, and each read is charged
   to the key. Run it once per PDF. Ask the engineer before a second read.
8. **Never invent slab geometry.** The slab outline, the thickness, the grid positions, the sensor lengths of a run
   and the fiber heights in `viewer3d_inputs/` come from the engineer, one value at a time, with the document each
   value is taken from. A value read from an answer of step 2 is shown to the engineer and written only after the
   engineer confirms it. Never copy a value from the demo of step 7.

## The steps, in order

Run each program from this folder, with the settings file as its argument. Answers go to
`results/<settings file name>/`. Steps 2 to 4 read the answers of the step before.

| Step | Program | Hosted tool | Settings it needs |
|---|---|---|---|
| 1. Read the Luna header | `python step1_read_header.py <settings>.json` | `dfos_luna_header` | `files.top_header_file`, `files.bottom_header_file`, `header.accept_x_suffix` |
| 2. Place the fiber on the plan | `python step2_place_fiber.py <settings>.json` | `dfos_place_fiber` | `placement.grid_pitch_mm`, `placement.long_leg_min_mm`, `placement.leg_length_tolerance`, `placement.apply_rules_1_2` |
| 3. Walk the fiber | `python step3_walk.py <settings>.json` | `dfos_walk` | none, it reads the answer of step 2 |
| 4. Process a top and bottom pair | `python step4_process_pair.py <settings>.json` | `dfos_process_profile_pair` | `files.odisi_scan_file`, every key of `line` and `processing`, optional keys of `optional` |
| 5. Moment-curvature of a section | `python step5_universal_hrc.py <settings>.json`, and as an extra example `--card <server card id>` | `preview_universal_hrc_from_card` or `preview_universal_hrc` | one of `universal_hrc.draft_card_id` with `universal_hrc.section`, or `universal_hrc.server_card` |
| 6. Fit a C1609 plot from a PDF | `python step6_fit_c1609_pdf.py <settings>.json`, then the same with `--confirm` | `preview_c1609_record_from_pdf`, then `preview_c1609_fit_from_sheet`, `preview_job_status`, `preview_c1609_report` | `c1609.pdf_file`, then `c1609.E`, `c1609.xi`, `c1609.eps_cy`, `c1609.eps_cu`, and `c1609_geometry.*` only where the sheet prints no value |
| 7. See the slab in 3D | `python step7_view_3d.py <settings>.json`, or with `--demo` | none, it runs on the laptop with no key | the tables of `viewer3d_inputs/` and `line.*`, it reads the answer of step 4. With no `viewer3d_inputs/` beside the settings file it draws the invented demo slab |

Steps 1 to 3 take one face alone when the face is added, for example `python step1_read_header.py my_settings.json top`.
Step 5 lists the draft cards of the key with `python step5_universal_hrc.py <settings>.json --list`.
The sample of step 5 names the draft card that step 6 saved on the synthetic C1609 plot of the sample. If step 5
refuses that card, run step 6 on the sample first and give the engineer the card id it prints.
On the sample, the settings file is `sample/sample_settings.json`. On the files of the engineer it is `my_settings.json`,
made by copying `my_settings_TEMPLATE.json` and filling in every null with values the engineer gives.

## What to check after each step

Use only these checks. They are stated by the tools.

**Step 1, header.** The check `layout` shall read passed. A wrong layout returns "unexpected header layout". The
fix is to use the header of a `_gages` export. The tool reads the face from the TOP or BOT word of the tare name.
If the tare name has neither, ask the engineer whether to set `header.send_face_from_file_key` to true.
Each named gage has a kind and a sensor length. `placeable` shall be true. A fiber with no grid node is not placed.

**Step 2, placement.** Only the named grid gages are locked to the plan. A long leg is straight when its Luna length
and grid length differ by no more than `leg_length_tolerance`. Beyond it, the leg is flagged and listed under
`beyond_tolerance`. A leg shorter than `long_leg_min_mm` is a turn leg and is not checked.

**Step 3, walk.** The lead before the first named gage and the tail after the last are not placed on the slab.
Each leg gives its direction, its run, and its Luna length against its grid length.

**Step 4, profile pair.** Raw strain is returned beside clean strain. Compare raw with clean before naming a peak
a crack. Curvature is (bottom strain minus top strain) / separation, sagging positive, in 1e-6 per m. Crack
widths are computed from fiber strain, not measured on site. Moment is returned only from a moment-curvature
table the engineer gives. No tool states a temperature compensation. Read the `tool note` lines.

**Step 5, moment-curvature.** The printed `material characterized` line and the card status say what the material
is. A draft card stays a draft. The envelope is saved as a CSV. Plot every point joined in order, never a subset.

**Step 6, C1609 fit.** Pass 1 proposes a record and fits nothing. A record digitized from a plot is labelled
APPROXIMATION. The engineer checks the record before pass 2. The four held values are typed by the engineer.
The fit table gives each parameter with its identification status, `identified`, `mapped` or `held`.

**Step 7, 3D view.** The program prints the path of `index.html`. Open it with a double click, it works offline.
On the own slab, the tie check line of each fiber shall read the same number found and agree. The page shall show
the slab, each fiber on its face, and the strain drawn along each fiber. Clean shows the clean strain of step 4,
Raw the raw strain. Clicking a fiber shows its strain against sensor length. On the demo, the title reads DEMO slab,
every value invented, and Clean is greyed out, because the kit holds no cleaning.

## Expected values on the sample

On `sample/sample_settings.json` the programs print these values. They are synthetic, measured on nothing.
- Step 1: named gages Start 0.08, C20 10.2, C2 19.2, End 19.9986 m on the top file. Bottom file C2 1.0, C20 10.0 m.
- Step 2: each fiber one long leg, Luna 9000 mm, grid 9000 mm, straight, worst length error 0.0.
- Step 4: bottom raw peak 300.0 at 5.2004 m, clean peak 80.6 at 3.5026 m. Top raw min -62.1, clean min -60.0.
  Curvature raw peak 2395.2, clean peak 1103.7, separation 125.0 mm. Three bottom crack zones, one labelled.
- Step 5: slab strip b = 1000 mm, h = 150 mm, draft card c1609-draft-21a242fec6f1205bf7c7fe7e, material
  characterized False, cracking moment M_cr = 14.34 kN-m, peak moment M_max = 19.26 kN-m, 367 points
  returned. The thickness is the invented DEMO slab of step 7 and the width a strip of one metre, synthetic,
  measured on nothing. Extra run `--card TYPE_VI_PS_DEMO`, the synthetic I-section card of the server,
  M_cr = 6,788.92 kN-m, M_max = 11,122 kN-m.
- Step 6, pass 1: route plot, 57 rows, APPROXIMATION, largest load 38.52 kN at 0.0615 mm, geometry L = 450,
  b = 150, h = 150, S2 = 150 mm printed on the sheet.
- Step 6, pass 2: beta_1 2.74188, sigma_cr_MPa 3.80603, mu_1 0.360492, mu_2 0.3209, mu_3 0.218856, fit error
  RMS 166.1 N = 0.431 % of P1. A new draft card id is printed on every run.
- Step 7: the line `Step 7, the DEMO slab. Every value of the demo is invented.` and the path
  `results/sample_settings/viewer3d/index.html`. The sample holds no slab outline and no thickness. It is not drawn.
If a value differs, stop and tell the engineer. Do not go on to the files of the engineer.

## Questions on the stored slab tests

The other `dfos_` tools answer questions on the slab tests the service holds, by load point and load step:
`dfos_list_load_points`, `dfos_list_steps`, `dfos_data_status`, `dfos_first_bottom_crack`, `dfos_crack_zones`,
`dfos_curvature`, `dfos_strain_profile`, `dfos_fiber_map`, and `dfos_walk` with a point. Their arguments are short,
for example `{"point": "i3"}`, and the agent may call them directly. They return raw strain with no filter.

## When something fails

| Symptom | Message | Fix |
|---|---|---|
| Key not set | `STOPPED. The key is not set.` | Type `$env:RD_KEY = "<your key>"` in the same terminal. |
| Wrong key | `STOPPED. The server refused the key (HTTP 401 Unauthorized).` | Check the key with the group. |
| Setting missing | `STOPPED. These settings are missing or empty ...` with the names | Ask the engineer for each named setting. |
| Step order | `STOPPED. The answer of step 1 ... is missing` | Run the step before it first. |
| Several scan rows | `STOPPED. The scan file holds N scan rows` | Ask the engineer which row, then set `line.scan_row`. |
| Too many requests | `STOPPED. Too many requests (HTTP 429).` | Wait one minute, then run the step again. |
| Tool refused | `STOPPED. dfos_... refused: <message>` or `preview_... refused` | Read the message to the engineer. It names the fix. |
| Connector not connected | `claude mcp get research-diffusion` does not show `Status: ✔ Connected` | Set the key in this same window, then the check line again. |
| Wrong folder | `STOPPED. Settings file not found` | `cd $HOME\Documents\dfos_slab` |
| 3D tables empty | `STOPPED. The 3D view of the own slab needs geometry ...` with the tables and values | Ask the engineer for each named value, one at a time, as `VIEWER_INPUTS.md` says. Or run step 7 with `--demo`. |
| 3D tie check | `STOPPED. The step 4 positions of the ... fiber do not tie to its sensor length` | Ask the engineer to check `line.bottom_sensor_range`, `line.top_sensor_range` and `line.top_direction`. |

## Context management

- `/prime` at the start of a session, `/handoff` at the end, `/commit` to log a decision in `docs/decisions.md`.
- Tier 3 is `.claude/docs/`. It never loads by itself. Send a subagent there for the list of hosted tools each
  program calls, or read `.claude/docs/hosted-tools.md` when a question names a tool.
