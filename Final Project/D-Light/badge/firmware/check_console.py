# D-Light badge: temporary text commands over USB serial, for checking only.
# SUN-6 replaces this whole file with the real docking protocol; code.py only
# calls poll(store, status_fn) and nothing else in here.
#
# Commands (one per line, upper or lower case):
#   STATUS      one-line summary
#   DUMP        all records as CSV between BEGIN and END lines
#   CLEAR YES   forget all records (sequence numbers keep counting)
#   WIPE YES    only when the NVM holds data this firmware cannot read
# Every reply line starts with OK, ERR, BEGIN, END or a record.

import sys

import supervisor

import dlight_log

_line = ""


def _reply(*lines):
    for ln in lines:
        print(ln)


def _dump(store):
    _reply("BEGIN v=%d count=%d first_seq=%d next_seq=%d dropped=%d capacity=%d "
           "interval_s=%d als_gain=%d uvs_gain=%d res_bits=%d"
           % (dlight_log.VERSION, store.count, store.first_seq, store.next_seq,
              store.dropped, store.capacity, dlight_log.INTERVAL_S,
              dlight_log.ALS_GAIN, dlight_log.UVS_GAIN, dlight_log.RESOLUTION_BITS))
    print("seq,als_raw,uvs_raw,flags,lux,uvi")
    bad = 0
    for full_seq, seq16, als, uvs, flags in store.records():
        if full_seq & 0xFFFF != seq16:
            bad += 1
        print("%d,%d,%d,%d,%.1f,%.3f" % (full_seq, als, uvs, flags,
                                        dlight_log.lux(als), dlight_log.uvi(uvs)))
    _reply("END count=%d seq_mismatch=%d" % (store.count, bad))


def _handle(cmd, store, status_fn):
    words = cmd.strip().upper().split()
    if not words:
        return
    if words[0] == "STATUS":
        _reply("OK " + status_fn())
    elif words[0] == "DUMP":
        if store.error:
            _reply("ERR " + store.error)
        else:
            _dump(store)
    elif words == ["CLEAR", "YES"]:
        try:
            store.clear()
            _reply("OK cleared next_seq=%d" % store.next_seq)
        except dlight_log.StoreError as e:
            _reply("ERR %s" % e)
    elif words == ["WIPE", "YES"]:
        if not store.error:
            _reply("ERR store is readable; use CLEAR YES")
        else:
            store.wipe()
            _reply("OK wiped")
    else:
        _reply("ERR unknown command %r (STATUS, DUMP, CLEAR YES)" % cmd.strip())


def poll(store, status_fn):
    """Read whatever serial input is waiting and run complete lines."""
    global _line
    while supervisor.runtime.serial_bytes_available:
        ch = sys.stdin.read(1)
        if ch in "\r\n":
            if _line:
                _handle(_line, store, status_fn)
            _line = ""
        else:
            _line += ch
