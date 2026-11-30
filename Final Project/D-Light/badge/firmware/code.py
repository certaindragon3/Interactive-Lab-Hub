# D-Light badge logging firmware (SUN-3). Copy to CIRCUITPY/code.py together
# with dlight_log.py and check_console.py.
#
# Board: Adafruit ESP32-S3 Reverse TFT Feather, CircuitPython 10.3.x.
# Libraries in CIRCUITPY/lib: adafruit_ltr390, adafruit_max1704x,
#   adafruit_bus_device, adafruit_register (sensor and gauge), and
#   adafruit_display_text (status screen only; without it the screen falls
#   back to plain console text).
#
# What it does on every wake:
#   timer wake (every 60 s): read lux and UV once, append one record to
#     microcontroller.nvm, deep sleep again. Screen and NeoPixel stay off.
#   button D1 or D2: show the status screen for a few seconds (minutes of
#     bright light so far, last reading, record count, battery), take no
#     sample, sleep until the next sample is due. The screen is drawn upright
#     for a badge worn with the USB-C end down.
#   USB serial terminal open (docked or a person checking): stay awake, keep
#     sampling every 60 s and answer the check commands in check_console.py.
# While USB is connected CircuitPython only simulates deep sleep, so power use
# can only be judged on battery with the cable off.

import board

try:  # backlight off first (boot.py already tried; start-up may turn it back on)
    board.DISPLAY.brightness = 0
except Exception:
    pass

import struct
import time

import alarm
import digitalio
import supervisor

import check_console
import dlight_log

INTERVAL_S = dlight_log.INTERVAL_S  # 60
SETTLE_S = 0.25  # first reading after a mode/gain switch is stale (measured 11-16)
STATUS_S = 8  # how long the status screen stays on
WORN_ROTATION = 90  # degrees; the badge hangs with the USB-C end down, so the screen is portrait
BRIGHT_LUX = 1000  # the sunflower counts a minute as bright from this level up
LOW_BAT_V = 3.50  # below this, records carry FLAG_LOW_BAT
STOP_BAT_V = 3.35  # below this, nothing is written (a brown-out mid-write could lose the NVM block)
LOW_BAT_RETRY_S = 300

# ---------------------------------------------------------------- quiet start
# Turn off the rest of what lights up or draws power.
try:
    supervisor.runtime.rgb_status_brightness = 0
except Exception:
    pass
for _pin in (board.NEOPIXEL_POWER, board.LED):
    try:
        _p = digitalio.DigitalInOut(_pin)
        _p.switch_to_output(value=False)
    except Exception:
        pass

# ------------------------------------------------- schedule across deep sleep
# alarm.sleep_memory survives deep sleep (lost on reset or power loss). It
# holds the epoch second the next sample is due, so wake-up overhead does not
# pile up into drift, and so a button press does not shift the schedule.
_SM_MAGIC = 0xD1
_SM_FMT = "<BIII"  # magic, due (epoch s), resync count, button wakes
_sm = alarm.sleep_memory


def _sm_load():
    try:
        magic, due, resyncs, presses = struct.unpack_from(_SM_FMT, _sm, 0)
        if magic == _SM_MAGIC:
            return due, resyncs, presses
    except Exception:
        pass
    return None, 0, 0


def _sm_save(due, resyncs, presses):
    _sm[0:struct.calcsize(_SM_FMT)] = struct.pack(_SM_FMT, _SM_MAGIC, due, resyncs, presses)


due, resyncs, presses = _sm_load()

# ------------------------------------------------------------------- devices
i2c = None
sensor = None
gauge = None
try:
    i2c = board.I2C()
except Exception as e:
    print("I2C error", repr(e))


def _sensor():
    global sensor
    if sensor is None:
        from adafruit_ltr390 import LTR390

        sensor = LTR390(i2c)
    return sensor


def _gauge():
    global gauge
    if gauge is None:
        from adafruit_max1704x import MAX17048

        gauge = MAX17048(i2c)
    return gauge


def _read(s, uv):
    """One raw reading. Like the library's .light/.uvs, but gives up after 1 s
    instead of waiting forever for data_ready."""
    from adafruit_ltr390 import ALS, UV

    s._mode = UV if uv else ALS
    deadline = time.monotonic() + 1.0
    while not s.data_ready:
        if time.monotonic() > deadline:
            raise RuntimeError("LTR390 data_ready timeout")
        time.sleep(0.01)
    return s._uvs_data_reg if uv else s._als_data_reg


