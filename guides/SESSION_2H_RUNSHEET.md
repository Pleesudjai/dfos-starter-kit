# DFOS Starter Kit, 2 hour hands-on, run sheet for Fen

The engineers did `PREPARATION_FOR_ENGINEERS` at home. They work in `Documents\dfos_slab`, a copy of
`templates/slab_project`. Every value below was printed by the programs in the test run of 2026-12-08 on the
synthetic sample. Every result is draft, preview only, not for design.

## Before the session

- [ ] Python 3.11 or newer on the presenter laptop, `pip install mcp` done, `claude --version` prints a version.
- [ ] One key per engineer, sent by email. One spare key in reserve.
- [ ] The repository public at https://github.com/Pleesudjai/dfos-starter-kit. Without Git, Code, then Download ZIP.
- [ ] The presenter copy of `dfos_slab` run once, steps 1 to 7, the morning of the session. The page of step 7
      opened once in the browser of the projector.
- [ ] VS Code font enlarged for the projector. Restart VS Code and the terminal after any install.
- [ ] Remind everyone. The key goes in the terminal, never in the chat.

## Timed blocks, 120 minutes

| Min | Fen shows | Engineers type or say | They should see | If it fails |
|---|---|---|---|---|
| 0 to 10 | Catch up. Who has not finished the preparation | The self check of the preparation, step 7 | `mcp ok`, a Claude Code version, `Status: ✔ Connected`, `placeable: True` | Pair the engineer with a neighbour. Use the fail table of the preparation. |
| 10 to 20 | (a) Key and connector. The key lives in the window only. The connector line was typed in the preparation, step 6, and is typed again only where it is missing | `$env:RD_KEY = "<your key>"`, then `claude mcp add --transport http research-diffusion https://www.research-diffusion.com/mcp --header 'Authorization: Bearer ${RD_KEY}'`, then `claude`, then `/mcp` | `research-diffusion` connected | Key not set in this window. Set it, quit Claude Code, start `claude` again in the same window. |
| 20 to 35 | (b) Open `CLAUDE.md`, then `.claude/rules/dfos.md`. Read the rules, the step table, the expected values. Show the `paths:` block that makes the rule load by folder | Say to Claude: `Which rules in CLAUDE.md stop you from inventing a setting?` | Claude quotes rule 2, "Never invent a setting" | Claude Code started in another folder. Quit, `cd` to `dfos_slab`, start again. |
| 35 to 40 | (c) The session start command | `/prime` | A short state report, and the line `RD_KEY is set` | `RD_KEY is NOT set`. Quit, set the key, start `claude` again. |
| 40 to 60 | (d) Steps 1 to 4 on the sample, through Claude | `Run steps 1 to 4 on the sample with sample/sample_settings.json and compare every value with the expected values in CLAUDE.md.` | Step 1 top file gages Start 0.08, C20 10.2, C2 19.2, End 19.9986 m. Step 2 Luna 9000 mm, grid 9000 mm, straight, worst length error 0.0. Step 4 bottom raw peak 300.0 at 5.2004 m, clean peak 80.6 at 3.5026 m, curvature raw peak 2395.2, clean peak 1103.7, separation 125.0 mm, three bottom crack zones, one labelled | A STOPPED line. Read it aloud, use the fail table of `CLAUDE.md`. HTTP 429 means wait one minute. |
| 60 to 65 | Break | | | |
| 65 to 80 | (e) Open `.claude/skills/dfos-first-steps/SKILL.md`, then `HOW_THIS_SKILL_IS_WRITTEN.md`, then `.claude/agents/dfos-walkthrough-guide.md`. Change one harmless line, in "Report format" replace `in a short table` by `as a numbered list`. Save | Quit Claude Code, start `claude`, then `Run step 1 on the sample and report it.` | The same values as before, now as a numbered list. Then put the line back | No change seen. Check the file was saved and the session restarted. |
| 80 to 95 | (f) Their own file through step 1. Settings come from them, never from Claude | `I put my Luna files in my_data. Make my_settings.json from the template and ask me for every setting of step 1, one by one.` then `Run step 1 on my files with my_settings.json.` | Claude asks for `files.top_header_file`, `files.bottom_header_file`, `header.accept_x_suffix`. Then the checks of each header, `layout` passed | Without own files, skip to (g). `unexpected header layout` means the file is not a `_gages` export. |
| 95 to 105 | (g) Additional features with the key. Step 5 shows a slab section first, a strip of one metre of the invented 150 mm DEMO slab with the card of the synthetic C1609 sample, then the I-section card as the extra example | `Run step 5 on the sample.` then `Run step 5 again with --card TYPE_VI_PS_DEMO.` then `Run step 6 on the sample PDF, pass 1 only.` then `Run step 6 again with --confirm.` If time remains, `Which load points does the service hold? Use dfos_list_load_points.` | Step 5 slab strip b = 1000 mm, h = 150 mm, M_cr = 14.34 kN-m, M_max = 19.26 kN-m. Extra, card TYPE_VI_PS_DEMO, M_cr = 6,788.92 kN-m, M_max = 11,122 kN-m. Step 6 pass 1 route plot, 57 rows, APPROXIMATION, geometry 450, 150, 150, 150 mm. Pass 2 beta_1 2.74188, mu_1 0.360492, fit error 0.431 % of P1, a new draft card id. Load points 15, from i2 to i3 | Step 6 pass 1 is a paid read. One run per engineer. If it is refused, read the refusal aloud and go on. |
| 105 to 115 | (h) The slab in 3D. Step 7 runs on the laptop with no key. On the sample it draws the invented DEMO slab, every value invented. Open `viewer3d_inputs/` and `VIEWER_INPUTS.md`, the four tables `slabs.csv`, `segments.csv`, `grid.csv`, `records.csv`, column names only | `Run step 7 on the sample and give me the path of the page.` Double click `results\sample_settings\viewer3d\index.html`. Move the Step slider to its end, drag to orbit, click a fiber. Then `Fill the tables of viewer3d_inputs for my slab and ask me for each value, one at a time.` | `Step 7, the DEMO slab. Every value of the demo is invented.` and `page written`. The DEMO slab, 150 mm, cables F1_1 and F2_1. At the end of the slider, scan 12 of 12, 150 kN. A click shows the strain against sensor length. Claude asks for one value at a time and writes only what the engineer types | The page is blank. Open it in Chrome or Edge. With the own tables empty, step 7 stops with `STOPPED. The 3D view of the own slab needs geometry ...` and names each table, as intended. |
| 115 to 118 | (i) Close. Write the handoff as the last step. It records the whole session, the 3D view included. What the key gives beyond the folder, the cleaning, curvature, crack zones, moment-curvature, the C1609 fit and the stored slab tests, all on the hosted service | `/handoff` | A new block at the top of `docs/handoff.md` | Nothing written. Ask Claude to write the handoff to `docs/handoff.md`. |
| 118 to 120 | Questions | | | |

## Lines to say

- The folder holds the instructions. The methods stay on the service, behind the key.
- Every number comes from a program run. Claude reports it, it never invents a setting.
- Every result is draft, preview only, not for design.
- The 3D view runs on the laptop. The geometry comes from the engineer, never from Claude.
