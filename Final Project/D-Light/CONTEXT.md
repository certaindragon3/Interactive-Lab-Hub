# D-Light

A light badge measures the daylight a person gets; a desk sunflower "eats" that light and reacts. This glossary covers the badge, the sunflower and the add-on modules built around them.

## Language

### Daylight

**Bright minute**:
A minute in which the badge measured 1,000 lux or more, counted the sunflower's way (time to the next sample, gaps capped).
_Avoid_: sunny minute, sun minute

**Sun Goal**:
The fixed daily threshold of 30 bright minutes. Reaching it is what makes the flower "happy" on light alone.
_Avoid_: target, quota, promise (the promise is a separate, user-chosen number)

**Promise**:
A per-day number of bright minutes the person commits to on the web page or the knob; it can differ from the Sun Goal.

**Dock**:
Snapping the badge onto the flower's magnetic USB-C cable, after which the bridge uploads its new records.
_Avoid_: sync (sync is the HTTP upload that follows a dock or a demo day)

### Devices

**Sunflower**:
The desk flower on its own Pi: servos, face OLED, proximity sensors, knob, speaker, and the web flower server.
_Avoid_: flower Pi (when you mean the program), plant

**Care Controller**:
The handheld second Pi (hostname jarvis) with the Qwiic joystick and a colour Mini PiTFT, used to water, re-soil and pet the Sunflower over the network; it also hosts the Rhythm Round.
_Avoid_: remote, jarvis (the hostname, not the role)

### Rhythm game

**Rhythm Round**:
One play of the joystick rhythm game, from countdown to result screen.
_Avoid_: game session, level

**Unlock**:
The first moment on a given day that today's bright minutes reach the Sun Goal; it starts one Rhythm Round by itself. Only one Unlock per day.
_Avoid_: trigger (trigger is the code that detects the Unlock)

**Replay**:
A Rhythm Round started by pressing the joystick button on a day whose Sun Goal is already reached.

**Forced Round**:
A Rhythm Round started by hand (the `game` command or the CLI's `--force`), ignoring the Sun Goal. For development and demos only.

**Chart**:
The timed list of arrows (direction and beat time) that goes with one song.
_Avoid_: beatmap, level, map

**Judgement**:
The verdict on one arrow: Perfect, Good or Miss.

**Grade**:
The letter (S, A, B, C) a Rhythm Round ends with, from its accuracy.
