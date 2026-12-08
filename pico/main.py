# Claude light: shows what Claude Code is doing on the Pico's LED.
# The computer sends one letter over USB serial:
#   w = working        -> slow blink
#   a = needs you      -> fast blink (approval or question waiting)
#   d = done           -> solid on (your turn)
#   o = off
import sys, select, time
from machine import Pin

led = Pin(25, Pin.OUT)
poll = select.poll()
poll.register(sys.stdin, select.POLLIN)

# (on_ms, off_ms) for each state; None means steady
PATTERNS = {"w": (600, 600), "a": (100, 100), "d": None, "o": None}
mode = "o"

# Two quick flashes at startup so you know the light is ready
for _ in range(2):
    led.on(); time.sleep_ms(120); led.off(); time.sleep_ms(120)

last = time.ticks_ms()
while True:
    if poll.poll(20):
        c = sys.stdin.read(1)
        if c in PATTERNS:
            mode = c
            last = time.ticks_ms()
            if mode == "d":
                led.on()
            elif mode == "o":
                led.off()
            else:
                led.on()
    p = PATTERNS[mode]
    if p:
        on_ms, off_ms = p
        if time.ticks_diff(time.ticks_ms(), last) >= (on_ms if led.value() else off_ms):
            led.toggle()
            last = time.ticks_ms()
