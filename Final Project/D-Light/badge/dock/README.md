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

## Tested, November 29, 2026

On a Mac with the real badge on the magnetic cable:

- Read 350 records in about 3 seconds and saved the dump.
- Uploaded to a stand-in server that copies the sunflower's accept and duplicate rules. A second run sent nothing, as intended. With the server stopped, the bridge reported the failure and kept the dump.

Not tested yet: the real sunflower program, a Raspberry Pi, `--loop` across a real undock and dock, and `--clear`.
