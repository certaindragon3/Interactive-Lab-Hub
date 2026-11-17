"""D-Light badge enclosure: parametric model, fit check, STL export, preview.

Run from this folder:

    uv run --with manifold3d --with numpy --with matplotlib python badge_enclosure.py

Outputs (in ./out): badge_body.stl, badge_lid.stl, badge_preview.png, fit_report.txt.

Coordinate frame (millimetres)
  X  along the badge. X = 0 is the Feather PCB edge at the USB-C end; X grows toward the sensor.
  Y  across the badge. Y = 0 is the Feather PCB edge on the side of buttons D0 / mounting hole 1.
     Feather X/Y are exactly the coordinates of Adafruit's PCB file and 3D model.
  Z  depth from the FRONT face (screen and sensor side) toward the back. Z = 0 is the front face,
     which is also the print bed for the body. The lid is printed outer face down.

Every number below that is not measured on the real parts is marked ASSUMED or VENDOR.
Change the values in the PARAMETERS block and re-run; everything else is derived.
"""

from __future__ import annotations

import math
import os
import struct
import sys

import numpy as np
from manifold3d import CrossSection, JoinType, Manifold

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SEG = 64  # circle resolution

# ============================================================================
# PARAMETERS
# ============================================================================
# --- print rules (brief) ---
WALL = 1.6           # side and end walls
FRONT_T = 1.6        # front plate
LID_T = 1.6          # lid plate
CLR = 0.3            # clearance between enclosure and any part
CORNER_R = 2.0       # radius of the four vertical outer edges

# --- ESP32-S3 Reverse TFT Feather (VENDOR: Adafruit PCB file + 3D model, product 5691) ---
PCB_L = 50.8
PCB_W = 22.86
PCB_T = 1.57
USB_OVERHANG = 1.21          # USB-C shell sticks out past PCB edge at X = 0
USB_Y = 11.43                # USB-C centre line
USB_Z_MODEL = (0.87, 4.77)   # USB-C shell, relative to PCB display face (+ = component side)
FRONT_COMP_H = 1.90          # tallest part on the display side (the four buttons)
# Mounting holes (X, Y, drill)
FEATHER_HOLES = [(2.54, 2.54, 2.5), (2.54, 20.32, 2.5), (48.26, 1.8415, 2.2), (48.26, 20.955, 2.2)]
# Display-side parts: name, x0, x1, y0, y1, height below PCB display face
FEATHER_FRONT_PARTS = [
    ("btn D0", 5.72, 9.52, 3.05, 5.84, 1.90),
    ("btn D1", 5.72, 9.52, 10.03, 12.83, 1.90),
    ("btn D2", 5.72, 9.52, 17.01, 19.82, 1.90),
    ("btn Reset", 43.05, 45.85, 9.53, 13.33, 1.90),
    ("TFT", 10.74, 41.77, 2.56, 20.11, 1.52),
]
# Component-side parts: name, x0, x1, y0, y1, height above PCB component face
FEATHER_BACK_PARTS = [
    ("USB-C", -1.21, 6.09, 6.96, 15.90, 3.20),
    ("JST-PH batt", 6.84, 14.74, 14.85, 22.45, 4.80),
    ("STEMMA QT (top entry)", 21.43, 24.36, 8.37, 14.37, 4.30),
    ("ESP32-S3 module", 30.62, 50.62, 3.73, 19.13, 2.55),
    ("small parts", 8.69, 20.56, 3.93, 17.45, 1.40),
]
BUTTONS = [("D0", 7.62, 4.445), ("D1", 7.62, 11.43), ("D2", 7.62, 18.415)]
RESET_XY = (44.45, 11.43)
# TFT glass is X 10.94..39.03, Y 2.77..19.91 (VENDOR model). The visible window is the
# 240x135 active area (24.84 x 13.97, panel spec) plus a margin. Its X offset in the glass
# is ASSUMED from the vendor render (active area hugs the button end).
TFT_WIN = (11.14, 36.98, 3.86, 18.82)   # x0, x1, y0, y1 on the inner face of the front plate
TFT_CHAMFER = 0.5

# --- back-side cable and plug allowances (ASSUMED, measure!) ---
STEMMA_PLUG_EXTRA = 1.8   # plug + cable bend above the top of the Feather's STEMMA QT socket
                          # MEASURED 11-16 by Jason (ruler, +-0.5); reading 'above the socket top' not yet confirmed
PH_PLUG_ROOM = 10.0       # battery JST-PH plug + wire past the PCB edge at Y = 22.86
                          # MEASURED 11-16 by Jason (ruler, +-0.5): 10 mm with the wire bent as tight as it goes

# --- magnetic USB-C tip and cable head (ASSUMED, measure!) ---
TIP_PROTRUSION = 15.0     # tip out of the USB-C receptacle face, MEASURED 11-16 by Jason (A, ruler +-0.5)
TIP_W, TIP_H = 12.0, 7.0  # tip face width x height, MEASURED (B, C)
TIP_TOL = 0.5             # ruler tolerance
HEAD_L, HEAD_W, HEAD_H = 20.0, 12.0, 7.0  # magnetic cable head (length along the cable, width, thickness), MEASURED
TIP_RECESS = 1.0          # shroud: the tip face sits this far inside the end face (design choice)
# The end wall is moved out past the tip (a shroud), so the 15 mm tip is not a lever hanging off the port.
# The opening in it is the larger of tip and head + TIP_TOL + 2*CLR: the head enters it TIP_RECESS deep.
OPENING_R = 1.0           # corner radius of the end-wall opening (a full obround would clip the tip corners)