def read_light():
    """Return (als_raw, uvs_raw, flags). Lux: gain 1, 18-bit. UV: gain 18, 18-bit."""
    from adafruit_ltr390 import Gain, Resolution

    try:
        s = _sensor()
        s._enable_bit = True  # it was put in standby after the previous sample
        s.resolution = Resolution.RESOLUTION_18BIT
        s.gain = Gain.GAIN_1X
        _read(s, False)  # stale after the switch; discard
        time.sleep(SETTLE_S)
        als = _read(s, False)
        s.gain = Gain.GAIN_18X
        _read(s, True)  # stale after the switch; discard
        time.sleep(SETTLE_S)
        uvs = _read(s, True)
        try:
            s._enable_bit = False  # standby until the next wake
        except Exception:
            pass
        return als, uvs, 0
    except Exception as e:
        print("sensor error", repr(e))
        return 0, 0, dlight_log.FLAG_SENSOR_ERR


def battery():
    """(volts, percent) or (None, None)."""
    try:
        g = _gauge()
        return g.cell_voltage, g.cell_percent
    except Exception:
        return None, None


# --------------------------------------------------------------------- store
store = dlight_log.Store()
if store.error:
    print("STORE ERROR:", store.error)
else:
    store.init_if_fresh()

last_note = ""


def status_text():
    v, pct = battery()
    parts = ["records=%d/%d" % (store.count, store.capacity),
             "next_seq=%d" % store.next_seq,
             "overwritten=%d" % store.overwritten,
             "resets=%s" % (",".join(str(r) for r in store.resets()) or "-")]
    if store.error:
        parts.append("error=%r" % store.error)
    elif store.count:
        seq, als, uvs, flags = store.last()
        parts.append("last=#%d lux=%.0f uvi=%.2f flags=%d"
                     % (seq, dlight_log.lux(als), dlight_log.uvi(uvs), flags))
    parts.append("bat=%s" % ("%.2fV %.0f%%" % (v, pct) if v is not None else "?"))
    parts.append("usb=%d resyncs=%d presses=%d" % (supervisor.runtime.usb_connected, resyncs, presses))
    if last_note:
        parts.append(last_note)
    return " ".join(parts)


def take_sample(after_reset=False):
    """Read the sensor and store one record. Returns a short note."""
    on_battery = not supervisor.runtime.usb_connected
    v, _ = battery()
    if on_battery and v is not None and v < STOP_BAT_V:
        return "skipped: battery %.2f V" % v
    als, uvs, flags = read_light()
    if on_battery and v is not None and v < LOW_BAT_V:
        flags |= dlight_log.FLAG_LOW_BAT
    if store.error:
        return "not stored: " + store.error
    seq = store.append(als, uvs, flags, after_reset)
    return "stored #%d als=%d uvs=%d flags=%d%s%s" % (
        seq, als, uvs, flags, " (after reset)" if after_reset else "",
        " overwrote oldest" if store.overwritten else "")


# -------------------------------------------------------------- status screen
def bright_minutes():
    """Stored records at BRIGHT_LUX or more: minutes of bright light since the
    last clear. One NVM read, like Store.records(), but without building a list."""
    raw = bytes(store.nvm[0:store.size])
    limit = BRIGHT_LUX / dlight_log.LUX_PER_COUNT
    n = 0
    for seq in range(store.first_seq, store.next_seq):
        off = store._slot_offset(seq)
        if (int.from_bytes(raw[off:off + 3], "little") & dlight_log.ALS_MAX) >= limit:
            n += 1
    return n


