---
linear: SUN-12
---

# Demo mode for the show

Three things a visitor can do in a minute, without waiting for a real day of sunlight.

| Action | What happens |
| --- | --- |
| Hold **D1** until the badge says `DEMO SUNNY`, then dock | The flower acts out a sunny day: "Yum, sunshine!" |
| Hold **D2** until the badge says `DEMO DARK`, then dock | The flower acts out a day without bright light: "So hungry..." |
| Shine a UV torch on the docked badge | The flower jumps for joy. Off the dock, the torch does nothing. |

**Written and tested on a computer only (November 30, 2026). Not yet on the badge, the Pi or the flower.** See [Not verified](#not-verified).

## What is real and what is not

Say this when showing it.

- **The two buttons choose the outcome.** No sensor is involved. The badge's screen says `DEMO` the whole time, the bridge prints `DEMO`, and the flower's log says "Generated data, not from the badge".
- **The UV torch is live.** The badge's UV sensor reads the light and the flower reacts to that reading.
- **Stored records are never changed.** A demo dock uploads nothing and leaves the upload memory alone, so the real records go up at the next dock without a demo day.

## How it works

```
badge (long press) --demo=sunny--> bridge (badge_dock.py --loop --demo) --POST /demo--> flower_demo.py --> sunflower
badge (docked)     --UV 0..n----->  bridge decides "torch"              --POST /demo--> jubilant routine
```

- **Badge.** A 2-second hold on D1 or D2 sets a demo day. It is kept in sleep memory, so a reset drops it. While it is set, the badge stays awake with `DEMO` on the screen, so the dock is noticed at once. Holding the same button again cancels; the other button switches. Not docked within 10 minutes, it is dropped. From sleep the hold is nearer 3 seconds, because the badge has to start up first: hold until the screen changes.
- **Bridge.** On a dock it reads `demo=` from the badge's `STATUS` line. With a demo day it asks the wrapper for that day and sends `DEMO DONE`. Then it keeps the port open, sends `WATCH ON` every 10 seconds, and reads `UV <raw>` lines, four a second. Three readings in a row at or above `--uv-threshold` count as a torch. It reacts once per pass of the torch, at most every 10 seconds.
- **Wrapper.** [`flower_demo.py`](flower_demo.py) starts the teammates' program unchanged and adds the commands `demo sunny`, `demo dark` and `joy`, plus a small HTTP endpoint on port 8766 for the bridge (this computer only). None of their files is edited. "Sunny" is their own demo day. "Dark" is a day of office light made here, because their darkest demo day still has 12 bright minutes.

## Install (after the check-off)

Badge, mounted at `/Volumes/CIRCUITPY`, from `badge/firmware/`. `code.py` goes last, because the badge restarts when it changes:

```bash
cp dlight_demo.py check_console.py /Volumes/CIRCUITPY/ && cp code.py /Volumes/CIRCUITPY/
```

Stored records survive this; the record layout is unchanged.

Pi, into `~/dlight_badge/`: `badge_dock.py`, `demo/flower_demo.py`, `demo/start_demo.sh`, `demo/stop_flower.sh`.

## Run

Start the flower through the wrapper. It uses its own data folder, `~/dlight_badge/demo_data`:

```bash
~/dlight_badge/start_demo.sh
```

Start the bridge:

```bash
python3 ~/dlight_badge/badge_dock.py --loop --demo
```

Stop the flower afterwards:

```bash
~/dlight_badge/stop_flower.sh
```

## Set the UV threshold when the torch arrives

The default is 150 raw counts (575 counts are one UV index). It is a guess. To measure:

```bash
python3 ~/dlight_badge/badge_dock.py --loop --demo --uv-log
```

This prints the highest reading of every second. Note the reading with the torch at the distance you will use, and the reading without it under the room's lights. Pick a threshold about a third of the torch reading and well above the room reading, and pass it as `--uv-threshold N`. Nothing on the badge has to change.

Buy a 365 nm torch. From memory of the sensor's data sheet, its UV channel responds weakly at 395 nm, the wavelength of most cheap "UV" torches; this is not measured. Do not point it at eyes.

## Limits

- **A demo day replaces the flower's samples for today.** Do not run the wrapper on the folder that holds a real day. After demo days, real records from a dock are added on top of the generated day.
- **The torch can end up in a real record.** The docked badge keeps logging once a minute. If the torch is on at that moment, the record holds its UV reading.
- **`joy` does not change the day's data.** After it the flower stands tall even on a dark day, until the next reaction.
- **Without `--demo` the bridge ignores a demo day** and uploads the real records, as before. Older badge firmware works with the new bridge; it has no demo days and no UV watch.

## Not verified

Checked on a computer: the real firmware on fake hardware (22 checks), the bridge's trigger and the wrapper (11 checks), and one end-to-end run with a simulated badge on a pseudo-terminal, the real bridge and the sunflower in its no-hardware mode. See [`../../firmware/sim/`](../../firmware/sim/) and [`../test_demo.py`](../test_demo.py).

Not checked anywhere yet:

1. Everything on the real badge: the long press, the 2 to 3 second feel, the `DEMO` screens fitting the 135-pixel width, staying awake, the 10-minute limit.
2. Whether the badge notices the dock at once while it is awake on battery. The design depends on it.
3. Whether the badge notices being pulled off the cable while the bridge holds the port open, which is new with `--demo`. If it does not, it stays awake on battery. The November 29 finding in the firmware README (the badge kept its simulated sleep after the cable was gone) makes this worth checking first.
4. The UV watch on the real sensor, and any torch. The threshold is a guess.
5. The jubilant routine on the real servos. Its commanded speeds stay within the teammates' own gestures, but it is about 6 seconds of fast moves: run it first with a hand near the flower. `--joy-tempo 0.7` slows it down.
6. The wrapper on the Pi with the real hardware, and `start_demo.sh`.
7. Battery use while a demo day is set (screen on, no sleep, up to 10 minutes).