# --- LTR390 breakout (VENDOR: Adafruit PCB file, product 4831; chip from LTR-390UV datasheet) ---
LTR_L, LTR_W, LTR_T = 25.4, 17.78, 1.6
LTR_CHIP = (12.7, 8.89)          # chip centre on the breakout
LTR_CHIP_H = 0.65                # LTR-390UV package height (datasheet)
LTR_CONN_H = 2.95                # JST SH side-entry socket height (ASSUMED from JST SM04B-SRSS-TB)
LTR_HOLES = [(2.54, 2.54), (22.86, 2.54), (2.54, 15.24), (22.86, 15.24)]
QT_CABLE_L = 100.0               # MEASURED: shortest STEMMA QT cable Jason has
QT_SLACK_X1 = 6.5                # slack zone ends before the JST-PH plug (X 6.84)
LTR_QT_PLUG_L = 4.0              # QT plug length out of the breakout's side socket (ASSUMED)
SENSOR_ACTIVE_R = 0.5            # half-size of the photodiode area used for the shading rule
SENSOR_MIN_HOLE = 6.0            # brief: hole at least 6 mm
SENSOR_UNSHADED_DEG = 50.0       # rays up to this angle from the face normal reach the chip unshaded

# --- battery (VENDOR: Adafruit 2750) ---
BAT_L, BAT_W, BAT_T = 36.0, 19.6, 5.2   # VENDOR envelope kept on purpose; MEASURED 4.0 thick (pouches swell)
BAT_LEAD_ALLOW = 1.0     # lead taped on the battery face (ASSUMED)
BAT_TAPE_T = 1.0         # foam tape that fixes the battery to the lid (ASSUMED)
QT_EDGE_WRAP = 2.3       # strip beside the Feather's +Y edge kept free for the QT cable to wrap from back to front (ASSUMED)
BAT_PH_GAP = 0.5         # battery end to the battery JST-PH plug
BAT_FENCE_H = 1.5
BAT_FENCE_T = 1.0
BAT_FENCE_CLR = 0.5

# --- retention ---
FEATHER_PIN_D = {2.5: 2.2, 2.2: 1.9}  # locating pin diameter per hole drill
PIN_LEN = 1.2
STANDOFF_D = 3.6
LTR_STANDOFF_D = 4.0
LTR_PIN_D = 2.2
LID_POST_D = 3.0
LID_POST_PRELOAD = 0.0   # >0 makes lid posts press the PCB harder
LID_LIP_H = 2.5
LID_LIP_T = 1.2
LID_LIP_CLR = 0.15       # friction fit; raise to 0.2-0.25 if the MakerLab printer runs fat
EDGE_LEDGE = (3.0, 1.0)  # front ledges under the PCB edge at the USB end (length X, width Y)

# --- button flexures ---
FLEX_T = 0.8             # tab thickness (front face side)
FLEX_W = 4.0
FLEX_SLOT = 0.6
FLEX_X0, FLEX_X1 = -0.8, 9.6   # hinge end, free end
NUB_D = 2.0
NUB_GAP = 0.1            # nub stops this far above the button at rest

RESET_HOLE_D = 2.0       # pin-hole for a paper clip

# --- clip zone on the lid back (glue-on bar pin) ---
CLIP_HALF = 15.0           # clip zone: +-15 mm around the lid centre (bar pin 25-30 mm)

# ============================================================================
# DERIVED
# ============================================================================
Z_PCB_FRONT = FRONT_T + FRONT_COMP_H + CLR          # Feather display face
Z_PCB_BACK = Z_PCB_FRONT + PCB_T
STEMMA_TOP = Z_PCB_BACK + 4.30 + STEMMA_PLUG_EXTRA
PH_TOP = Z_PCB_BACK + 4.80
Z_IN = max(STEMMA_TOP, PH_TOP) + CLR                  # inner face of the lid, Feather side

TIP_FACE_X = -USB_OVERHANG - TIP_PROTRUSION
X_IN0 = min(-USB_OVERHANG - CLR, TIP_FACE_X - TIP_RECESS + WALL)   # shroud end
# Compact block (Jason, 11-16): the LTR390 and the battery share the strip beside the Feather's
# +Y edge, which the battery JST-PH plug needs anyway. The plug sits at X 6.8-14.7; the battery
# starts just past it and lies behind the LTR390. Next to the lid lip the fence is dropped
# (the lip itself locates the battery there).
PH_X1 = 14.74                                          # end of the JST-PH socket/plug (vendor model)
BAT_X0 = PH_X1 + BAT_PH_GAP
BAT_Y0 = PCB_W + QT_EDGE_WRAP
LIP_STACK = LID_LIP_T + LID_LIP_CLR
X_IN1 = max(PCB_L + CLR, BAT_X0 + BAT_L + BAT_FENCE_CLR + LIP_STACK)
LTR_X0 = X_IN1 - CLR - LTR_L                           # breakout at the far end, QT socket toward the USB end
LTR_Y0 = BAT_Y0 + (BAT_W - LTR_W) / 2                  # centred under the battery
Y_IN0 = -CLR
Y_IN1 = max(PCB_W + PH_PLUG_ROOM + CLR, LTR_Y0 + LTR_W + CLR, BAT_Y0 + BAT_W + BAT_FENCE_CLR + LIP_STACK)

