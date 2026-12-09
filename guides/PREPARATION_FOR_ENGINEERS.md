# DFOS Starter Kit, preparation before the session

Mobasher group, Arizona State University

Do these steps on your own laptop before the session. They take about 30 minutes. At the end, a two minute
self check proves you are ready. Your key arrives by email. Keep that email open.

## 1. Install the programs

| # | Do this | You should see |
|---|---|---|
| 1 | Install **Visual Studio Code** from https://code.visualstudio.com. Accept the defaults. | VS Code opens. |
| 2 | In VS Code, open Extensions (the four squares on the left bar). Search **Claude Code**. Install the one published by Anthropic. | A Claude icon on the left bar. |
| 3 | Click the Claude icon and sign in with your Claude account. | A chat panel that answers. |
| 4 | Install **Python 3.11 or newer** from https://www.python.org/downloads. On the first screen of the installer, tick **Add python.exe to PATH**. | The installer ends with "Setup was successful". |
| 5 | Install **Git for Windows** from https://git-scm.com/download/win. Accept the defaults. Claude Code uses it on Windows, and it downloads the folder. | The installer ends without an error. |
| 6 | Close VS Code and open it again, so it finds Python and Git. | |

Node is not needed.

## 2. Open a terminal in VS Code

Choose **Terminal**, then **New Terminal** in the top menu. A panel opens at the bottom. It is a PowerShell
window. Every line in grey below is typed there, then Enter.

## 3. Install the command line tools

1. The connection package of the step programs.

   ```
   pip install mcp
   ```

   It ends with a line that starts with `Successfully installed`, or says `Requirement already satisfied`.

2. Claude Code for the terminal.

   ```
   irm https://claude.ai/install.ps1 | iex
   ```

   Close the terminal, open a new one, and type `claude --version`. It prints a version number.

## 4. Get the folder

```
cd $HOME\Documents
git clone https://github.com/Pleesudjai/dfos-starter-kit.git
Copy-Item -Recurse dfos-starter-kit\templates\slab_project dfos_slab
```

Without Git, open https://github.com/Pleesudjai/dfos-starter-kit, choose **Code**, then **Download ZIP**.
Unzip it into Documents and copy the folder `templates\slab_project` to `Documents\dfos_slab`.

In VS Code choose **File**, **Open Folder**, and open `Documents\dfos_slab`. Then open a new terminal.

## 5. Set your key

Your key is personal. It lives in the terminal window only.

```
$env:RD_KEY = "<your key>"
```

Type your key between the quotes, copied from the email. Do it again in every new terminal window.
**Never paste the key into the chat with Claude, and never save it in a file of the folder.**

## 6. Connect Claude to the Research Diffusion service

The hosted methods are reached through one connector, named `research-diffusion`. Its address is
https://www.research-diffusion.com/mcp. In the terminal of `dfos_slab`, with the key set, type this as one line.

```
claude mcp add --transport http research-diffusion https://www.research-diffusion.com/mcp --header 'Authorization: Bearer ${RD_KEY}'
```

It answers `Added HTTP MCP server research-diffusion`. The line stores the name `RD_KEY`, not the key itself.
The address shows an error when opened in a browser. That is expected, it answers only to Claude with a key.

## 7. Self check, two minutes

In the terminal of `dfos_slab`, with the key set, type these lines one by one.

| Type | You should see |
|---|---|
| `python --version` | `Python 3.11` or a higher number |
| `python -c "import mcp; print('mcp ok')"` | `mcp ok` |
| `claude --version` | a version number followed by `(Claude Code)` |
| `claude mcp get research-diffusion` | `Status: ✔ Connected` |
| `python step1_read_header.py sample/sample_settings.json` | `Step 1, top file: sending 210099 characters, the whole file`, a line `named gage C20 ... sensor length 10.2 m`, and `placeable: True` twice |

If all five agree, you are ready. The last line has used your key with the hosted service. The answer is a
synthetic sample, measured on nothing.

## 8. If it fails

| You see | Do this |
|---|---|
| `python` is not recognized | Python is not on the PATH. Run the Python installer again, choose Modify, tick Add python.exe to PATH, then restart VS Code. |
| `pip` is not recognized | Type `python -m pip install mcp` instead. |
| `STOPPED. The package mcp is not installed.` | Type `python -m pip install mcp`. |
| `STOPPED. Python 3.11 or newer is needed.` | Install Python 3.11 or newer, then restart VS Code. |
| `claude` is not recognized | Close every terminal, open a new one, try again. If it persists, run the install line of step 3 again. |
| `git` is not recognized | Install Git for Windows, restart VS Code. Or use the zip. |
| `STOPPED. The key is not set.` | Set the key in this same window, step 5. |
| The connector is not `Connected` | Set the key in this same window, step 5, then type the check line again. |
| `STOPPED. The server refused the key (HTTP 401 Unauthorized).` | The key is mistyped. Copy it again from the email, with no space at either end. |
| `STOPPED. Settings file not found` | The terminal is not in `dfos_slab`. Type `cd $HOME\Documents\dfos_slab`. |
| Anything else | Write down the STOPPED line and bring it to the session. |
