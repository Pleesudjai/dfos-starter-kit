"""Shared plumbing of the six step programs. It holds no method and no engineering value.

What it does:
- reads the settings JSON the engineer edits, and stops with the name of every missing setting;
- reads the key from the environment variable RD_KEY, and never prints or writes it;
- connects to the hosted tools over MCP, calls one tool, and stops on a refusal with the message of the server;
- saves each answer as JSON, and each returned figure as PNG, in results/<settings file name>/.
"""
import asyncio
import base64
import json
import os
import sys
from pathlib import Path

URL = "https://www.research-diffusion.com/mcp"
HERE = Path(__file__).resolve().parent
NOTE_SUFFIXES = ("_note", "_source")


def stop(message, code):
    print("STOPPED. " + message)
    sys.exit(code)


def check_python():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # a piped Windows console is not UTF-8
    if sys.version_info < (3, 11):
        stop("Python 3.11 or newer is needed. This is Python %d.%d." % sys.version_info[:2], 1)
    try:
        import mcp  # noqa: F401
    except ImportError:
        stop("The package mcp is not installed. Run:   pip install mcp", 1)


def load_settings(argv):
    """Return (settings dict, path of the settings file, results folder)."""
    if len(argv) < 2:
        stop("Give the settings file.   Example:   python " + Path(argv[0]).name + " my_settings.json", 2)
    path = Path(argv[1]).resolve()
    if not path.exists():
        stop("Settings file not found: " + str(path), 2)
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        stop("The settings file is not valid JSON (line %d, column %d): %s" % (e.lineno, e.colno, e.msg), 2)
    out = HERE / "results" / path.stem
    out.mkdir(parents=True, exist_ok=True)
    return settings, path, out


def value(settings, section, key):
    sec = settings.get(section)
    if not isinstance(sec, dict):
        return None
    return sec.get(key)


def require(settings, needed):
    """needed is a list of (section, key). Stop and name every one that is missing or null."""
    missing = [s + "." + k for s, k in needed if value(settings, s, k) is None]
    if missing:
        stop("These settings are missing or empty in the settings file. The engineer must supply each one, "
             "the program has no default:\n  " + "\n  ".join(missing), 2)


def section(settings, name):
    """A settings section without its _note and _source keys."""
    sec = settings.get(name) or {}
    return {k: v for k, v in sec.items() if not k.endswith(NOTE_SUFFIXES)}


def data_file(settings_path, name):
    """A file named in the settings, relative to the folder of the settings file."""
    p = Path(name)
    if not p.is_absolute():
        p = settings_path.parent / p
    if not p.exists():
        stop("File not found: " + str(p), 2)
    return p


def get_key():
    key = os.environ.get("RD_KEY", "").strip()
    if not key:
        stop("The key is not set. In PowerShell type   $env:RD_KEY = \"<your key>\"   in this same window "
             "(in bash   export RD_KEY=\"<your key>\"  ), then run the program again.", 3)
    return key


def save_json(out, name, obj):
    p = out / name
    p.write_text(json.dumps(obj, indent=1), encoding="utf-8")
    return p


def save_figures(out, prefix, answer):
    written = []
    for name, uri in (answer.get("figures") or {}).items():
        if isinstance(uri, str) and uri.startswith("data:image/png;base64,"):
            p = out / (prefix + "_" + name + ".png")
            p.write_bytes(base64.b64decode(uri.split(",", 1)[1]))
            written.append(p)
    return written


def _http_status(exc):
    """Find an HTTP status code inside a (possibly grouped) exception."""
    stack = [exc]
    while stack:
        e = stack.pop()
        resp = getattr(e, "response", None)
        if resp is not None and getattr(resp, "status_code", None):
            return resp.status_code
        stack.extend(getattr(e, "exceptions", []) or [])
        if e.__cause__:
            stack.append(e.__cause__)
        if e.__context__:
            stack.append(e.__context__)
    return None


def _first_message(exc):
    stack = [exc]
    while stack:
        e = stack.pop()
        subs = getattr(e, "exceptions", None)
        if subs:
            stack.extend(subs)
            continue
        return type(e).__name__ + ": " + str(e)
    return str(exc)


def run_calls(key, work):
    """Open one session and run work(call). call(tool, args) returns the answer as a dict."""
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client
    from mcp.shared._httpx_utils import create_mcp_http_client

    class Refused(Exception):
        pass

    async def main():
        headers = {"Authorization": "Bearer " + key}
        async with create_mcp_http_client(headers=headers) as client, \
                streamable_http_client(URL, http_client=client) as streams:
            async with ClientSession(streams[0], streams[1]) as s:
                await s.initialize()

                async def call(tool, args):
                    res = await s.call_tool(tool, args)
                    text = res.content[0].text if res.content else ""
                    try:
                        ans = json.loads(text)
                    except (json.JSONDecodeError, TypeError):
                        raise Refused(tool + " answered without JSON: " + str(text)[:400])
                    if getattr(res, "isError", False) or (isinstance(ans, dict) and "error" in ans):
                        msg = ans.get("error", text) if isinstance(ans, dict) else text
                        raise Refused(tool + " refused: " + str(msg))
                    return ans

                return await work(call)

    try:
        return asyncio.run(main())
    except SystemExit:
        raise
    except BaseException as exc:  # noqa: BLE001, the message is shown and the program stops
        refused = _find(exc, Refused)
        if refused is not None:
            stop(str(refused), 4)
        status = _http_status(exc)
        if status == 401:
            stop("The server refused the key (HTTP 401 Unauthorized). Check the key in RD_KEY with the group, "
                 "then run the program again.", 4)
        if status == 429:
            stop("Too many requests (HTTP 429). Wait one minute, then run the program again.", 4)
        if status:
            stop("The server answered HTTP %d. %s" % (status, _first_message(exc)), 4)
        stop("Could not reach " + URL + ". " + _first_message(exc), 4)


def _find(exc, kind):
    stack = [exc]
    while stack:
        e = stack.pop()
        if isinstance(e, kind):
            return e
        stack.extend(getattr(e, "exceptions", []) or [])
    return None
