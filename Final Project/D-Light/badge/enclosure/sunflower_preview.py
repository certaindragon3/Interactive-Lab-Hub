"""Sunflower form for the D-Light badge: PREVIEW ONLY (not a print file yet).

Proposal: a "flower lid". It is the normal lid (same lip, posts and battery fence), but its back
plate is cut as a sunflower: a centre disc whose diameter is the block's long side, plus petals.
The petals lie in the back plane, behind the sensor chip, so they cannot shade the sensor or cover
anything on the front, and the back stays flat for the clip. The plain rectangular lid stays for
fit-testing the box; the flower lid swaps in afterwards and can be reprinted freely.

Run from this folder:

    uv run --with manifold3d --with numpy --with matplotlib python sunflower_preview.py

Writes out/sunflower_preview.png and prints the numbers.
"""

from __future__ import annotations

import math
import os

import numpy as np
from manifold3d import CrossSection, Manifold

import badge_enclosure as E

# ---------------------------------------------------------------------------
# PARAMETERS (all assumed design choices)
# ---------------------------------------------------------------------------
DISC_D = E.OUT_L            # Jason: the block's long side is the centre disc's diameter
PETAL_L = 14.0              # petal length past the disc
PETAL_W = 12.0              # petal width at its widest
N_PETALS = 18               # petals on a full circle (some are left out at the USB-C end)
OPEN_HALF_DEG = 70.0        # no petals within this angle of the USB-C direction (dock and stem side)
PLA_DENSITY = 1.24          # g/cm3
# part masses for the hanging balance (vendor weights where known)
M_BATTERY = 8.2             # g, Adafruit 2750
M_FEATHER = 6.0             # g, assumed (not listed for 5691)
M_LTR = 1.2                 # g, assumed
M_TIP = 0.9                 # g, Adafruit 5524
BAR_PIN_L = 28.0            # bar pin length

XC, YC = (E.X0 + E.X1) / 2, (E.Y0 + E.Y1) / 2


def petal(angle_deg: float) -> CrossSection:
    """Pointed petal from the disc edge outwards."""
    a = math.radians(angle_deg)
    r0, r1 = DISC_D / 2 - 3.0, DISC_D / 2 + PETAL_L
    pts = []
    for t in np.linspace(0, 1, 24):
        r = r0 + (r1 - r0) * t
        w = PETAL_W / 2 * math.sin(math.pi * t) ** 0.8
        pts.append((r, w))
    pts += [(r, -w) for r, w in reversed(pts)]
    c, s = math.cos(a), math.sin(a)
    poly = [(XC + r * c - w * s, YC + r * s + w * c) for r, w in pts]
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
    if area < 0:
        poly.reverse()
    return CrossSection([poly])


def flower_outline() -> CrossSection:
    cs = CrossSection.circle(DISC_D / 2, 128).translate((XC, YC))
    for i in range(N_PETALS):
        ang = i * 360 / N_PETALS
        d = abs((ang - 180 + 180) % 360 - 180)  # angle from the USB-C direction (-X)
        if d <= OPEN_HALF_DEG:
            continue
        cs = cs + petal(ang)
    # keep the USB-C end flat: nothing past the end face or the long walls in the dock zone
    keep = CrossSection.square((400, 400)).translate((E.X0, -200))
    cs = cs ^ keep
    return cs + E.rrect(E.X0, E.X1, E.Y0, E.Y1, E.CORNER_R)


def flower_lid() -> Manifold:
    plate = Manifold.extrude(flower_outline(), E.LID_T).translate((0, 0, E.Z_IN))
    return E.lid() + plate


def centroid(m: Manifold):
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]
    t = np.asarray(mesh.tri_verts)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    vol = np.einsum("ij,ij->i", a, np.cross(b, c)) / 6
    cen = (a + b + c) / 4
    return (cen * vol[:, None]).sum(0) / vol.sum(), vol.sum()


def main():
    bd, fl = E.body(), flower_lid()
    assert fl.status().name == "NoError"
    items = []
    for m in (bd, fl):
        c, v = centroid(m)
        items.append((v / 1000 * PLA_DENSITY, c))
    for m, mass in ((E.battery(), M_BATTERY), (E.feather(), M_FEATHER), (E.ltr(), M_LTR), (E.mag_tip(), M_TIP)):
        c, _ = centroid(m)
        items.append((mass, c))
    total = sum(w for w, _ in items)
    com = sum(w * c for w, c in items) / total
    bb = flower_outline().bounds()
    flower_w = bb[3] - bb[1]
    flower_h = bb[2] - bb[0]
    reach = math.hypot(bb[2] - XC, 0) * 2
    # clip: worn USB-C end DOWN (+X up). Bar pin across the badge, above the centre of mass.
    clip_x = com[0] + 12.0
    clip = (clip_x, com[1])
    plastic = sum(w for w, _ in items[:2])
    lines = [
        f"flower outline {flower_h:.1f} (USB-C end to top petal) x {flower_w:.1f} (across) mm",
        f"petal circle diameter {DISC_D + 2 * PETAL_L:.1f} mm (centre disc {DISC_D:.1f} mm)",
        f"thickness unchanged: {E.OUT_T:.1f} mm (petals are the lid plate, {E.LID_T} mm)",
        f"mass estimate {total:.1f} g (plastic {plastic:.1f} g PLA, 100% walls; infill lowers it)",
        f"centre of mass X {com[0] - E.X0:.1f} from the USB-C end, Y {com[1] - E.Y0:.1f} from the Feather-side wall",
        f"bar pin centre X {clip[0] - E.X0:.1f} from the USB-C end, Y {clip[1] - E.Y0:.1f}; "
        f"{clip[0] - com[0]:.0f} mm above the centre of mass when worn USB-C end down",
        f"petals left out within {OPEN_HALF_DEG:.0f} deg of the USB-C direction",
    ]
    # dock rail zone: the first 10 mm from the USB-C end along both long walls must stay clear
    out = flower_outline() - E.rrect(E.X0, E.X1, E.Y0, E.Y1, E.CORNER_R)
    lowest = out.bounds()[0] - E.X0
    lines.append(f"lowest petal starts {lowest:.1f} mm from the USB-C end (dock rail zone: first 10 mm)")
    print("\n".join(lines))
    draw(bd, fl, com, clip, lines)