def _draw_status():
    """Portrait, 135 x 240. Each line fits 10 characters at scale 2."""
    import displayio
    import terminalio

    d = board.DISPLAY
    d.rotation = WORN_ROTATION
    v, pct = battery()
    rows = [("D-Light", 2, 0xFFD34D)]  # (text, scale, colour)
    if store.error:
        rows.append(("NVM ERROR", 2, 0xFF5555))
    else:
        rows.append(("bright", 2, 0xFFFFFF))
        rows.append(("%d min" % bright_minutes(), 3, 0xFFD34D))
        if store.count:
            seq, als, uvs, flags = store.last()
            rows.append(("%.0f lux" % dlight_log.lux(als), 2, 0xFFFFFF))
            rows.append(("UVI %.2f" % dlight_log.uvi(uvs), 2, 0xFFFFFF))
        else:
            rows.append(("no records", 2, 0xFFFFFF))
        rows.append(("rec FULL" if store.full else "rec %d" % store.count, 2, 0x9AA0A6))
    rows.append(("%.0f%% %.2fV" % (pct, v) if v is not None else "bat ?", 2, 0x9AA0A6))
    try:
        from adafruit_display_text import label

        g = displayio.Group()
        y = 14
        for text, scale, colour in rows:
            if scale == 3:
                y += 6
            g.append(label.Label(terminalio.FONT, text=text, scale=scale, color=colour, x=4, y=y))
            y += 30 if scale == 2 else 40
        d.root_group = g
    except ImportError:
        d.root_group = displayio.CIRCUITPYTHON_TERMINAL
        print("\n".join(r[0] for r in rows))
    d.brightness = 1.0


def show_status(seconds=STATUS_S):
    """Light the status screen for a while. A fault here must never stop the
    logging, so every error is caught and the backlight always goes off."""
    try:
        _draw_status()
        time.sleep(seconds)
        note = "screen shown"
    except Exception as e:
        note = "screen error %r" % (e,)
        print(note)
    try:
        board.DISPLAY.brightness = 0
        board.DISPLAY.root_group = None
    except Exception:
        pass
    return note


# --------------------------------------------------------------- docked loop
def buttons():
    pins = []
    for p in (board.D1, board.D2):
        b = digitalio.DigitalInOut(p)
        b.switch_to_input(pull=digitalio.Pull.DOWN)
        pins.append(b)
    return pins


def docked_loop():
    """Serial terminal open: stay awake, sample on schedule, answer commands."""
    global due, last_note
    print("D-Light badge logging firmware; commands: STATUS, DUMP, CLEAR YES, SCREEN")
    btns = buttons()
    while supervisor.runtime.serial_connected:
        if time.time() >= due:
            last_note = take_sample()
            print(last_note)
            due += INTERVAL_S
            if time.time() >= due:  # fell behind (e.g. long dump): resync
                due = time.time() + INTERVAL_S
            _sm_save(due, resyncs, presses)
        check_console.poll(store, status_text, battery, {"SCREEN": show_status})
        if any(b.value for b in btns):
            show_status()
        time.sleep(0.05)
    for b in btns:
        b.deinit()


# ---------------------------------------------------------------------- main
wake = alarm.wake_alarm
now = time.time()
if isinstance(wake, alarm.pin.PinAlarm):
    presses += 1
    if due is None or not 0 < due - now <= INTERVAL_S:
        due = now + INTERVAL_S
        resyncs += 1
    show_status()
else:
    # Timer wake, reset, power-on or reload. If the clock agrees with the
    # schedule, keep it; otherwise (first boot, reset, clock did not survive
    # deep sleep) restart the schedule from now.
    if due is None or abs(now - due) > 5:
        if due is not None:
            resyncs += 1
        due = now
    # A non-timed boot (power-on, Reset button, brown-out, watchdog) means the
    # badge was down for an unknown time; the Pi needs to know where (reset
    # list, data-format.md 3.4). Code reloads keep running and do not count.
    after_reset = wake is None and supervisor.runtime.run_reason == supervisor.RunReason.STARTUP
    last_note = take_sample(after_reset)
    print(last_note)
    due += INTERVAL_S
    if "battery" in last_note:
        due = time.time() + LOW_BAT_RETRY_S
_sm_save(due, resyncs, presses)

if supervisor.runtime.serial_connected:
    docked_loop()

# Deep sleep until the next sample or a button press. D1/D2 have pull-downs and
# read high when pressed.
if i2c is not None:
    try:
        i2c.deinit()
    except Exception:
        pass
alarms = [alarm.time.TimeAlarm(epoch_time=due if due > time.time() else time.time() + 1)]
for p in (board.D1, board.D2):
    try:
        alarms.append(alarm.pin.PinAlarm(pin=p, value=True, pull=True))
    except Exception as e:
        print("pin alarm", p, repr(e))
alarm.exit_and_deep_sleep_until_alarms(*alarms)
