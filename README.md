# Claude needs you

A Raspberry Pi Pico LED that shows what Claude Code is doing, so you can step away while an agent works and glance at the light.

| LED | Meaning |
|---|---|
| Slow blink | Claude is working |
| Fast blink | Claude needs you (approval, question, or waiting) |
| Solid on | Claude finished — your turn |
| Off | Session closed |

## How it works

Claude Code [hooks](https://docs.claude.com/en/docs/claude-code/hooks) run `hooks/claude-light.sh`, which writes one letter (`w`, `a`, `d`, `o`) to the Pico over USB serial. `pico/main.py` reads it and sets the blink pattern on the onboard LED (GPIO25). If the Pico isn't plugged in, the script does nothing.

## Setup (Linux)

1. Flash [MicroPython for the Pico](https://micropython.org/download/RPI_PICO/) (hold BOOTSEL, plug in, copy the `.uf2` to the `RPI-RP2` drive).
2. Copy the firmware to the board:
   ```bash
   pip install --user mpremote
   mpremote cp pico/main.py :main.py && mpremote reset
   ```
   The LED flashes twice when it's ready.
3. Install the hook script:
   ```bash
   mkdir -p ~/.claude/hooks
   cp hooks/claude-light.sh ~/.claude/hooks/ && chmod +x ~/.claude/hooks/claude-light.sh
   ```
   Your user needs access to the serial port (on most distros, the `dialout` group).
4. Merge the `hooks` section of `hooks/settings-snippet.json` into `~/.claude/settings.json`, then start a new Claude Code session.

Test by hand: `echo | ~/.claude/hooks/claude-light.sh a` (fast blink).

## Notes

- Tested on a Raspberry Pi Pico (RP2040) with MicroPython v1.29.0. A Pico W drives its LED through the Wi-Fi chip, so it needs `Pin("LED")` and the `RPI_PICO_W` firmware.
- With several Claude sessions open, the light shows whichever changed status last.
