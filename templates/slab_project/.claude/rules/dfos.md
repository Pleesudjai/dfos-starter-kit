---
paths:
  - "my_data/**"
  - "sample/**"
  - "**/*.tsv"
  - "**/*.pdf"
  - "*settings*.json"
  - "viewer3d_inputs/**"
---

# Data files and settings

Loads only when a Luna file, a PDF, a sample file or a settings file is opened.

- A Luna channel exports two files. `_full` holds the strain of every gage at every scan. `_gages` holds the named
  key points at their sensor length. Step 1 needs the header of a `_gages` export.
- Never write into `my_data/` or `sample/`. Never shorten, retype or edit a data file. The step programs send it.
- Every value in `my_settings.json` comes from the engineer, one question at a time. Read the `_note` beside the
  setting in `my_settings_TEMPLATE.json` and say it to the engineer. Never copy a value from `sample/`.
- A value read from a PDF by the server is a proposal. The engineer confirms the record before step 6 runs with
  `--confirm`. The four held values E, xi, eps_cy and eps_cu are never read from a sheet.
- Quote the raw peak beside the clean peak for any fiber under a load.
- The tables of `viewer3d_inputs/` hold slab geometry. Every value comes from the engineer with the document it was
  taken from. Never invent an outline, a thickness, a grid position or a fiber height.
