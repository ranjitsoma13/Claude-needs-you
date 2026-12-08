#!/bin/sh
# Sends Claude Code's status to the Pico "Claude light".
# Usage (from a Claude Code hook): claude-light.sh w|a|d|o
#   w = working, a = needs you, d = done, o = off
# For "a", it reads the hook's JSON from stdin and also sends a short
# description of what Claude is asking, e.g. "Bash: npm test".
# Silent no-op when the Pico isn't plugged in, so hooks never fail or hang.
exec python3 -c '
import glob, json, os, re, signal, sys, termios, time, tty

state = sys.argv[1] if len(sys.argv) > 1 else "o"
try:
    data = json.load(sys.stdin)
except Exception:
    data = {}

STAMP = os.path.expanduser("~/.cache/claude-light-permission")

def describe(d):
    """Short, human description of what Claude needs."""
    event = d.get("hook_event_name", "")
    if event == "PermissionRequest":
        tool, inp = d.get("tool_name", ""), d.get("tool_input") or {}
        if tool == "Bash":
            return "Run: " + inp.get("command", "")
        if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit", "Read"):
            path = inp.get("file_path") or inp.get("notebook_path") or ""
            return tool + ": " + os.path.basename(path)
        if tool == "WebFetch":
            return "Fetch: " + re.sub(r"^https?://", "", inp.get("url", ""))
        if tool == "WebSearch":
            return "Search: " + inp.get("query", "")
        if tool == "AskUserQuestion":
            qs = inp.get("questions") or [{}]
            return "Q: " + qs[0].get("question", "")
        if tool.startswith("mcp__"):
            return "Use: " + tool.split("__")[-1].replace("_", " ")
        return "Use: " + tool
    if event == "Notification":
        kind = d.get("notification_type", "")
        # The PermissionRequest hook already sent the details; skip the generic repeat.
        if kind == "permission_prompt":
            try:
                if time.time() - os.path.getmtime(STAMP) < 60:
                    return None
            except OSError:
                pass
        if kind == "idle_prompt":
            return "Waiting for your reply"
        return d.get("message", "")
    return ""

text = ""
if state == "a":
    text = describe(data)
    if text is None:
        sys.exit(0)
    if data.get("hook_event_name") == "PermissionRequest":
        os.makedirs(os.path.dirname(STAMP), exist_ok=True)
        open(STAMP, "w").close()

# Plain printable ASCII only (the screen font), one line, not too long
text = re.sub(r"\s+", " ", text)
text = "".join(c for c in text if 32 <= ord(c) < 127)[:160]

devs = sorted(glob.glob("/dev/serial/by-id/usb-MicroPython_*"))
if not devs:
    sys.exit(0)
signal.alarm(2)   # never let a stuck port hang Claude
try:
    fd = os.open(devs[0], os.O_WRONLY | os.O_NOCTTY | os.O_NONBLOCK)
    tty.setraw(fd)
    os.write(fd, (state + text + "\n").encode())
    os.close(fd)
except Exception:
    pass
' "$1"
