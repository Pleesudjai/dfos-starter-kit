# DFOS Starter Kit

A Claude Code starter kit for distributed fiber optic sensing (DFOS, Luna ODiSI) on concrete slabs, by the
Mobasher group, Arizona State University. It shows a way of working with Claude Code, a `CLAUDE.md`, rules that
load by folder, session commands, a skill and an agent, all as plain files to read and change.

The engineering methods do not live in this repository. They run on the hosted service at
https://www.research-diffusion.com/mcp, behind a personal key. The step programs here read the files of the
engineer, send them to the service with the key, and save the answers. Every answer is draft, preview only,
not for design. The last step draws the slab, the fibers and their strain in 3D on the laptop, with no key.

## Let Claude do the preparation with you

The folder `guides/` holds the two sheets of the session, each as a PDF and as a markdown file.

| File | What it is |
|---|---|
| `guides/PREPARATION_FOR_ENGINEERS.pdf` | Install, key, connector and the five line self check, before the session. |
| `guides/SESSION_2H_RUNSHEET.pdf` | The two hour session, block by block, with the values the sample prints. |

Open Claude Code in any folder, attach or point to the preparation sheet, and type the request below. Claude then
runs the steps one at a time and stops at each step that needs the engineer, such as the personal key.

```
Read guides/PREPARATION_FOR_ENGINEERS.pdf and take me through it one step at a time.
Run each command for me, show me the output, and wait for my OK before the next step.
Never ask me to paste my key in the chat. Tell me where to type it myself.
```

## What is in the kit

| Item | What it is |
|---|---|
| `commands/` | Five session commands. `/prime` starts a session, `/handoff` ends it, `/plan-feature` and `/execute` plan and build one change, `/commit` logs a decision. |
| `skills/wisc-setup/` | How to set up the same layout in a new project, with a gate script for the Tier 3 folder. |
| `skills/dfos-first-steps/` | A short teaching skill that walks an engineer through the step programs. `HOW_THIS_SKILL_IS_WRITTEN.md` beside it explains each part. |
| `agents/dfos-walkthrough-guide.md` | A short teaching agent that wraps the skill. |
| `guides/` | The preparation sheet and the run sheet of the session, as PDF and markdown. Claude can read them and do the steps with the engineer. |
| `jelgava3_i3_sample/` | Measured records of one field test point, two strain files cut to every 100th scan, the cable and test point plan as a PDF and the cable map tables. See its `README.md`. |
| `templates/slab_project/` | The starter project. Copy it, open it in VS Code, and work in it. |

Inside `templates/slab_project/`:

| Item | What it is |
|---|---|
| `CLAUDE.md` | Instructions Claude Code reads in this folder, the rules, the steps, the checks, the expected values. |
| `README_START_HERE.md` | The same steps for the engineer, from the key to the 3D view. |
| `.claude/rules/dfos.md` | A rule that loads when a data, settings or 3D table file is opened. |
| `.claude/docs/hosted-tools.md` | Which hosted tool each program calls. Read on demand. |
| `.claude/commands/`, `.claude/skills/`, `.claude/agents/` | Copies of the kit commands, skill and agent, to read and change in the project. |
| `docs/` | `handoff.md`, `decisions.md`, `todo.md`. |
| `step1_read_header.py` to `step6_fit_c1609_pdf.py` | Six step programs. Each calls the hosted tools with the key. |
| `step7_view_3d.py` | The 3D view. Runs on the laptop, no key, nothing sent. |
| `viewer3d/` | The page writer, the viewer files and an invented demo slab. Display only, no method inside. |
| `viewer3d_inputs/` | The slab tables of the 3D view, column names only, filled by the engineer. |
| `VIEWER_INPUTS.md` | Every column of those tables, with its unit and where it comes from on site. |
| `dfos_common.py` | Shared connection code. No method inside. |
| `my_settings_TEMPLATE.json` | Every setting, null, with a note beside each. Nothing has a default. |
| `my_data/` | The files of the engineer. |
| `sample/` | Synthetic Luna files, a SYNTHETIC C1609 plot PDF and their example settings. Measured on nothing. |

## Free in the folder, and with the key

| Free, in this repository | On the hosted service, with the key |
|---|---|
| The instruction files, rules, commands, skills, agent | Reading a Luna header, placing a fiber, the walk of a fiber |
| The step programs that send files and save answers | Cleaning, spike rules, gap refill, filtering of strain |
| The settings template and the synthetic sample | Curvature, crack zones and moment from fiber strain |
| The 3D view of step 7, drawn on the laptop | Moment-curvature of a section (Universal HRC) |
| | Reading a C1609 PDF and the inverse fit of a C1609 record |
| | Questions on the stored slab tests, by load point and load step |

## Install

1. Visual Studio Code from https://code.visualstudio.com, with the Claude Code extension published by Anthropic,
   signed in with the Claude account.
2. Python 3.11 or newer from https://www.python.org/downloads. On the first screen of the installer, tick
   **Add python.exe to PATH**.
3. Git for Windows from https://git-scm.com/download/win. Node is not needed.
4. In a terminal of VS Code, the connection package of the step programs, then Claude Code for the terminal.

   ```
   pip install mcp
   irm https://claude.ai/install.ps1 | iex
   ```

