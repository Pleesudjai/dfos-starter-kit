# Hosted tools called by this folder
**Purpose:** which hosted tool each step program calls, and where its answer is saved.
**When to use:** a question names a hosted tool, or asks which program to run for a task.
**Size:** ~32 lines

---

The programs hold no method. Each one reads the settings, sends one request chain and saves the answer.
The tool descriptions live on the server. Ask Claude Code to list the tools of `research-diffusion` for the full text.

| Program | Hosted tools, in order | Answer files in `results/<settings name>/` |
|---|---|---|
| `step1_read_header.py` | `dfos_luna_header` | `step1_header_top.json`, `step1_header_bottom.json` |
| `step2_place_fiber.py` | `dfos_place_fiber` | `step2_placed_top.json`, `step2_placed_bottom.json` |
| `step3_walk.py` | `dfos_walk` | `step3_walk_top.json`, `step3_walk_bottom.json` |
| `step4_process_pair.py` | `dfos_process_profile_pair` | `step4_pair.json`, `step4_<name>.png` |
| `step5_universal_hrc.py` | `preview_universal_hrc` or `preview_universal_hrc_from_card`, `preview_cards_list` with `--list` | `step5_uhrc.json`, `step5_envelope.csv`, `step5_section.svg`, `step5_cards.json`, with `--card` the same names starting step5_card_ |
| `step6_fit_c1609_pdf.py` | `preview_c1609_record_from_pdf`, then with `--confirm` `preview_c1609_fit_from_sheet`, `preview_job_status`, `preview_c1609_report` | `step6_record_read.json`, `step6_fit.json`, `step6_report.md`, `step6_report.html`, `step6_fig_<name>.svg` |
| `step7_view_3d.py` | none. It runs on the laptop with no key and sends nothing. It reads `step4_pair.json` and the tables of `viewer3d_inputs/` | index.html and its files in the folder viewer3d, the demo tables in viewer3d, folder inputs |

Tools with short arguments, called by Claude Code directly through the connector, need no program.
`dfos_list_load_points`, `dfos_list_steps`, `dfos_data_status`, `dfos_first_bottom_crack`, `dfos_crack_zones`,
`dfos_curvature`, `dfos_strain_profile` and `dfos_fiber_map` answer on the slab tests the service holds.
`preview_cards_list`, `preview_card_get` and `preview_card_report` answer on the draft cards of the key.

Per key the server accepts 120 calls per minute. Step 6 polls the fit job every 2 s.
Every answer of a `preview_` tool is DRAFT, preview only, not for design.
