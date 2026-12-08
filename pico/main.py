# Claude light: shows what Claude Code is doing on the Pico's LED
# and, if one is attached, a 128x64 SSD1306 OLED (I2C: SDA=GP4, SCL=GP5).
# The computer sends one letter over USB serial:
#   w = working        -> slow blink,  "Working" + timer
#   a = needs you      -> fast blink,  flashing "CLAUDE NEEDS YOU!"
#   d = done           -> solid on,    "Your turn!" + how long it took
#   o = off            -> LED off, screen off
# Each command is one line. After "a" may come what Claude is asking,
# e.g. "aRun: npm test", which the screen shows under a flashing header.
import sys, select, time, framebuf
from machine import Pin, I2C

led = Pin(25, Pin.OUT)
poll = select.poll()
poll.register(sys.stdin, select.POLLIN)

# The screen is optional: without one, the LED still works.
try:
    import ssd1306
    oled = ssd1306.SSD1306_I2C(128, 64, I2C(0, sda=Pin(4), scl=Pin(5), freq=400000))
except Exception:
    oled = None

# (on_ms, off_ms) for each state; None means steady
PATTERNS = {"w": (600, 600), "a": (100, 100), "d": None, "o": None}
SCREEN_SLEEP_MS = 10 * 60 * 1000   # turn the screen off after 10 min of "your turn" (OLED burn-in)
PAGE_MS = 3000                     # long requests scroll a page at a time
LINES = 5                          # text lines under the header (16 chars each)


def big(s, y, scale=2):
    """Draw text centered at y, scaled up from the built-in 8x8 font."""
    w = len(s) * 8
    fb = framebuf.FrameBuffer(bytearray(w), w, 8, framebuf.MONO_VLSB)
    fb.text(s, 0, 0, 1)
    x0 = (128 - w * scale) // 2
    for yy in range(8):
        for xx in range(w):
            if fb.pixel(xx, yy):
                oled.fill_rect(x0 + xx * scale, y + yy * scale, scale, scale, 1)


def small(s, y):
    oled.text(s, (128 - len(s) * 8) // 2, y)


def wrap(s, width=16):
    """Word-wrap s into lines of at most width chars."""
    lines, cur = [], ""
    for word in s.split(" "):
        while len(word) > width:                  # chop very long words (paths, URLs)
            if cur:
                lines.append(cur); cur = ""
            lines.append(word[:width]); word = word[width:]
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= width:
            cur += " " + word
        else:
            lines.append(cur); cur = word
    if cur:
        lines.append(cur)
    return lines


def pages(lines):
    return (len(lines) + LINES - 1) // LINES


def draw_ask(lines, page, flash):
    """Flashing header bar + one page of what Claude is asking."""
    oled.fill(0)
    oled.fill_rect(0, 0, 128, 10, 0 if flash else 1)
    oled.text("CLAUDE NEEDS YOU", 0, 1, 1 if flash else 0)
    for i, line in enumerate(lines[page * LINES:(page + 1) * LINES]):
        oled.text(line, 0, 14 + i * 10)
    n = pages(lines)
    if n > 1:                                     # page dots, bottom right
        for i in range(n):
            x = 126 - (n - 1 - i) * 4
            oled.fill_rect(x, 62, 2, 2, 1) if i == page else oled.pixel(x, 63, 1)
    oled.show()


def mmss(ms):
    s = ms // 1000
    return "%d:%02d" % (s // 60, s % 60)


def draw(mode, now, work_start, took, ask=None):
    if not oled:
        return
    oled.invert(0)
    if mode == "a" and ask:
        oled.poweron()
        draw_ask(ask, 0, False)
        return
    oled.fill(0)
    if mode == "o":
        oled.show()
        oled.poweroff()
        return
    oled.poweron()
    if mode == "w":
        big("Working", 10)
        dots = "." * (1 + (now // 1000) % 3)
        small("%-3s %s" % (dots, mmss(time.ticks_diff(now, work_start))), 44)
    elif mode == "a":
        big("CLAUDE", 2)
        big("NEEDS", 22)
        big("YOU!", 42)
    elif mode == "d":
        big("Your", 6)
        big("turn!", 26)
        if took is not None:
            small("took " + mmss(took), 52)
    elif mode == "boot":
        big("Claude", 8)
        big("light", 28)
        small("ready", 52)
    oled.show()


mode = "o"
work_start = time.ticks_ms()
took = None
last_blink = last_draw = time.ticks_ms()
flash = False
ask = None       # wrapped lines of what Claude is asking
page = 0
last_page = time.ticks_ms()

# Startup: two quick flashes and a hello on the screen
draw("boot", 0, 0, None)
for _ in range(2):
    led.on(); time.sleep_ms(120); led.off(); time.sleep_ms(120)

while True:
    now = time.ticks_ms()

    if poll.poll(20):
        line = sys.stdin.readline().strip()
        c, text = line[:1], line[1:].strip()
        new_ask = wrap(text) if (c == "a" and text) else None
        if c in PATTERNS and (c != mode or new_ask != ask):
            # Start the timer when work begins; keep it running through "needs you"
            if c == "w" and mode in ("o", "d"):
                work_start = now
            if c == "d" and mode in ("w", "a"):
                took = time.ticks_diff(now, work_start)
            mode = c
            ask = new_ask
            page = 0
            led.value(0 if mode == "o" else 1)
            last_blink = last_draw = last_page = now
            flash = False
            draw(mode, now, work_start, took, ask)

    # LED blink pattern
    p = PATTERNS[mode]
    if p and time.ticks_diff(now, last_blink) >= (p[0] if led.value() else p[1]):
        led.toggle()
        last_blink = now

    # Screen refresh
    if oled:
        since = time.ticks_diff(now, last_draw)
        if mode == "w" and since >= 1000:          # tick the timer
            draw(mode, now, work_start, took)
            last_draw = now
        elif mode == "a" and since >= 400:         # flash
            flash = not flash
            if ask:                                # just the header, so the text stays readable
                if time.ticks_diff(now, last_page) >= PAGE_MS:
                    page = (page + 1) % pages(ask)
                    last_page = now
                draw_ask(ask, page, flash)
            else:                                  # no details: flash the whole screen
                oled.invert(flash)
            last_draw = now
        elif mode == "d" and since >= SCREEN_SLEEP_MS:
            oled.poweroff()
            last_draw = now
