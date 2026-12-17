# Serial connect-flow check

A fake CH340 board (`fakeserial.js`) streams sketch-format lines into the live
site, then `run.py` clicks through USB Sensor, Arduino, touching the pads,
refresh, and touching again, printing the Signal Source panel, leads-off
banner and hint at each step.

    python3 run.py https://ecgv.stream/ old           # old sketch: '!' while pads are off
    python3 run.py https://ecgv.stream/ new           # current sketch: value,flag always
    python3 run.py https://ecgv.stream/ new glitch    # plus a FramingError right after each open

"Hz measured" reads low in headless Chrome because the fake's timers are
throttled; compare it with `sent`, not with 125.
