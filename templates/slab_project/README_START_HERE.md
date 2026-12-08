# Start here

This folder runs a fiber optic strain workflow on your own Luna files. Your files stay on your laptop.
The methods run on the hosted service at https://www.research-diffusion.com/mcp. You need your personal key.
Every result is draft, not stamped, and not for design.

## 1. Open the folder and set your key

1. In Visual Studio Code, choose File, Open Folder, and open this folder.
2. Open a terminal with Terminal, New Terminal. It is a PowerShell window.
3. Put your key in this window. Type it between the quotes.

   ```
   $env:RD_KEY = "<your key>"
   ```

   The key lives in this window only. Do it again in each new window. Never paste the key into the chat,
   and never save it in a file of this folder.

## 2. Connect Claude to the Research Diffusion service, once

The hosted methods are reached through one connector, named `research-diffusion`. Its address is
https://www.research-diffusion.com/mcp. In the terminal of this folder, with the key set, type this as one line,
with the single quotes exactly as written.

```
claude mcp add --transport http research-diffusion https://www.research-diffusion.com/mcp --header 'Authorization: Bearer ${RD_KEY}'
```

It answers `Added HTTP MCP server research-diffusion`. The line stores the name `RD_KEY`, not the key itself.
The address shows an error when opened in a browser. That is expected, it answers only to Claude with a key.

## 3. Self check, two minutes

In the terminal of this folder, with the key set, type these lines one by one.

| Type | You should see |
|---|---|
| `python --version` | `Python 3.11` or a higher number |
| `python -c "import mcp; print('mcp ok')"` | `mcp ok` |
| `claude --version` | a version number followed by `(Claude Code)` |
| `claude mcp get research-diffusion` | `Status: ✔ Connected` |
| `python step1_read_header.py sample/sample_settings.json` | `Step 1, top file: sending 210099 characters, the whole file`, a line `named gage C20 ... sensor length 10.2 m`, and `placeable: True` twice |

If all five agree, you are ready. The last line has used your key with the hosted service. The answer is a
synthetic sample, measured on nothing.

## 4. Start Claude Code

In the same terminal type `claude`, then `/mcp`. `research-diffusion` shall show as connected. If it does not,
check that RD_KEY is set in this window, then quit Claude Code and start it again in the same window.
Then type `/prime`.

## 5. Your settings

Copy `my_settings_TEMPLATE.json` to `my_settings.json`. Every value in it is empty. You supply each one.
Nothing has a default. A program stops and names any setting that is still empty. Put your files in `my_data`.

## 6. Sentences to type to Claude Code

On the sample first.

1. `Run step 1 on the sample with sample/sample_settings.json and list the named gages with their sensor length.`
2. `Run steps 2 and 3 on the sample and tell me whether every long leg passes the leg length check.`
3. `Run step 4 on the sample and compare the raw and clean peaks of the bottom fiber with the expected values in CLAUDE.md.`

Then on your own files.

4. `I put my Luna files in my_data. Make my_settings.json from the template and ask me for every setting, one by one.`
5. `Run step 1 on my files with my_settings.json and tell me what the checks of each header say.`
6. `Run steps 2, 3 and 4 on my files, then show me the crack zones, the curvature and the figures in results.`

With the key, beyond the fiber steps.

7. `Run step 5 on the sample and give me the cracking moment and the peak moment it prints.`
8. `Run step 6 on the sample PDF, pass 1 only, and show me the record it proposes.`
9. `Which load points does the service hold? Use dfos_list_load_points.`

## 7. See your slab in 3D

Step 7 runs on your laptop. It needs no key and sends nothing. It writes one page that opens offline.

The demo first. The sample holds no slab outline and no thickness, and step 7 then draws an invented demo slab.
Every value of the demo is invented.

```
python step7_view_3d.py sample/sample_settings.json
```

Open `results/sample_settings/viewer3d/index.html` with a double click. Drag to orbit, click a fiber for its strain
against sensor length.

Then your own slab, after step 4 has run on your files.

1. Say to Claude `Fill the tables of viewer3d_inputs for my slab and ask me for each value, one at a time.`
2. Give each value from your drawing, your as-built survey or your Luna header. `VIEWER_INPUTS.md` explains every
   column, with its unit and where it comes from. Nothing has a default.
3. Run step 7 on your settings.

   ```
   python step7_view_3d.py my_settings.json
   ```

   While a table is empty, step 7 stops and names every table and value still missing.
4. Open `results/my_settings/viewer3d/index.html`. Raw and Clean switch between the raw and the clean strain of step 4.

## 8. If it fails

| You see | Do this |
|---|---|
| `python` is not recognized | Python is not on the PATH. Run the Python installer again, choose Modify, tick Add python.exe to PATH, then restart VS Code. |
| `pip` is not recognized | Type `python -m pip install mcp` instead. |
| `STOPPED. The package mcp is not installed.` | Type `python -m pip install mcp`. |
| `STOPPED. Python 3.11 or newer is needed.` | Install Python 3.11 or newer, then restart VS Code. |
| `claude` is not recognized | Close every terminal, open a new one, try again. If it persists, run the install line `irm https://claude.ai/install.ps1 \| iex` again. |
| `git` is not recognized | Install Git for Windows, restart VS Code. Or use the zip. |
| `STOPPED. The key is not set.` | Set the key in this same window, section 1. |
| The connector is not `Connected` | Set the key in this same window, section 1, then type the check line again. |
| `STOPPED. The server refused the key (HTTP 401 Unauthorized).` | The key is mistyped. Copy it again from the email, with no space at either end. |
| `STOPPED. Settings file not found` | The terminal is not in `dfos_slab`. Type `cd $HOME\Documents\dfos_slab`. |
| `STOPPED. These settings are missing or empty in the settings file.` | Give each named setting. |
| `STOPPED. The 3D view of the own slab needs geometry ...` | Fill the named tables and values, section 7. |
| Anything else | Write down the STOPPED line and bring it to the session. |