X0, X1 = X_IN0 - WALL, X_IN1 + WALL
Y0, Y1 = Y_IN0 - WALL, Y_IN1 + WALL
OUT_L, OUT_W, OUT_T = X1 - X0, Y1 - Y0, Z_IN + LID_T
CLIP_ZONE = ((X0 + X1) / 2 - CLIP_HALF, (X0 + X1) / 2 + CLIP_HALF)

Z_LTR_FRONT = FRONT_T + LTR_CONN_H + CLR
Z_LTR_BACK = Z_LTR_FRONT + LTR_T
Z_CHIP = Z_LTR_FRONT - LTR_CHIP_H
# battery behind the LTR390: board back + clearance + lead + battery + tape
Z_IN = max(Z_IN, Z_LTR_BACK + CLR + BAT_LEAD_ALLOW + BAT_T + BAT_TAPE_T)
OUT_T = Z_IN + LID_T
SENSOR_XY = (LTR_X0 + LTR_CHIP[0], LTR_Y0 + LTR_CHIP[1])
tan_t = math.tan(math.radians(SENSOR_UNSHADED_DEG))
R_HOLE_IN = max(SENSOR_MIN_HOLE / 2, SENSOR_ACTIVE_R + (Z_CHIP - FRONT_T) * tan_t)
R_HOLE_OUT = max(SENSOR_MIN_HOLE / 2, SENSOR_ACTIVE_R + Z_CHIP * tan_t)

BAT_Z1 = Z_IN - BAT_TAPE_T
BAT_Z0 = BAT_Z1 - BAT_T

USB_ZC = Z_PCB_FRONT + sum(USB_Z_MODEL) / 2
OPEN_W = max(TIP_W, HEAD_W) + TIP_TOL + 2 * CLR
OPEN_H = max(TIP_H, HEAD_H) + TIP_TOL + 2 * CLR
TIP_PROUD = X0 - TIP_FACE_X     # >0: tip face stands proud of the end face; <0: recessed


# ============================================================================
# helpers
# ============================================================================
def box(x0, x1, y0, y1, z0, z1) -> Manifold:
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def cyl(x, y, z0, z1, d, d_top=None) -> Manifold:
    r0 = d / 2
    r1 = r0 if d_top is None else d_top / 2
    return Manifold.cylinder(z1 - z0, r0, r1, SEG).translate((x, y, z0))


def rrect(x0, x1, y0, y1, r) -> CrossSection:
    r = min(r, (x1 - x0) / 2 - 1e-3, (y1 - y0) / 2 - 1e-3)
    return CrossSection.square((x1 - x0 - 2 * r, y1 - y0 - 2 * r)).translate((x0 + r, y0 + r)).offset(
        r, JoinType.Round, circular_segments=SEG)


def rbox(x0, x1, y0, y1, z0, z1, r) -> Manifold:
    return Manifold.extrude(rrect(x0, x1, y0, y1, r), z1 - z0).translate((0, 0, z0))


def union(parts):
    return Manifold.batch_boolean(parts, __import__("manifold3d").OpType.Add) if parts else Manifold()


# ============================================================================
# parts (keep-outs used for the fit check and the preview)
# ============================================================================
def feather() -> Manifold:
    p = [box(0, PCB_L, 0, PCB_W, Z_PCB_FRONT, Z_PCB_BACK)]
    for _, x0, x1, y0, y1, h in FEATHER_FRONT_PARTS:
        p.append(box(x0, x1, y0, y1, Z_PCB_FRONT - h, Z_PCB_FRONT))
    for _, x0, x1, y0, y1, h in FEATHER_BACK_PARTS:
        z0 = Z_PCB_FRONT + USB_Z_MODEL[0] if x0 < 0 else Z_PCB_BACK
        p.append(box(x0, x1, y0, y1, z0, Z_PCB_BACK + h))
    pcb = union(p)
    for x, y, d in FEATHER_HOLES:
        pcb = pcb - cyl(x, y, Z_PCB_FRONT - 0.01, Z_PCB_BACK + 0.01, d)
    return pcb


def stemma_plug() -> Manifold:  # plug + cable stub on the Feather's top-entry socket
    return box(21.43, 24.36, 8.37, 14.37, Z_PCB_BACK + 4.30, STEMMA_TOP)


def ph_plug() -> Manifold:  # battery plug + wire bend past the PCB edge
    return box(6.84, 14.74, PCB_W, PCB_W + PH_PLUG_ROOM, Z_PCB_BACK, PH_TOP)


