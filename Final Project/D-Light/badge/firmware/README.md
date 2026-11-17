# Badge firmware

CircuitPython 10.3.x on the Adafruit ESP32-S3 Reverse TFT Feather.

| File | On the board as | What it is |
| --- | --- | --- |
| [`code.py`](code.py) | `code.py` | Logging firmware: wakes every 60 s, reads light and UV, stores one record, deep sleeps. D1/D2 show a status screen. |
| [`boot.py`](boot.py) | `boot.py` | Turns the backlight off early, so the screen does not flash on every wake. |
| [`dlight_log.py`](dlight_log.py) | `dlight_log.py` | The record store in `microcontroller.nvm`. Layout in [`RECORD_LAYOUT.md`](RECORD_LAYOUT.md). |
| [`check_console.py`](check_console.py) | `check_console.py` | Temporary USB serial commands `STATUS`, `DUMP`, `CLEAR YES`. To be replaced by the docking protocol (SUN-6). |
| [`bringup_test.py`](bringup_test.py) | not installed | The November 16 bring-up test. |

Libraries in `CIRCUITPY/lib`: `adafruit_ltr390`, `adafruit_max1704x`, `adafruit_bus_device`, `adafruit_register`, `adafruit_display_text` (with `adafruit_bitmap_font`, `adafruit_ticks`, which circup adds).

## Install

With the board mounted at `/Volumes/CIRCUITPY`, from this folder:

```bash
uvx circup --path /Volumes/CIRCUITPY install adafruit_ltr390 adafruit_max1704x adafruit_display_text
```

```bash
cp boot.py dlight_log.py check_console.py code.py /Volumes/CIRCUITPY/
```

`boot.py` takes effect at the next Reset or wake from deep sleep.

## Checking the records

Open the serial port in any terminal (for example `screen /dev/cu.usbmodem* 115200`). While a terminal is open the badge stays awake, keeps sampling every 60 s and answers `STATUS`, `DUMP` and `CLEAR YES`. It can take up to a minute after opening the port before it answers, because the badge only notices the terminal when it next wakes. Do not press Ctrl-C: that stops the firmware and drops into the REPL (Ctrl-D restarts it).

While USB is connected CircuitPython only pretends to deep sleep, and the screen does not flash. Power use and real sleep behaviour can only be seen on battery with the cable off.
