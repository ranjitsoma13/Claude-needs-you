# Claude light: shows what Claude Code is doing on the Pico's LED
# and, if one is attached, a 128x64 SSD1306 OLED (I2C: SDA=GP4, SCL=GP5).
# The computer sends one letter over USB serial:
#   w = working        -> slow blink,  "Working" + timer
#   a = needs you      -> fast blink,  flashing "CLAUDE NEEDS YOU!"
#   d = done           -> solid on,    "Your turn!" + how long it took
#   o = off            -> LED off, screen off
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


def mmss(ms):
    s = ms // 1000
    return "%d:%02d" % (s // 60, s % 60)


def draw(mode, now, work_start, took):
    if not oled:
        return
    oled.invert(0)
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

# Startup: two quick flashes and a hello on the screen
draw("boot", 0, 0, None)
for _ in range(2):
    led.on(); time.sleep_ms(120); led.off(); time.sleep_ms(120)

while True:
    now = time.ticks_ms()

    if poll.poll(20):
        c = sys.stdin.read(1)
        if c in PATTERNS and c != mode:
            # Start the timer when work begins; keep it running through "needs you"
            if c == "w" and mode in ("o", "d"):
                work_start = now
            if c == "d" and mode in ("w", "a"):
                took = time.ticks_diff(now, work_start)
            mode = c
            led.value(0 if mode == "o" else 1)
            last_blink = last_draw = now
            flash = False
            draw(mode, now, work_start, took)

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
        elif mode == "a" and since >= 400:         # flash black/white
            flash = not flash
            oled.invert(flash)
            last_draw = now
        elif mode == "d" and since >= SCREEN_SLEEP_MS:
            oled.poweroff()
            last_draw = now
