# Sunflower on Orange: I2C and mux channel map

On December 2, 2026 the sunflower's hardware moved from the teammate's Pi to Jason's Pi 5 "Orange" (`ssh Orange`). The flower code is the team repo `Yuge-225/D-Light`, branch `day-flow-web-badge`, checked out on Orange at `~/IDD_Final_Project`. The channel numbers below are the ones its `sunflower/config.py` expects; this page records what is actually wired on Orange and how it was checked.

## The map

Scanned on Orange with Blinka (`board.I2C()`, mux channels selected one at a time), December 2, 2026.

| Where | Address | Device | Code |
| --- | --- | --- | --- |
| main bus | 0x40 | Servo pHAT (ch 0 pan, ch 1 tilt, ch 2 left leaf, ch 3 right leaf) | `sunflower/hw/servos.py`, `sunflower/hw/leaves.py` |
| main bus | 0x70 | Qwiic mux (TCA9548A) | `MUX_ADDRESS` |
| mux ch 1 | 0x3C | OLED 128x32 face | `sunflower/hw/face.py` |
| mux ch 3 | 0x60 | VCNL4040, **left** | `PROX_MUX_CHANNELS[0]` |
| mux ch 5 | 0x36 | rotary encoder (seesaw) | `sunflower/hw/knob.py` |
| mux ch 6 | 0x60 | VCNL4040, **center** | `PROX_MUX_CHANNELS[1]` |
| mux ch 7 | 0x60 | VCNL4040, **right** | `PROX_MUX_CHANNELS[2]` |

Channels 0, 2 and 4 are empty. 0x40 shows up on every channel because the pHAT sits on the main bus; only the Servo pHAT goes there (the team's README explains why the OLED on Main broke the sensor reads).

"Left" and "right" are as seen by a person standing in front of the flower. In the code, left = −60° pan and right = +60° (`PROX_SENSOR_ANGLES`).

## Why three proximity sensors

One VCNL4040 only tells how close something is, not where. Three of them on the base, pointing left, center and right, let the flower compare: the side that reads highest is where the person is. `sunflower/tracker.py` subtracts each sensor's empty-room baseline (taken at start-up), and the pan target is the average of −60°, 0° and +60° weighted by those excess readings. Distance only matters through that weighting; it does not set the head's lift. The sensors see roughly 20 cm, so this is a hand-sized interaction, not room-scale following.

## Check: one sensor at a time (December 2, 2026)

Flower process stopped first, because two programs switching the mux at once can read the wrong channel. Then `tools/prox_test.py --seconds 20` on Orange, three runs, a hand held on one sensor per run:

| Hand on | ch 3 | ch 6 | ch 7 | Result |
| --- | --- | --- | --- | --- |
| left | 4095 | 0–2 | 0–2 | ch 3 = left ✓ |
| center | 4–6 | 4095 | 1–2 | ch 6 = center ✓ |
| right | 4–6 | 0–2 | 4095 | ch 7 = right ✓ |

No crosstalk between channels; the wiring matches `PROX_MUX_CHANNELS = (3, 6, 7)` and nothing needed changing. A hand a few centimetres away already saturates the reading (4095), even with the test tool's default sensitivity; the flower sets the sensors more sensitive still.

Not checked yet: that the head turns the right way when a hand is on the left or right (if it turns the wrong way, flip `PAN_INVERT`; the sensors are fine).

## How to repeat the check

```bash
ssh Orange 'pkill -f "[f]lower_plus.py"'
ssh -t Orange 'cd ~/IDD_Final_Project && .venv/bin/python -u tools/prox_test.py --seconds 20'
```

Hold a hand on one sensor for a few seconds per run. Then start the flower again with nothing in front of the sensors, because it takes the baseline at start-up: an object in front then makes that side less sensitive until the next restart.