def mag_tip() -> Manifold:
    return box(TIP_FACE_X, -USB_OVERHANG, USB_Y - TIP_W / 2, USB_Y + TIP_W / 2,
               USB_ZC - TIP_H / 2, USB_ZC + TIP_H / 2)


def ltr() -> Manifold:
    x, y = LTR_X0, LTR_Y0
    b = box(x, x + LTR_L, y, y + LTR_W, Z_LTR_FRONT, Z_LTR_BACK)
    for h in LTR_HOLES:
        b = b - cyl(x + h[0], y + h[1], Z_LTR_FRONT - 0.01, Z_LTR_BACK + 0.01, 2.5)
    chip = box(SENSOR_XY[0] - 1, SENSOR_XY[0] + 1, SENSOR_XY[1] - 1, SENSOR_XY[1] + 1, Z_CHIP, Z_LTR_FRONT)
    # side-entry sockets at both short edges (6.0 wide, 4.25 deep)
    c1 = box(x, x + 4.25, y + 8.89 - 3, y + 8.89 + 3, Z_LTR_FRONT - LTR_CONN_H, Z_LTR_FRONT)
    c2 = box(x + LTR_L - 4.25, x + LTR_L, y + 8.89 - 3, y + 8.89 + 3, Z_LTR_FRONT - LTR_CONN_H, Z_LTR_FRONT)
    small = box(x + 6.5, x + 19, y + 4.5, y + 13.3, Z_LTR_FRONT - 1.45, Z_LTR_FRONT)  # passives, SOT23
    return union([b, chip, c1, c2, small])


def qt_corridor() -> Manifold:
    """Room the QT cable needs: up off the Feather's top-entry plug, across the back to the +Y
    edge, round the edge to the front plane, then along to the breakout's plug."""
    x0, x1 = 21.43, 24.36
    c = 2.0  # cable bundle allowance
    run = box(x0, x1, 14.37, PCB_W + c, STEMMA_TOP - c, STEMMA_TOP)
    down = box(x0, x1, PCB_W + 0.05, PCB_W + c, FRONT_T + CLR, STEMMA_TOP)
    ly = LTR_Y0 + 8.89
    front = box(QT_SLACK_X1, max(x1, LTR_X0 - LTR_QT_PLUG_L), PCB_W + 0.05, ly + 1.0,
                FRONT_T + CLR, FRONT_T + CLR + c)
    return union([run, down, front])


def qt_slack() -> Manifold:
    """Where the spare length of the 100 mm QT cable (and the battery lead) loops: the free
    corner beside the tip shroud, in front of the battery JST-PH plug."""
    return box(X_IN0 + 2 * CLR, QT_SLACK_X1, PCB_W + 0.7, Y_IN1 - 2 * CLR,
               FRONT_T + CLR + 0.05, Z_IN - LID_LIP_H - CLR)


def ltr_plug() -> Manifold:  # QT plug in the breakout's Feather-side socket
    return box(LTR_X0 - LTR_QT_PLUG_L, LTR_X0, LTR_Y0 + 8.89 - 2.6, LTR_Y0 + 8.89 + 2.6, Z_LTR_FRONT - LTR_CONN_H, Z_LTR_FRONT)


def battery() -> Manifold:
    return box(BAT_X0, BAT_X0 + BAT_L, BAT_Y0, BAT_Y0 + BAT_W, BAT_Z0 - BAT_LEAD_ALLOW, BAT_Z1)