5. Get this repository and copy the starter project.

   ```
   cd $HOME\Documents
   git clone https://github.com/Pleesudjai/dfos-starter-kit.git
   Copy-Item -Recurse dfos-starter-kit\templates\slab_project dfos_slab
   ```

   Without Git, open https://github.com/Pleesudjai/dfos-starter-kit, choose **Code**, then **Download ZIP**.
   Unzip it into Documents and copy the folder `templates\slab_project` to `Documents\dfos_slab`.
6. Optional, the commands, skills and agent as a plugin, inside Claude Code.

   ```
   /plugin marketplace add Pleesudjai/dfos-starter-kit
   /plugin install dfos-starter-kit@dfos-starter-kit
   ```

   Restart Claude Code. The starter project carries its own copies, and it works without the plugin.

## Set the key

Each engineer has a personal key. It lives in the terminal window only. Never paste it into the chat and never
save it in a file of the repository.

PowerShell, the default terminal of VS Code on Windows.

```
$env:RD_KEY = "<your key>"
```

bash.

```
export RD_KEY="<your key>"
```

Set it again in each new terminal window.

## Connect Claude to the Research Diffusion service, once

The hosted methods are reached through one connector, named `research-diffusion`. Its address is
https://www.research-diffusion.com/mcp. In the terminal of `dfos_slab`, with the key set, type this as one line,
with the single quotes as written.

```
claude mcp add --transport http research-diffusion https://www.research-diffusion.com/mcp --header 'Authorization: Bearer ${RD_KEY}'
```

It answers `Added HTTP MCP server research-diffusion`. The line stores the name `RD_KEY`, not the key itself.
The address shows an error when opened in a browser. That is expected, it answers only to Claude with a key.

## Self check, two minutes

In the terminal of `dfos_slab`, with the key set, type these lines one by one.

| Type | You should see |
|---|---|
| `python --version` | `Python 3.11` or a higher number |
| `python -c "import mcp; print('mcp ok')"` | `mcp ok` |
| `claude --version` | a version number followed by `(Claude Code)` |
| `claude mcp get research-diffusion` | `Status: ✔ Connected` |
| `python step1_read_header.py sample/sample_settings.json` | `Step 1, top file: sending 210099 characters, the whole file`, a line `named gage C20 ... sensor length 10.2 m`, and `placeable: True` twice |

If all five agree, the laptop is ready.

## First run, on the sample

From inside `dfos_slab`.

```
python step1_read_header.py sample/sample_settings.json
python step2_place_fiber.py sample/sample_settings.json
python step3_walk.py sample/sample_settings.json
python step4_process_pair.py sample/sample_settings.json
```

Compare the printed values with "Expected values on the sample" in `CLAUDE.md`. With `RD_KEY` unset, every
program stops with `STOPPED. The key is not set.`

## See the slab in 3D

```
python step7_view_3d.py sample/sample_settings.json
```

Step 7 needs no key and sends nothing. The sample holds no slab outline and no thickness, and step 7 then draws an
invented demo slab. Every value of the demo is invented. Open `results/sample_settings/viewer3d/index.html` with a
double click. It works offline. For the own slab, fill the tables of `viewer3d_inputs/` as `VIEWER_INPUTS.md` says,
after step 4 has run on the own files, then run step 7 on `my_settings.json`.

## If it fails

| You see | Do this |
|---|---|
| `python` is not recognized | Python is not on the PATH. Run the Python installer again, choose Modify, tick Add python.exe to PATH, then restart VS Code. |
| `pip` is not recognized | Type `python -m pip install mcp` instead. |
| `STOPPED. The package mcp is not installed.` | Type `python -m pip install mcp`. |
| `STOPPED. Python 3.11 or newer is needed.` | Install Python 3.11 or newer, then restart VS Code. |
| `claude` is not recognized | Close every terminal, open a new one, try again. If it persists, run the install line again. |
| `git` is not recognized | Install Git for Windows, restart VS Code. Or use Code, Download ZIP. |
| `STOPPED. The key is not set.` | Set the key in this same window. |
| The connector is not `Connected` | Set the key in this same window, then type the check line again. |
| `STOPPED. The server refused the key (HTTP 401 Unauthorized).` | The key is mistyped. Copy it again, with no space at either end. |
| `STOPPED. Settings file not found` | The terminal is not in `dfos_slab`. Type `cd $HOME\Documents\dfos_slab`. |
| `STOPPED. The 3D view of the own slab needs geometry ...` | Fill the named tables and values of `viewer3d_inputs/`. |
| Anything else | Write down the STOPPED line. |

## Third party

The 3D view ships three.js 0.147.0 under the MIT licence, in `templates/slab_project/viewer3d/vendor/`, with its
`LICENSE`, `VENDOR.md` and `SHA256SUMS` unchanged.

## Credit

Mobasher group, Arizona State University. The WISC layout follows the framework published at
https://github.com/coleam00/context-engineering-intro. The 3D viewer comes from the dfos-digital-twin skill of the
group.
