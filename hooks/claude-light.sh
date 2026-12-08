#!/bin/sh
# Sends Claude Code's status to the Pico "Claude light".
# Usage: claude-light.sh w|a|d|o   (working / needs you / done / off)
# Silent no-op when the Pico isn't plugged in, so hooks never fail or hang.
cat >/dev/null 2>&1   # drain hook JSON from stdin
DEV=$(ls /dev/serial/by-id/usb-MicroPython_* 2>/dev/null | head -1)
[ -n "$DEV" ] || exit 0
timeout 1 sh -c "stty -F '$DEV' raw -echo 2>/dev/null; printf '%s' '$1' > '$DEV'" 2>/dev/null
exit 0
