# 🚨 Claude needs you

> *A $4 microcontroller that taps you on the shoulder when your AI is stuck.*

You asked Claude to refactor the whole codebase. You went to get coffee.
You came back 20 minutes later to find... it had been politely waiting
for you to click **Allow** since minute two. ☕😐

Never again. **Claude needs you** turns a Raspberry Pi Pico into a tiny
desk beacon that tells you, from across the room, exactly what Claude Code
is up to.

## 💡 The LED speaks

| The light does... | Claude is... | You should... |
|---|---|---|
| 🐢 **Slow blink** | Working hard, thinking deep thoughts | Stretch. Hydrate. Pretend to be busy. |
| ⚡ **Fast blink** | Stuck: needs an approval or an answer | Drop the donut. Go. |
| 🟢 **Solid on** | Done! Your turn | Admire its work (and check it) |
| ⚫ **Off** | Session closed | Go home |

It's like a lighthouse, but for agents. Or a pager, but from 1997. In a good way.

## 📺 Optional: the tiny screen

Got one of those little 4-pin OLED displays (GND, VCC, SCL, SDA) lying around
with no manual? Plug it in and the light learns to talk:

| State | Screen says |
|---|---|
| 🐢 Working | **Working** + a ticking timer |
| ⚡ Needs you | **CLAUDE NEEDS YOU** flashing, plus *what* it's asking (see below) |
| 🟢 Done | **Your turn!** + how long Claude took |
| ⚫ Off | Screen goes dark |

When Claude asks for permission, the screen tells you exactly what for, so
you can decide whether to sprint back to your desk or finish your sandwich:

```
┌────────────────┐
│CLAUDE NEEDS YOU│  ← flashes
│Run: npm test   │
│                │
└────────────────┘
```

| Claude wants to... | Screen shows |
|---|---|
| Run a command | `Run: npm test` |
| Edit a file | `Edit: main.py` |
| Fetch a page | `Fetch: docs.python.org/...` |
| Ask you a question | `Q: Which board do you have?` |
| Use some other tool | `Use: <tool name>` |
| Just... wait for you | `Waiting for your reply` |

Long requests page through 5 lines at a time, with little dots in the corner.

The screen turns itself off after 10 minutes of "Your turn!", because OLEDs
remember things they stare at too long (burn-in), and so would you.

**Wiring** (Pico unplugged, please):

| Display | Pico pin |
|---|---|
| GND | pin 38 (GND) |
| VCC | pin 36 (3V3 OUT), *not* the 5V pins! |
| SDA | pin 6 (GP4) |
| SCL | pin 7 (GP5) |

Then install the driver: `mpremote mip install ssd1306`. Tested with a
128×64 SSD1306 screen at I²C address `0x3C`. No screen? No problem: the LED
works on its own.

## 🧠 How it works (the 10-second version)

```
 Claude Code ──hook──▶ claude-light.sh ──USB serial──▶ Pico ──▶ 💡
   "I'm stuck!"          sends "a"                   blinks fast
```

Claude Code [hooks](https://docs.claude.com/en/docs/claude-code/hooks) fire
when things happen: you send a prompt, a tool finishes, Claude needs permission
(`PermissionRequest`, which also says *what* it wants to do), Claude stops. Each hook runs `hooks/claude-light.sh`, which whispers a
single letter down the USB cable:

| Letter | Means |
|---|---|
| `w` | working |
| `a` | attention! |
| `d` | done |
| `o` | off |

For `a`, the script tacks on a short description, like `aRun: npm test`.
`pico/main.py` listens for those lines and blinks the onboard LED (and draws the screen) to match.
That's it. That's the whole trick. No cloud, no app, no account. Just one letter and an LED.

## 🛒 Shopping list

- 1× Raspberry Pi Pico (the plain one, ~$4)
- 1× micro-USB cable that does **data**, not just charging (we've all been there)
- *Optional:* 1× 0.96" 128×64 I²C OLED (SSD1306, ~$3) and 4 jumper wires
- 0× soldering irons. Zero!

## 🔧 Setup (Linux, ~10 minutes)

**1. Give the Pico a brain.** Hold the **BOOTSEL** button, plug it in, and
drag the [MicroPython firmware](https://micropython.org/download/RPI_PICO/)
`.uf2` onto the `RPI-RP2` drive that appears. It reboots on its own. Magic.

**2. Teach it to blink on command.**
```bash
pip install --user mpremote
mpremote cp pico/main.py :main.py && mpremote reset
```
Two quick flashes = "Hello, I am ready to serve." 👋

**3. Install the messenger.**
```bash
mkdir -p ~/.claude/hooks
cp hooks/claude-light.sh ~/.claude/hooks/
chmod +x ~/.claude/hooks/claude-light.sh
```
(Your user needs serial-port access; on most distros that means the `dialout` group.)

**4. Wire up the hooks.** Merge the `hooks` section of
[`hooks/settings-snippet.json`](hooks/settings-snippet.json) into
`~/.claude/settings.json`, then start a fresh Claude Code session.

**5. Poke it.**
```bash
echo | ~/.claude/hooks/claude-light.sh a
```
Frantic blinking? 🎉 You did it.

## 🤔 FAQ nobody asked

**What if the Pico isn't plugged in?**
The script notices, shrugs, and does nothing. Claude never waits on it, never errors.

**I run five Claude sessions at once. Which one does the light show?**
Whichever one spoke last. It's a single LED, not air traffic control.

**I have a Pico W.**
Its LED lives behind the Wi-Fi chip. Flash the `RPI_PICO_W` firmware and
change `Pin(25, Pin.OUT)` to `Pin("LED", Pin.OUT)` in `main.py`.

**My board has an LED that's always on and never blinks.**
That's a power LED on a clone board. Look for the *other* LED. 😉

**Can it be fancier?**
Absolutely. Swap in an RGB LED for colors, add a buzzer for *maximum
urgency*, or put a button on it that... no wait, don't let it click
**Allow** for you. Some things a human should still do.

## 🗺️ Ideas for v2

- 🌈 RGB LED: green = done, yellow = working, red = needs you
- 🔊 A tiny buzzer for when you *really* wandered off
- ✅ ~~A small OLED~~ Done!
- ✅ ~~Show *what* Claude is asking~~ Done!
- 👆 A button to say "I saw it" and quiet the flashing

---

Built in one evening by a human and Claude, who now keeps an eye on itself.
Tested on a Raspberry Pi Pico (RP2040) running MicroPython v1.29.0.
