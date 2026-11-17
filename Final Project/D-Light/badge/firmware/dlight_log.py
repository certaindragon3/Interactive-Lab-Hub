# D-Light badge: record store in microcontroller.nvm (layout version 1).
# The byte layout is documented in RECORD_LAYOUT.md; keep the two in step.
# No libraries needed beyond CircuitPython's built-in microcontroller module.
#
# Important property of CircuitPython 10 on the ESP32-S3: every assignment to
# microcontroller.nvm, however small, rewrites the whole 8 KB block in the
# ESP-IDF NVS partition (read, erase, write, commit). So this module makes
# exactly one nvm assignment per stored sample, covering the header and the new
# record together. Two small writes would cost twice the flash wear and leave
# a window where the header and the records disagree.

import microcontroller

MAGIC = b"DL"
VERSION = 1
HEADER_SIZE = 16
RECORD_SIZE = 7

ALS_MAX = (1 << 18) - 1  # raw counts are 18-bit at the chosen resolution
UVS_MAX = (1 << 18) - 1

FLAG_ALS_SAT = 0x1  # raw ALS hit full scale (light brighter than measurable)
FLAG_UVS_SAT = 0x2  # raw UVS hit full scale
FLAG_SENSOR_ERR = 0x4  # sensor did not answer; ALS and UVS stored as 0

# Settings the raw values were taken with. They are fixed in layout v1 and
# written into the header so the Pi can check them (see RECORD_LAYOUT.md).
ALS_GAIN = 1
UVS_GAIN = 18
RESOLUTION_BITS = 18
INTERVAL_S = 60

# Lux and UV index from raw counts, for display and the check console.
# lux = 0.6 * ALS / (gain * integration factor); integration factor is 1 at
# 18-bit (100 ms). UVI: 2300 counts per UVI at gain 18, 20-bit, so 575 at 18-bit.
LUX_PER_COUNT = 0.6 / ALS_GAIN
UVS_PER_UVI = 2300 * (UVS_GAIN / 18) * (2**RESOLUTION_BITS) / (2**20)


class StoreError(Exception):
    pass