# ============================================================================
# body
# ============================================================================
def body() -> Manifold:
    shell = rbox(X0, X1, Y0, Y1, 0, Z_IN, CORNER_R)
    cavity = rbox(X_IN0, X_IN1, Y_IN0, Y_IN1, FRONT_T, Z_IN + 1, 0.5)
    b = shell - cavity
    add = []
    # Feather: locating standoffs + pins at the module end holes
    for x, y, d in FEATHER_HOLES[2:]:
        add.append(cyl(x, y, FRONT_T - 0.01, Z_PCB_FRONT, STANDOFF_D))
        add.append(cyl(x, y, Z_PCB_FRONT - 0.01, Z_PCB_FRONT + PIN_LEN, FEATHER_PIN_D[d]))
    # Feather: edge ledges at the USB end (clear of the button flexures)
    lx, lw = EDGE_LEDGE
    add.append(box(0.3, 0.3 + lx, Y_IN0 - 0.01, lw, FRONT_T - 0.01, Z_PCB_FRONT))
    add.append(box(0.3, 0.3 + lx, PCB_W - lw, PCB_W + CLR + 0.01, FRONT_T - 0.01, Z_PCB_FRONT))
    # LTR390: standoffs + pins
    for hx, hy in LTR_HOLES:
        add.append(cyl(LTR_X0 + hx, LTR_Y0 + hy, FRONT_T - 0.01, Z_LTR_FRONT, LTR_STANDOFF_D))
        add.append(cyl(LTR_X0 + hx, LTR_Y0 + hy, Z_LTR_FRONT - 0.01, Z_LTR_FRONT + PIN_LEN, LTR_PIN_D))
    b = union([b] + add)

    cut = []
    # TFT window with an outward chamfer
    x0, x1, y0, y1 = TFT_WIN
    c = TFT_CHAMFER
    win = Manifold.hull(union([box(x0, x1, y0, y1, c, FRONT_T + 0.01),
                               box(x0 - c, x1 + c, y0 - c, y1 + c, -0.01, 0.0)]))
    cut.append(win)
    # sensor hole: cone that keeps rays up to SENSOR_UNSHADED_DEG unshaded
    sx, sy = SENSOR_XY
    cut.append(cyl(sx, sy, -0.01, FRONT_T + 0.01, 2 * R_HOLE_OUT, 2 * R_HOLE_IN))
    # reset pin-hole
    cut.append(cyl(*RESET_XY, -0.01, FRONT_T + 0.01, RESET_HOLE_D))
    # USB-C / magnetic head opening in the end wall
    ow, oh = OPEN_W, OPEN_H
    opening = Manifold.extrude(rrect(USB_Y - ow / 2, USB_Y + ow / 2, USB_ZC - oh / 2, USB_ZC + oh / 2, OPENING_R),
                               WALL + 0.02)  # in (Y, Z) plane, extruded along +W
    # map (u=Y, v=Z, w) -> (X, Y, Z): rotate so extrusion runs along X
    opening = opening.transform(np.array([[0, 0, 1, X0 - 0.01], [1, 0, 0, 0], [0, 1, 0, 0]], dtype=float))
    cut.append(opening)
    # button flexure slots (U shape: open toward the hinge at FLEX_X0)
    for _, bx, by in BUTTONS:
        ty0, ty1 = by - FLEX_W / 2, by + FLEX_W / 2
        s = FLEX_SLOT
        u = union([box(FLEX_X0, FLEX_X1 + s, ty0 - s, ty0, -0.01, FRONT_T + 0.01),
                   box(FLEX_X0, FLEX_X1 + s, ty1, ty1 + s, -0.01, FRONT_T + 0.01),
                   box(FLEX_X1, FLEX_X1 + s, ty0 - s, ty1 + s, -0.01, FRONT_T + 0.01)])
        cut.append(u)
        # thin the tab from the inside
        cut.append(box(FLEX_X0, FLEX_X1, ty0, ty1, FLEX_T, FRONT_T + 0.01))
    # fingernail notch on the rim at the far end (away from the dock end)
    cut.append(box(X1 - WALL - 0.01, X1 + 0.01, USB_Y - 4, USB_Y + 4, Z_IN - 1.0, Z_IN + 0.01))
    b = b - union(cut)

    # nubs on the flexure tabs
    nubs = [cyl(bx, by, FLEX_T - 0.01, Z_PCB_FRONT - FRONT_COMP_H - NUB_GAP, NUB_D) for _, bx, by in BUTTONS]
    return union([b] + nubs)


# ============================================================================
# lid
# ============================================================================
def lid() -> Manifold:
    plate = rbox(X0, X1, Y0, Y1, Z_IN, Z_IN + LID_T, CORNER_R)
    o = LID_LIP_CLR
    lip_outer = rbox(X_IN0 + o, X_IN1 - o, Y_IN0 + o, Y_IN1 - o, Z_IN - LID_LIP_H, Z_IN + 0.01, 0.5)
    lip_inner = rbox(X_IN0 + o + LID_LIP_T, X_IN1 - o - LID_LIP_T, Y_IN0 + o + LID_LIP_T, Y_IN1 - o - LID_LIP_T,
                     Z_IN - LID_LIP_H - 1, Z_IN + 0.02, 0.3)
    parts = [plate, lip_outer - lip_inner]
    # posts pressing the Feather PCB at its four mounting holes
    for x, y, _ in FEATHER_HOLES:
        parts.append(cyl(x, y, Z_PCB_BACK - LID_POST_PRELOAD, Z_IN + 0.01, LID_POST_D))
    # battery locating fence (does not touch the battery faces)
    f, t = BAT_FENCE_CLR, BAT_FENCE_T
    fx0, fx1 = BAT_X0 - f, BAT_X0 + BAT_L + f
    fy0, fy1 = BAT_Y0 - f, BAT_Y0 + BAT_W + f
    ring = box(fx0 - t, fx1 + t, fy0 - t, fy1 + t, Z_IN - BAT_FENCE_H, Z_IN + 0.01) - \
        box(fx0, fx1, fy0, fy1, Z_IN - BAT_FENCE_H - 1, Z_IN + 0.02)
    # opening in the fence for the battery lead (at the -X end, toward the JST-PH plug)
    cy = (fy0 + fy1) / 2
    ring = ring - box(fx0 - t - 0.1, fx0 + 0.1, cy - 4, cy + 4, Z_IN - BAT_FENCE_H - 1, Z_IN + 0.02)
    parts.append(ring ^ rbox(X_IN0 + o, X_IN1 - o, Y_IN0 + o, Y_IN1 - o, Z_IN - LID_LIP_H - 1, Z_IN + 0.02, 0.5))
    return union(parts)


