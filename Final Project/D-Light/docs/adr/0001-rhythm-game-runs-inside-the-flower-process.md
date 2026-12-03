---
status: superseded by ADR-0002
---

# (Superseded) The rhythm game runs inside the flower's process, as one more wrapper layer

The joystick, the OLED, the servos, the proximity sensors and the knob all share one I2C bus, and most of them sit behind a TCA9548A mux whose channel must be switched before every transfer. The flower's main loop switches it about 20 times a second. A second process that also switched the mux would corrupt both sides' reads, and the flower has the only screen (the 128×32 face OLED) and owns the speaker's timing. So the game does not run as its own service: `flower_rhythm.py` loads the team's `flower_plus.py` and extends its class, the same way `flower_plus.py` extends `flower_demo.py`, and draws on the face OLED while the main loop is paused for a Rhythm Round.

To keep it modular, the game core (`dlight_rhythm`) imports nothing from the flower and no hardware library; only `flower_rhythm.py` knows about the flower. Integrating with later team features means changing that one file, or the service's `ExecStart`, not the game.

## Considered options

- **Separate process with its own screen** (HDMI, a browser page, a second OLED on the mux): rejected. A browser page puts Wi-Fi jitter between the joystick and the picture; a second OLED behind the mux has the same cross-process race. A second OLED is still supported, but drawn from inside the flower's process.
- **Editing the team's `app.py`**: rejected. Their files stay untouched, as with every other wrapper.

## Consequences

- During a Rhythm Round (about a minute) the flower stops tracking people and does not redraw its face; badge uploads still arrive and are handled afterwards.
- The joystick must be read through the flower's own I2C objects (Blinka + `adafruit_tca9548a`), not through SparkFun's `qwiic_joystick` library, which opens the bus separately and bypasses the lock.
- Voice and music both go through PipeWire and mix; the round waits for the flower's own reaction to finish speaking before it starts.

## Superseded

Written on December 2, 2026 on the belief that the joystick sat on the flower's I2C bus. It does not: the joystick, a colour Mini PiTFT and (to be plugged in) a speaker are on a second Pi, jarvis, the team's care controller. See ADR-0002.