def draw(bd, fl, com, clip, lines):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, Circle, Rectangle

    def fill(ax, cs, rot, **kw):
        for p in cs.to_polygons():
            p = np.asarray(p)
            ax.add_patch(Polygon(rot(p), closed=True, **kw))

    # worn orientation: USB-C end down. Plot coords: horizontal = Y, vertical = X (up).
    front = lambda p: np.c_[p[:, 1], p[:, 0]]
    back = lambda p: np.c_[-p[:, 1], p[:, 0]]  # mirror: seen from behind

    fig, axs = plt.subplots(1, 3, figsize=(15, 7.2), dpi=130, gridspec_kw=dict(width_ratios=[1, 1, 0.75]))
    # front
    ax = axs[0]
    fill(ax, flower_outline(), front, fc="#f2c12e", ec="#8a6a00", lw=0.8)
    fill(ax, bd.project(), front, fc="#6b4a2b", ec="k", lw=0.8)
    face = bd.slice(0.05)
    outline = E.rrect(E.X0, E.X1, E.Y0, E.Y1, E.CORNER_R)
    fill(ax, outline - face, front, fc="#111", ec="k", lw=0.5)
    fill(ax, bd.slice(0.4) - bd.slice(1.2), front, fc="#b08a60", ec="#333", lw=0.4)
    sx, sy = E.SENSOR_XY
    ax.add_patch(Circle((sy, sx), E.R_HOLE_OUT, fc="none", ec="#7fd4ff", lw=1.2))
    ax.text(sy, sx - E.R_HOLE_OUT - 3, "sensor (open)", color="w", ha="center", fontsize=7)
    ax.text(E.USB_Y, E.X0 - 4, "USB-C end: flat, no petals (dock)", ha="center", fontsize=8)
    ax.set_title("Worn on the coat, front view (USB-C end down)\nbrown = enclosure block, yellow = flower lid "
                 "behind it", fontsize=9)
    # back
    ax = axs[1]
    fill(ax, flower_outline(), back, fc="#f2c12e", ec="#8a6a00", lw=0.8)
    fill(ax, E.rrect(E.X0, E.X1, E.Y0, E.Y1, E.CORNER_R), back, fc="none", ec="#8a6a00", lw=0.6)
    ax.add_patch(Rectangle((-(clip[1] + BAR_PIN_L / 2), clip[0] - 3), BAR_PIN_L, 6, fc="#888", ec="k", lw=0.6))
    ax.text(-clip[1], clip[0] + 5, f"bar pin {BAR_PIN_L:.0f} mm", ha="center", fontsize=7.5)
    ax.plot([-com[1]], [com[0]], "x", color="r", ms=9, mew=2)
    ax.text(-com[1] + 2, com[0] - 3, "centre of mass", color="r", fontsize=7.5)
    ax.set_title("Back view: flat flower lid, bar pin above the centre of mass", fontsize=9)
    for a in axs[:2]:
        a.set_aspect("equal")
        a.autoscale_view()
        a.margins(0.08)
        a.axis("off")
    # side section through the sensor
    ax = axs[2]
    sec = lambda m: m.rotate((-90, 0, 0)).slice(-E.SENSOR_XY[1])  # (X, Z)
    side = lambda p: np.c_[p[:, 1], p[:, 0]]
    fill(ax, sec(bd), side, fc="#6b4a2b", ec="k", lw=0.5)
    fill(ax, sec(fl), side, fc="#f2c12e", ec="#8a6a00", lw=0.5)
    for m, col in ((E.ltr(), "#5b2a6f"), (E.battery(), "#c9a227")):
        fill(ax, sec(m), side, fc=col, ec="k", lw=0.3)
    zc, xc = E.Z_CHIP, E.SENSOR_XY[0]
    for sgn in (-1, 1):
        a = math.radians(E.SENSOR_UNSHADED_DEG)
        ax.plot([zc, zc - 25 * math.cos(a)], [xc, xc + sgn * 25 * math.sin(a)], color="#7fd4ff", lw=1)
    ax.text(-12, xc + 2, "50 deg cone:\nnothing in it", color="#2a7fb0", fontsize=7.5, ha="center")
    ax.text(E.Z_IN + 6, xc + 26, "petals in the\nback plane", fontsize=7.5, ha="center")
    ax.set_title("Side section through the sensor\n(front to the left)", fontsize=9)
    ax.set_aspect("equal")
    ax.autoscale_view()
    ax.margins(0.1)
    ax.set_xlim(-20, E.OUT_T + 14)
    ax.axis("off")
    fig.suptitle("D-Light badge, sunflower form (PREVIEW, not final): " + lines[0] + "; " + lines[2], fontsize=10)
    fig.text(0.01, 0.035, "   ".join(lines[1:4]), fontsize=7.5)
    fig.text(0.01, 0.01, "   ".join(lines[4:]), fontsize=7.5)
    fig.tight_layout(rect=(0, 0.06, 1, 0.94))
    fig.savefig(os.path.join(E.OUT, "sunflower_preview.png"))


if __name__ == "__main__":
    main()