# ============================================================================
# fit check
# ============================================================================
def fit_report(bd: Manifold, ld: Manifold) -> list[str]:
    parts = {
        "Feather (board + components)": feather(),
        "magnetic tip": mag_tip(),
        "Feather STEMMA plug + cable": stemma_plug(),
        "battery JST-PH plug": ph_plug(),
        "LTR390 breakout": ltr(),
        "QT plug at LTR390": ltr_plug(),
        "battery (+ lead allowance)": battery(),
        "QT cable corridor": qt_corridor(),
        "QT cable slack zone": qt_slack(),
    }
    # contacts that are intended (the part rests on or is pressed by the enclosure)
    intended = {("Feather (board + components)", "body"), ("Feather (board + components)", "lid"),
                ("LTR390 breakout", "body")}
    lines = ["Fit check (manifold3d boolean intersection + minimum gap)", ""]
    lines.append(f"{'part':34s} {'vs':5s} {'overlap mm3':>12s} {'min gap mm':>11s}  note")
    ok = True
    for name, p in parts.items():
        for other, m in (("body", bd), ("lid", ld)):
            ov = (p ^ m).volume()
            gap = p.min_gap(m, 5.0)
            note = ""
            if ov > 1e-3:
                note = "INTERFERENCE"
                ok = False
            elif (name, other) in intended:
                note = "intended contact (support / retention)"
            elif gap < CLR - 1e-3:
                note = f"below {CLR} clearance"
                ok = False
            lines.append(f"{name:34s} {other:5s} {ov:12.4f} {gap:11.3f}  {note}")
    # parts against each other
    lines.append("")
    pairs = [("battery (+ lead allowance)", "LTR390 breakout"), ("battery (+ lead allowance)", "Feather (board + components)"),
             ("QT plug at LTR390", "Feather (board + components)"), ("battery JST-PH plug", "battery (+ lead allowance)"),
             ("battery JST-PH plug", "LTR390 breakout"), ("QT cable corridor", "battery (+ lead allowance)"),
             ("QT cable corridor", "LTR390 breakout"), ("QT cable corridor", "battery JST-PH plug"),
             ("QT cable slack zone", "magnetic tip"), ("QT cable slack zone", "battery JST-PH plug"),
             ("QT cable slack zone", "Feather (board + components)"), ("QT cable slack zone", "battery (+ lead allowance)")]
    for a, b in pairs:
        ov = (parts[a] ^ parts[b]).volume()
        gap = parts[a].min_gap(parts[b], 5.0)
        if ov > 1e-3:
            ok = False
        lines.append(f"{a} vs {b}: overlap {ov:.4f} mm3, min gap {gap:.3f} mm")
    # lid vs body
    ov = (bd ^ ld).volume()
    gap = bd.min_gap(ld, 5.0)
    lip_only = ld - box(X0 - 1, X1 + 1, Y0 - 1, Y1 + 1, Z_IN - 0.01, Z_IN + LID_T + 1)
    lip_gap = (lip_only ^ box(X0 - 1, X1 + 1, Y0 - 1, Y1 + 1, Z_IN - LID_LIP_H, Z_IN)).min_gap(bd, 5.0)
    lines.append(f"lid vs body: overlap {ov:.4f} mm3; lid plate rests on the rim (gap 0); "
                 f"lip-to-wall gap {lip_gap:.3f} mm (set {LID_LIP_CLR})")
    if ov > 1e-3:
        ok = False
    # nub vs button
    lines.append(f"flexure nub to button top at rest: {NUB_GAP:.2f} mm; tab {FLEX_T} mm thick, "
                 f"{FLEX_X1 - FLEX_X0:.1f} mm long")
    # sensor shading
    lines.append(f"sensor chip top {Z_CHIP:.2f} mm below the front face; hole {2 * R_HOLE_IN:.1f} mm at the inner "
                 f"face, {2 * R_HOLE_OUT:.1f} mm at the outer face; no shading up to {SENSOR_UNSHADED_DEG:.0f} deg "
                 f"from the normal for the photodiode area (r = {SENSOR_ACTIVE_R} mm)")
    lines.append(f"magnetic tip face vs end face: {TIP_PROUD:+.2f} mm (+ = proud, - = recessed); "
                 f"end opening {OPEN_W:.1f} x {OPEN_H:.1f} for a {HEAD_W:.0f} x {HEAD_H:.0f} head")
    sl = qt_slack().bounding_box()
    route = (14.37 - 8.37) / 2 + (PCB_W - 11.4) + (STEMMA_TOP - FRONT_T) + (22.9 - QT_SLACK_X1) \
        + (LTR_X0 - LTR_QT_PLUG_L - QT_SLACK_X1) + (LTR_Y0 + 8.89 - PCB_W)
    lines.append(f"QT cable: direct route ~{route - 2 * (22.9 - QT_SLACK_X1):.0f} mm; a {QT_CABLE_L:.0f} mm cable "
                 f"leaves ~{QT_CABLE_L - route + 2 * (22.9 - QT_SLACK_X1):.0f} mm of slack, looped in the zone "
                 f"{sl[3] - sl[0]:.0f} x {sl[4] - sl[1]:.0f} x {sl[5] - sl[2]:.0f} mm beside the shroud")
    lines.append("")
    lines.append("RESULT: " + ("PASS" if ok else "FAIL"))
    return lines


