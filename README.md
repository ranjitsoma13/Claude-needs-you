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

Wire it up as shown in [🔌 Wiring](#-wiring), then install the driver: `mpremote mip install ssd1306`. Tested with a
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

## 🛒 Hardware

| Qty | Part | Notes | ~Cost |
|---|---|---|---|
| 1 | **Raspberry Pi Pico** (RP2040) | The plain one. Get a **Pico H** (headers already soldered) if you hate soldering | $4–5 |
| 1 | **Micro-USB cable** | Must carry **data**, not just charge. We've all been there. | $2 |
| 1 | *Optional:* **0.96" I²C OLED, 128×64** | 4 pins: GND, VCC, SCL, SDA. Usually an SSD1306 chip at address `0x3C`. Often sold with no part number, and that's fine. | $3 |
| 4 | *Optional:* **Female-to-female jumper wires** | For the OLED. Female-to-male if your Pico goes in a breadboard. | $1 |

**Total:** about $4 for the light alone, about $10 with the screen. Soldering
irons required: zero (with a Pico H or a Pico that already has header pins).

## 🔌 Wiring

**LED only:** nothing to wire! The LED is built into the Pico. Just plug in
the USB cable. Done. Go get a snack.

**With the screen** (unplug the Pico first, please). Four wires, all near the
USB end of the board. The pin numbers count all 40 pins: 1–20 down the left
side, then 21–40 back *up* the right side.

```
                        ┌───[ USB ]───┐
         GP0   pin 1  ● │             │ ● pin 40  VBUS   ✗ 5V, don't!
         GP1   pin 2  ● │             │ ● pin 39  VSYS   ✗
         GND   pin 3  ● │             │ ● pin 38  GND    ◀──────── GND ─┐
         GP2   pin 4  ● │             │ ● pin 37  3V3_EN ✗              │
         GP3   pin 5  ● │  Raspberry  │ ● pin 36  3V3    ◀── VCC ─┐   │
  ┌───▶  GP4   pin 6  ● │     Pi      │ ● pin 35  ADC_VREF        │   │
  │ ┌─▶  GP5   pin 7  ● │    Pico     │ ● ...                     │   │
  │ │    GND   pin 8  ● │             │                           │   │
  │ │                   │   (LED on   │                           │   │
  │ │                   │   GPIO25)   │                           │   │
  │ │                   └─────────────┘                           │   │
  │ │                                                             │   │
  │ │          ┌──────────────────────────┐                       │   │
  │ │          │  GND   VCC   SCL   SDA   │                       │   │
  │ │          │   ●     ●     ●     ●    │                       │   │
  │ │          │  ┌────────────────────┐  │                       │   │
  │ │          │  │  CLAUDE NEEDS YOU  │  │   0.96" OLED          │   │
  │ │          │  │  Run: npm test     │  │   128×64 SSD1306      │   │
  │ │          │  └────────────────────┘  │                       │   │
  │ │          └───┼─────┼─────┼─────┼────┘                       │   │
  │ │              │     │     │     │                            │   │
  │ │              │     └─────┼─────┼────────────────────────────┘   │
  │ │              └───────────┼─────┼────────────────────────────────┘
  │ └──────────────────────────┘     │
  └──────────────────────────────────┘
```

| OLED pin | Wire to Pico | Pin # | Heads up |
|---|---|---|---|
| **GND** | GND | 38 | Any GND pin works (3, 8, 13, 18, 23, 28, 33, 38) |
| **VCC** | 3V3 (OUT) | 36 | **Not** pin 40 (VBUS) or 39 (VSYS): that's 5V. And not pin 37 either: grounding it switches the Pico off. |
| **SCL** | GP5 | 7 | I²C0 clock |
| **SDA** | GP4 | 6 | I²C0 data |

Double-check VCC and GND before plugging in: swapping them is the one way to
turn your screen into a very small coaster. The pin names are also printed on
the back of the Pico if you want a second opinion.

**Did it work?** After setup, this should print `found: ['0x3c']`:
```bash
mpremote exec "from machine import I2C, Pin; print('found:', [hex(a) for a in I2C(0, sda=Pin(4), scl=Pin(5)).scan()])"
```
`found: []` means a loose wire, or SDA/SCL swapped.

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