class Store:
    """Header plus fixed-size records, loaded from NVM once per wake."""

    def __init__(self, nvm=None):
        self.nvm = microcontroller.nvm if nvm is None else nvm
        self.size = len(self.nvm)
        self.capacity = (self.size - HEADER_SIZE) // RECORD_SIZE
        self.count = 0
        self.next_seq = 0
        self.dropped = 0
        self.fresh = False
        self.error = None  # set when NVM holds data this firmware must not touch
        try:
            self._load_header()
        except StoreError as e:
            self.error = str(e)

    # -- header ---------------------------------------------------------
    def _load_header(self):
        h = bytes(self.nvm[0:HEADER_SIZE])
        if h[0:2] != MAGIC:
            if h == bytes(HEADER_SIZE):  # never used: all zeros
                self.fresh = True
                return
            raise StoreError("NVM holds unknown data (magic %r)" % h[0:2])
        if h[2] != VERSION or h[3] != RECORD_SIZE:
            raise StoreError("NVM layout v%d/%dB, firmware expects v%d/%dB"
                             % (h[2], h[3], VERSION, RECORD_SIZE))
        self.count = int.from_bytes(h[4:6], "little")
        self.next_seq = int.from_bytes(h[6:10], "little")
        self.dropped = int.from_bytes(h[10:12], "little")
        if self.count > self.capacity:
            raise StoreError("header count %d > capacity %d" % (self.count, self.capacity))

    def _header_bytes(self):
        h = bytearray(HEADER_SIZE)
        h[0:2] = MAGIC
        h[2] = VERSION
        h[3] = RECORD_SIZE
        h[4:6] = self.count.to_bytes(2, "little")
        h[6:10] = self.next_seq.to_bytes(4, "little")
        h[10:12] = min(self.dropped, 0xFFFF).to_bytes(2, "little")
        h[12] = ALS_GAIN
        h[13] = UVS_GAIN
        h[14] = RESOLUTION_BITS
        h[15] = INTERVAL_S
        return h

    @property
    def full(self):
        return self.count >= self.capacity

    @property
    def first_seq(self):
        return self.next_seq - self.count

    # -- records --------------------------------------------------------
    @staticmethod
    def pack(seq, als, uvs, flags=0):
        if als >= ALS_MAX:
            als, flags = ALS_MAX, flags | FLAG_ALS_SAT
        if uvs >= UVS_MAX:
            uvs, flags = UVS_MAX, flags | FLAG_UVS_SAT
        v = (seq & 0xFFFF) | (als << 16) | (uvs << 34) | ((flags & 0xF) << 52)
        return v.to_bytes(RECORD_SIZE, "little")

    @staticmethod
    def unpack(b):
        v = int.from_bytes(bytes(b), "little")
        return (v & 0xFFFF, (v >> 16) & ALS_MAX, (v >> 34) & UVS_MAX, (v >> 52) & 0xF)

    def append(self, als, uvs, flags=0):
        """Store one sample. Returns its full sequence number, or None if full.

        When full nothing is overwritten: the sample is counted in `dropped`.
        To limit flash wear on a full badge the counter is saved on the first
        drop and then every 15th, so after a reset it can under-count by up to 14.
        """
        if self.error:
            raise StoreError(self.error)
        if self.full:
            self.dropped += 1
            if self.dropped == 1 or self.dropped % 15 == 0:
                self.nvm[0:HEADER_SIZE] = self._header_bytes()
            return None
        seq = self.next_seq
        off = HEADER_SIZE + self.count * RECORD_SIZE
        self.count += 1
        self.next_seq += 1
        # One nvm assignment: header, untouched records in between, new record.
        buf = bytearray(self.nvm[0:off])
        buf[0:HEADER_SIZE] = self._header_bytes()
        buf += self.pack(seq, als, uvs, flags)
        self.nvm[0:len(buf)] = buf
        return seq

    def record(self, i):
        """Record i (0 = oldest) as (full_seq, als, uvs, flags)."""
        off = HEADER_SIZE + i * RECORD_SIZE
        seq16, als, uvs, flags = self.unpack(self.nvm[off:off + RECORD_SIZE])
        full_seq = self.first_seq + i
        if full_seq & 0xFFFF != seq16:
            raise StoreError("record %d: stored seq %d != expected %d" % (i, seq16, full_seq & 0xFFFF))
        return full_seq, als, uvs, flags

    def records(self):
        """All records in one NVM read (reading slice by slice re-reads 8 KB each time)."""
        raw = bytes(self.nvm[0:HEADER_SIZE + self.count * RECORD_SIZE])
        out = []
        for i in range(self.count):
            off = HEADER_SIZE + i * RECORD_SIZE
            seq16, als, uvs, flags = self.unpack(raw[off:off + RECORD_SIZE])
            out.append((self.first_seq + i, seq16, als, uvs, flags))
        return out

    def last(self):
        return self.record(self.count - 1) if self.count else None

    def init_if_fresh(self):
        if self.fresh:
            self.nvm[0:HEADER_SIZE] = self._header_bytes()
            self.fresh = False

    def clear(self):
        """Forget all records. next_seq keeps counting so the Pi never sees a
        sequence number twice."""
        if self.error:
            raise StoreError(self.error)
        self.count = 0
        self.dropped = 0
        self.nvm[0:HEADER_SIZE] = self._header_bytes()

    def wipe(self):
        """Overwrite an unreadable/old-layout NVM with an empty v1 header."""
        self.count = self.next_seq = self.dropped = 0
        self.error = None
        self.nvm[0:HEADER_SIZE] = self._header_bytes()


def lux(als):
    return als * LUX_PER_COUNT


def uvi(uvs):
    return uvs / UVS_PER_UVI