# ============================================================================
# export + preview
# ============================================================================
def write_stl(m: Manifold, path: str, flip_for_print: bool = False):
    if flip_for_print:  # lid: put the outer face on the bed
        m = m.mirror((0, 0, 1)).translate((0, 0, Z_IN + LID_T))
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]
    t = np.asarray(mesh.tri_verts)
    with open(path, "wb") as f:
        f.write(b"D-Light badge enclosure".ljust(80, b" "))
        f.write(struct.pack("<I", len(t)))
        for a, b, c in t:
            n = np.cross(v[b] - v[a], v[c] - v[a])
            ln = np.linalg.norm(n)
            n = n / ln if ln else n
            f.write(struct.pack("<12fH", *n, *v[a], *v[b], *v[c], 0))


def polys(cs: CrossSection):
    return [np.asarray(p) for p in cs.to_polygons()]


def preview(bd: Manifold, ld: Manifold, path: str):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon

    fig = plt.figure(figsize=(13, 13), dpi=130)
    gs = fig.add_gridspec(3, 2, height_ratios=[1.25, 0.9, 1.0], width_ratios=[1.25, 1])

    def fill(ax, cs, **kw):
        for p in polys(cs):
            ax.add_patch(Polygon(p, closed=True, **kw))

    def dim(ax, p0, p1, text, off=(0, 0), color="k"):
        ax.annotate("", p0, p1, arrowprops=dict(arrowstyle="<->", color=color, lw=0.8))
        ax.text((p0[0] + p1[0]) / 2 + off[0], (p0[1] + p1[1]) / 2 + off[1], text, ha="center", va="center",
                fontsize=7.5, color=color, bbox=dict(fc="white", ec="none", pad=0.5))

    def xsec(m, x):
        return m.rotate((0, 90, 0)).slice(-x)  # 2D coords: (Z, Y)

    parts_col = ((feather(), "#2a6f3e"), (ltr(), "#5b2a6f"), (battery(), "#c9a227"), (mag_tip(), "#999"),
                 (stemma_plug(), "#e07b39"), (ltr_plug(), "#e07b39"), (ph_plug(), "#e07b39"),
                 (qt_corridor(), "#9ecae1"))

    # ---- front view ----
    ax = fig.add_subplot(gs[0, 0])
    fill(ax, bd.project(), fc="#e8e2d0", ec="k", lw=0.8)
    face = bd.slice(0.05)
    outline = rrect(X0, X1, Y0, Y1, CORNER_R)
    fill(ax, outline - face, fc="#222", ec="k", lw=0.5)  # openings at the face
    tabs = bd.slice(0.4) - bd.slice(1.2)
    fill(ax, tabs, fc="#b9c7d6", ec="#456", lw=0.5)
    ax.set_title("Front (screen and sensor face)\ndark = openings, blue = button flexure tabs", fontsize=9)
    dim(ax, (X0, Y0 - 4), (X1, Y0 - 4), f"{OUT_L:.1f}")
    dim(ax, (X1 + 4, Y0), (X1 + 4, Y1), f"{OUT_W:.1f}", off=(3, 0))
    x0, x1, y0, y1 = TFT_WIN
    ax.text((x0 + x1) / 2, (y0 + y1) / 2, f"screen\n{x1 - x0:.1f} x {y1 - y0:.1f}", color="w", fontsize=7.5,
            ha="center", va="center")
    sx, sy = SENSOR_XY
    ax.text(sx, sy + R_HOLE_OUT + 2.5, f"sensor hole {2 * R_HOLE_OUT:.1f} -> {2 * R_HOLE_IN:.1f}", fontsize=7.5,
            ha="center")
    ax.text(RESET_XY[0], RESET_XY[1] + 3, "reset", fontsize=7, ha="center")
    dim(ax, (X0, Y1 + 8), (sx, Y1 + 8), f"end face to sensor centre {sx - X0:.1f}")
    dim(ax, (X1 + 9, Y0), (X1 + 9, sy), f"{sy - Y0:.1f}", off=(3, 0))
    for nm, bx, by in BUTTONS:
        ax.text(bx - 2.5, by, nm, fontsize=6.5, ha="center", va="center", color="#123")
    ax.text(X0 - 1, USB_Y, "USB-C\nend", ha="right", va="center", fontsize=7.5)
    ax.set_xlim(X0 - 9, X1 + 16)
    ax.set_ylim(Y0 - 8, Y1 + 12)
    ax.set_aspect("equal")
    ax.invert_yaxis()
    ax.axis("off")

    # ---- USB-C end view ----
    ax = fig.add_subplot(gs[0, 1])
    end = bd.rotate((0, 90, 0)).slice(-(X0 + 0.3))
    endl = ld.rotate((0, 90, 0)).slice(-(X0 + 0.3))
    for cs, col in ((end, "#e8e2d0"), (endl, "#d9cfb0")):
        for p in polys(cs):
            ax.add_patch(Polygon(np.c_[p[:, 1], p[:, 0]], closed=True, fc=col, ec="k", lw=0.5))
    for p in polys(mag_tip().rotate((0, 90, 0)).slice(USB_OVERHANG + 0.5)):
        ax.add_patch(Polygon(np.c_[p[:, 1], p[:, 0]], closed=True, fc="#999", ec="k", lw=0.5))
    ax.set_title("USB-C end face (dock side), flat and square", fontsize=9)
    ow, oh = OPEN_W, OPEN_H
    dim(ax, (USB_Y - ow / 2, OUT_T + 2), (USB_Y + ow / 2, OUT_T + 2), f"opening {ow:.1f} x {oh:.1f}")
    dim(ax, (Y0, -2.5), (Y1, -2.5), f"{OUT_W:.1f}")
    dim(ax, (Y1 + 2.5, 0), (Y1 + 2.5, OUT_T), f"{OUT_T:.1f}", off=(2.5, 0))
    ax.set_xlim(Y0 - 2, Y1 + 8)
    ax.set_ylim(OUT_T + 5, -5)
    ax.set_aspect("equal")
    ax.axis("off")

    # ---- long section through the Feather centre line ----
    ax = fig.add_subplot(gs[1, :])
    def sec(m, y):
        return m.rotate((-90, 0, 0)).slice(-y)  # 2D coords: (X, Z)
    fill(ax, sec(bd, USB_Y), fc="#e8e2d0", ec="k", lw=0.6)
    fill(ax, sec(ld, USB_Y), fc="#d9cfb0", ec="k", lw=0.6)
    for m, col in parts_col:
        fill(ax, sec(m, USB_Y), fc=col, ec="k", lw=0.3, alpha=0.85)
    ax.set_title(f"Long section along the Feather centre line (Y = {USB_Y}). Green Feather, grey magnetic tip, "
                 "orange plugs", fontsize=9)
    dim(ax, (X1 + 3, 0), (X1 + 3, OUT_T), f"{OUT_T:.1f}", off=(3, 0))
    dim(ax, (X0 - 3, 0), (X0 - 3, USB_ZC), f"USB axis {USB_ZC:.1f}", off=(-7, 0))
    ax.plot([CLIP_ZONE[0], CLIP_ZONE[1]], [Z_IN + LID_T + 0.6] * 2, color="#c84", lw=3)
    ax.text((CLIP_ZONE[0] + CLIP_ZONE[1]) / 2, Z_IN + LID_T + 2.6,
            f"flat clip zone on the lid back, {CLIP_ZONE[0] - X0:.0f}-{CLIP_ZONE[1] - X0:.0f} mm from the USB end",
            fontsize=7.5, ha="center")
    ax.set_xlim(X0 - 16, X1 + 12)
    ax.set_ylim(OUT_T + 4, -3)
    ax.set_aspect("equal")
    ax.axis("off")

    # ---- two cross sections ----
    for k, (xs, title) in enumerate(((22.9, "through the QT cable path"), (SENSOR_XY[0], "through the sensor"))):
        ax = fig.add_subplot(gs[2, k])
        for m, col in ((bd, "#e8e2d0"), (ld, "#d9cfb0")) + parts_col:
            for p in polys(xsec(m, xs)):
                ax.add_patch(Polygon(np.c_[p[:, 1], p[:, 0]], closed=True, fc=col, ec="k", lw=0.5, alpha=0.9))
        ax.set_title(f"Cross section {title} ({xs - X0:.1f} from the USB end)\n"
                     "green Feather, purple LTR390, yellow battery, light blue = QT cable room", fontsize=8.5)
        if k == 1:
            dim(ax, (SENSOR_XY[1] + 7, 0), (SENSOR_XY[1] + 7, Z_CHIP), f"chip {Z_CHIP:.1f}", off=(4, 0))
            ax.annotate(f"open cone, {SENSOR_UNSHADED_DEG:.0f} deg", (SENSOR_XY[1] - R_HOLE_OUT, 0.2), (Y0 + 8, -4),
                        fontsize=7.5, arrowprops=dict(arrowstyle="->", lw=0.6))
        ax.set_xlim(Y0 - 2, Y1 + 9)
        ax.set_ylim(OUT_T + 2, -7)
        ax.set_aspect("equal")
        ax.axis("off")

    fig.suptitle(f"D-Light badge enclosure  {OUT_L:.1f} x {OUT_W:.1f} x {OUT_T:.1f} mm  (all mm; parametric, "
                 "values marked ASSUMED in badge_enclosure.py are unmeasured)", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(path)


def main():
    os.makedirs(OUT, exist_ok=True)
    bd, ld = body(), lid()
    for nm, m in (("body", bd), ("lid", ld)):
        if m.status().name != "NoError":
            sys.exit(f"{nm} is not a valid solid: {m.status()}")
    rep = fit_report(bd, ld)
    head = [f"outer size {OUT_L:.2f} x {OUT_W:.2f} x {OUT_T:.2f} mm (L x W x T)",
            f"body volume {bd.volume() / 1000:.2f} cm3, lid volume {ld.volume() / 1000:.2f} cm3", ""]
    text = "\n".join(head + rep) + "\n"
    print(text)
    with open(os.path.join(OUT, "fit_report.txt"), "w") as f:
        f.write(text)
    write_stl(bd, os.path.join(OUT, "badge_body.stl"))
    write_stl(ld, os.path.join(OUT, "badge_lid.stl"), flip_for_print=True)
    preview(bd, ld, os.path.join(OUT, "badge_preview.png"))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
