# Dock bridge

[`badge_dock.py`](badge_dock.py) connects the badge to the sunflower. It runs on whichever computer the badge's magnetic cable is plugged into, normally the sunflower's Raspberry Pi.

The badge answers `DUMP` on its USB serial console. The sunflower ([Yuge-225/D-Light](https://github.com/Yuge-225/D-Light)) takes badge data only as an HTTP POST to `/api/sync` on port 8765, with `t`, `lux` and `uvi` per sample. The bridge reads one and sends the other, so neither side has to change.

It uses the Python standard library only. Nothing has to be installed on the Pi.

## Use

Start the sunflower **without** `--no-server` (that option switches the sync server off). Then, with the badge on the cable:

```bash
python3 badge_dock.py --loop
```

It waits for the badge, uploads the new records, and waits for the next dock. Other ways to run it:

| Command | What it does |
| --- | --- |
| `python3 badge_dock.py` | Read the badge once and upload. |
| `python3 badge_dock.py --dry-run` | Read and print a summary. Uploads nothing. |
| `python3 badge_dock.py --url http://HOST:8765` | Upload to a sunflower on another machine. |
| `python3 badge_dock.py --replay FILE --end-now` | Re-send a saved dump as if it had just ended. For demos. |
| `python3 badge_dock.py --clear` | Empty the badge after a successful upload. |

Every dump is saved to `~/dlight_badge/dumps/` before anything is uploaded.

## What it decides

- **Time.** The badge has no clock. The newest record is taken to be from just before docking, and each earlier one is 60 s older.
- **Restarts.** If the badge was off for a while (flat battery, Reset button), nobody knows for how long. Records from before the last restart are not uploaded unless `--include-old` is given.
- **Sending once.** The sunflower drops duplicates by timestamp, but a second dock would give the same records new timestamps. So the bridge remembers the last sequence number it sent (`~/dlight_badge/state.json`) and sends only newer ones. The badge does not have to be cleared.
- **Sensor errors.** Records flagged with a sensor error are not uploaded. The sunflower would read them as darkness.

## Limits to know

- **Replay counts twice.** `--replay` sends every record with a new time. If the sunflower already has those records from a live dock, it stores them again. Replay into a fresh `--data` folder.
- **Docking just after midnight.** The sunflower reacts to the newest day only, so it judges the few minutes since midnight and ignores the day before.
- **Timestamps are good to about a minute.** Each dock places its newest record 60 s before the dock time. Across two docks the spacing at the join can be off by up to a minute.
- **The Pi's time zone decides where a day ends.** The sunflower files samples by the Pi's local date.

## Tested, November 29, 2026

On a Mac with the real badge on the magnetic cable, against the real sunflower program in its no-hardware mode (`--sim --offline`):

| Test | Result |
| --- | --- |
| Live dock | 30 records sent and stored; the sunflower reacted "droopy", correct for indoor light. |
| Second dock two minutes later | Only the 3 new records were sent. No double counting. |
| Synthetic sunny day (45 bright minutes), replayed | "happy", score 0.90. |
| Synthetic high-UV day, replayed | "too_much", 14.4 SED. |
| 1,700 records | All stored. Went out as three requests, so the sunflower reacted three times; the request size was then raised so a full badge (1,620 records) goes in one. |
| Sunflower stopped | Clear error, exit code 2, dump kept, upload state untouched. |

[`demo/synthetic_good_sun.txt`](demo/synthetic_good_sun.txt) is the synthetic sunny day from this test. It was generated, not worn. Replay it with `--replay demo/synthetic_good_sun.txt --end-now`.

Not tested yet: a Raspberry Pi with the real servos, face and voice; `--loop` across a real undock and dock; `--clear`; a badge that has started overwriting old records.
