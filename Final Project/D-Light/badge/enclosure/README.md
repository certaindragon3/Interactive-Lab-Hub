---
linear: SUN-4
---

# Badge enclosure (first version)

A plain two-part box for the D-Light light badge: a **body** (front plate and walls) and a friction-fit **lid** (back). It holds the ESP32-S3 Reverse TFT Feather, the LTR390 breakout and the 350 mAh LiPo. Modelled on November 16, 2026. **Not printed or fit-tested yet** (that is SUN-7). Some numbers are measured on the real parts (ruler, November 16, 2026); the rest are still assumed (see "Measured values" and "Still unmeasured").

![Dimensioned preview](out/badge_preview.png)

Outer size: **95.1 × 36.7 × 15.6 mm** (length × width × thickness). The first commit was 95.1 × 31.7 × 15.6; the measured battery plug made it 5.0 mm wider, and the thickness is unchanged (15.57 → 15.55) because the battery stack behind the sensor now sets it.

## Files

| File | What it is |
| --- | --- |
| `badge_enclosure.py` | Parametric source. All sizes are named values at the top. It also runs the fit check and draws the preview. |
| `out/badge_body.stl` | Body, already in print orientation: front face on the bed, open side up. |
| `out/badge_lid.stl` | Lid, already in print orientation: outer face on the bed, lip and posts up. |
| `out/badge_preview.png` | Dimensioned preview: front view, long section with all parts, cross-section through the sensor, USB-C end face. |
| `out/fit_report.txt` | Fit check output from the last run. |

## Re-export

```bash
uv run --with manifold3d --with numpy --with matplotlib python badge_enclosure.py
```

Run it from this folder. It rewrites everything in `out/` and prints the fit check, which ends in `RESULT: PASS` or `FAIL`. The model is built with [manifold3d](https://github.com/elalish/manifold), a CSG library installed by `uv` on the fly. OpenSCAD was not used because its Homebrew cask is disabled on current macOS, and this needs no system install.

## Layout

Seen from the front, left to right: the USB-C end, the three buttons D0/D1/D2, the screen window, the reset pin-hole, then the sensor hole. The screen and the sensor face the same way.

- **Feather**: display side faces forward. It sits on two edge ledges at the USB end and on two standoffs with locating pins at the other end (mounting holes 3 and 4). Four lid posts press it from behind at its four mounting holes.
- **LTR390**: sits beside the Feather (past its reset end), sensor side forward, on four standoffs with locating pins. The pins are a light friction fit; add a dot of hot glue if the board moves.
- **Sensor hole**: open, no cover. It is a cone: 7.2 mm at the inner face and 11.0 mm at the outer face. The chip top is 4.2 mm below the front face. The cone is sized so that light arriving up to 50° from straight-on reaches the photodiode without touching the hole wall. The depth comes from the breakout's side-entry QT sockets (2.95 mm tall), which sit between the board and the front plate.
- **Battery**: behind the LTR390, not behind the Feather (see "Deviations"). It is held by foam tape on the lid, inside a low locating fence that does not touch its faces. No screw or post touches it. Gaps: 0.3 mm to the LTR390 board, 0.5 mm to the fence.
- **Cables**: the Feather's STEMMA QT socket is a vertical (top-entry) socket on the back. The QT cable runs from it along the +Y side channel (the free strip beside the Feather), then turns forward in the 9 mm gap between the Feather and the LTR390, into the LTR390's Feather-side socket. The battery lead runs back over the Feather to the JST-PH socket. The PH plug has 10 mm of room past the PCB edge (measured).
- **Buttons D0/D1/D2**: printed flexure tabs in the front plate (0.8 mm thick, 10.4 mm long, hinge at the USB end). A nub under each tab rests 0.1 mm above the button. The buttons themselves sit 1.9 mm behind the outer face, too deep to press through a plain hole.
- **Reset**: a 2 mm pin-hole for a paper clip, so a coat or seat belt cannot reset the badge by accident.
- **USB-C**: a rounded-rectangle opening of 16.1 × 8.1 mm (corner R 1.0) in the end wall. The tip stays in the port. The opening is the measured 15 × 7 mm tip face plus 0.5 mm for ruler tolerance plus 0.3 mm clearance per side; the smallest gap to the tip is 0.36 mm, at the corners. With the assumed protrusion, the tip face sits 0.10 mm behind the end face.
- **Clip**: the lid's back is flat. Glue a bar pin (25–30 mm) or a badge clip in the zone 55–87 mm from the USB end. The zone is printed on the preview.
- **Lid**: friction fit. A 1.2 mm lip goes 2.5 mm into the body with 0.15 mm side clearance. There is a fingernail notch at the far end.

## Fit with the future dock (SUN-9)

The main thread asked for three properties, kept as follows:

1. The USB-C end face is flat and square to the port axis. The tip's position relative to that face is the derived value `TIP_PROUD` (it comes from `TIP_PROTRUSION`, `USB_OVERHANG`, `CLR` and `WALL`). Currently it is −0.10 mm, i.e. recessed.
2. The outer walls are straight and parallel along the whole badge, only rounded at the four vertical corners (R 2 mm), so guide rails can locate on the first 10 mm and more.
3. Nothing protrudes anywhere on the outside. The clip zone starts 55 mm from the USB end and the sensor hole is at 75.6 mm, both well clear of a cradle at that end.

None of these conflicted with fitting the parts.

## Parameters

Source: **vendor** = Adafruit's published PCB file (Eagle `.brd`) or 3D model for the part, or the chip's datasheet; **brief** = SUN-4 requirements; **measured** = Jason, ruler, November 16, 2026, about ±0.5 mm; **assumed** = not measured, best estimate.

| Parameter | Value (mm unless noted) | Source | What it controls |
| --- | --- | --- | --- |
| `WALL`, `FRONT_T`, `LID_T` | 1.6 | brief | wall, front plate, lid |
| `CLR` | 0.3 | brief | clearance around every part |
| `CORNER_R` | 2.0 | assumed | outer vertical corners |
| `PCB_L` × `PCB_W` × `PCB_T` | 50.8 × 22.86 × 1.57 | vendor (5691 `.brd` + 3D model) | Feather board |
| `USB_OVERHANG` | 1.21 | vendor 3D model | USB-C shell past the PCB edge |
| `USB_Y`, `USB_Z_MODEL` | 11.43; 0.87–4.77 above the display face | vendor 3D model | USB-C axis (6.6 mm below the front face) |
| `FRONT_COMP_H` | 1.90 | vendor 3D model | buttons, tallest on the display side |
| `FEATHER_HOLES` | (2.54, 2.54), (2.54, 20.32) Ø2.5; (48.26, 1.84), (48.26, 20.96) Ø2.2 | vendor `.brd` | posts, pins |
| `FEATHER_FRONT_PARTS` | buttons, TFT 31.0 × 17.6 × 1.52 | vendor 3D model | keep-outs on the display side |
| `FEATHER_BACK_PARTS` | USB-C 3.2, JST-PH 4.8, STEMMA QT 4.3, ESP32 module 2.55 tall | vendor 3D model | keep-outs on the component side |
| `BUTTONS`, `RESET_XY` | D0 (7.62, 4.45), D1 (7.62, 11.43), D2 (7.62, 18.42), Reset (44.45, 11.43) | vendor `.brd` (net names) | tabs, pin-hole |
| `TFT_WIN` | X 11.14–36.98, Y 3.86–18.82 (25.8 × 15.0) | glass outline vendor; position of the active area in the glass **assumed** | screen window |
| `TFT_CHAMFER` | 0.5 | assumed | window edge chamfer |
| `STEMMA_PLUG_EXTRA` | 1.8 (was 4.0) | **measured**, reading not yet confirmed | room above the Feather's QT socket for plug + cable bend |
| `PH_PLUG_ROOM` | 10.0 (was 5.0) | **measured** | battery plug + wire past the PCB edge, wire bent as tight as it goes; sets the width |
| `TIP_PROTRUSION` | 1.8 | **assumed** | magnetic tip out of the USB-C port |
| `TIP_W` × `TIP_H` | 15.0 × 7.0 | **measured** (face, not plugged in) | tip face; sets the end-wall opening |
| `TIP_TOL` | 0.5 | ruler tolerance | added to the tip face |
| `HEAD_W` × `HEAD_H` | 15.5 × 7.5 | **assumed** = tip face + `TIP_TOL` | magnetic cable head; end-wall opening is this + 2 × `CLR` = 16.1 × 8.1 |
| `OPENING_R` | 1.0 | assumed | opening corner radius; an obround would clip the tip's corners |
| `LTR_L` × `LTR_W` × `LTR_T` | 25.4 × 17.78 × 1.6 | vendor (4831 `.brd`) | breakout board |
| `LTR_CHIP`, `LTR_HOLES` | chip (12.7, 8.89); holes at 2.54 / 22.86 × 2.54 / 15.24 | vendor `.brd` | hole position, standoffs |
| `LTR_CHIP_H` | 0.65 | vendor (LTR-390UV datasheet) | chip height |
| `LTR_CONN_H` | 2.95 | assumed (JST SM04B-SRSS-TB datasheet value, not checked on the board) | side-entry socket height; sets the sensor depth |
| `LTR_GAP` | 9.0 | assumed | gap for the QT plug and cable turn |
| `SENSOR_MIN_HOLE` | 6.0 | brief | smallest hole diameter |
| `SENSOR_UNSHADED_DEG` | 50° | assumed (design choice) | cone angle; 55° gives a 13 mm outer hole |
| `SENSOR_ACTIVE_R` | 0.5 | assumed | photodiode area used for the shading rule |
| `BAT_L` × `BAT_W` × `BAT_T` | 36 × 19.6 × 5.2 | vendor (product 2750); measured thickness 4.0, but the vendor value is kept because LiPo pouches swell | battery; with the lead and tape it now sets the thickness |
| `BAT_LEAD_ALLOW` | 1.0 | assumed | lead taped on the battery face (vendor says it is taped there) |
| `BAT_TAPE_T` | 1.0 | assumed | foam tape to the lid |
| `BAT_X0` | 51.5 | derived choice | battery start; keeps lid posts clear |
| `BAT_FENCE_*` | 1.5 tall, 1.0 thick, 0.5 clearance | assumed | battery locating fence |
| `STANDOFF_D`, `LTR_STANDOFF_D`, `LID_POST_D` | 3.6, 4.0, 3.0 | assumed | standoff and post diameters |
| `FEATHER_PIN_D`, `LTR_PIN_D`, `PIN_LEN` | 2.2 / 1.9, 2.2, 1.2 | assumed | locating pins |
| `LID_POST_PRELOAD` | 0.0 | assumed | extra press of lid posts on the PCB |
| `LID_LIP_H`, `LID_LIP_T`, `LID_LIP_CLR` | 2.5, 1.2, 0.15 | assumed | friction lip |
| `EDGE_LEDGE` | 3.0 × 1.0 | assumed | PCB edge supports at the USB end |
| `FLEX_T`, `FLEX_W`, `FLEX_SLOT`, `FLEX_X0`–`FLEX_X1` | 0.8, 4.0, 0.6, −0.8 to 9.6 | assumed | button tabs |
| `NUB_D`, `NUB_GAP` | 2.0, 0.1 | assumed | nub under each tab |
| `RESET_HOLE_D` | 2.0 | assumed | reset pin-hole |
| `CLIP_ZONE` | X 52–84 (55–87 from the end face) | assumed | clip area on the lid |

## Fit check (last run)

The script builds a keep-out solid for each part from the vendor numbers and the assumed allowances. It intersects each one with the body and the lid and reports the overlap volume and the smallest gap. Last run (with the measured values): **PASS**. No part overlaps the body or lid, and every non-contact gap is ≥ 0.3 mm. The intended contacts (the standoffs and lid posts holding the Feather, the standoffs under the LTR390) touch with a gap of 0. The lid lip has 0.15 mm side clearance. The battery has 0.30 mm to the LTR390 and 0.88 mm to the Feather. Full table: `out/fit_report.txt`.

This check is only as good as the keep-outs. Parts are boxes, plugs and cables are allowances, and only three of them are measured.

## Measured values

Jason, ruler, November 16, 2026, about ±0.5 mm:

| Item | Measured | Used in the model |
| --- | --- | --- |
| Battery JST-PH plug past the board edge, wire bent as tight as it goes | 10 mm | `PH_PLUG_ROOM` = 10.0 |
| Battery thickness | 4 mm (vendor: 5.2) | `BAT_T` stays 5.2 because pouches swell. Using 4.0 would make the badge 1.2 mm thinner (14.4 mm). |
| Feather STEMMA QT plug height | 1.8 mm | `STEMMA_PLUG_EXTRA` = 1.8. Read as "plug + wire bend above the socket top"; not yet confirmed. With this value the Feather side no longer sets the thickness. |
| Magnetic tip face, not plugged in | 15 × 7 mm (width × height, confirmed) | `TIP_W` × `TIP_H`; end-wall opening 13.1 × 7.1 → 16.1 × 8.1 mm. Protrusion when plugged in is still not measured. |
| QT cable length | "50 cm" | Not used yet. The bar layout needs 60–80 mm: 500 mm is too long to stow, 50 mm too short. A 100 mm cable fits. |

## Still unmeasured

Each of these changes the model if the real part differs:

1. Magnetic tip protrusion when plugged in (`TIP_PROTRUSION`). Sets whether the tip stands proud of the end face, which matters for the dock.
2. Magnetic cable head outline (`HEAD_W`, `HEAD_H`), assumed equal to the tip face. If the head is larger, the opening grows.
3. Confirmation that the 1.8 mm STEMMA QT reading is plug + bend above the socket top (`STEMMA_PLUG_EXTRA`).
4. Which QT cable will be used (see the table above).
5. Thickness of the battery's taped lead (`BAT_LEAD_ALLOW`).
6. Height of the LTR390's side-entry QT sockets (`LTR_CONN_H`). Sets how deep the sensor sits.
7. Where the TFT's active area sits inside its glass (`TFT_WIN`).

## Compact layout (comparison only, not modelled)

Jason has not yet chosen between the bar and a compact block. Worked out by hand with the same parameters and measured values:

- **Compact block, about 56 × 45 × 15.6 mm.** The LTR390 sits beside the Feather on the battery-plug side (+Y), level with the ESP32 module end (X 25.4–50.8). That strip has to be 10 mm wide for the battery plug anyway, and the plug sits at X 7–15, so the two share it. The battery lies behind the LTR390 strip. The thickness is the same as the bar because the battery stack sets it in both. The QT route is about 30–40 mm, so a 50 mm or 100 mm cable works. The sensor hole sits beside the screen, not in line with it.
- A 56 × 45 rectangle has a 72 mm diagonal. With rounded corners (R ≈ 6) it fits inside a disc of about 72–75 mm, not quite 70 mm. The bar (95 mm) does not fit any flower-sized disc.
- The bar's clip zone (55–87 mm from the USB end) makes it hang best worn vertically with the USB end down. The block can be clipped at its centre in either orientation.
- Cost: about one more session-hour to model the block. The dock rules (flat USB end face, straight walls, nothing protruding near that end) still hold.

## Deviations from the brief

- **Battery behind the sensor, not behind the Feather.** The Feather's STEMMA QT socket is vertical, so the plug and cable stand about 6 mm off the back of the board (4.3 socket + 1.8 measured plug). A battery stacked behind the Feather would have to clear that, making the badge about 20.6 mm thick instead of 15.6 mm (STEMMA top 11.5 + clearance, lead, battery, tape, lid). The badge is the same length either way, because the LTR390 already sits beside the Feather. To go back, move `BAT_X0` and the battery Z (`BAT_Z0`/`BAT_Z1`).
- **Python + manifold3d instead of OpenSCAD or CadQuery**, for the reason given under "Re-export".
- **Modelled before the measurements arrived.** The first commit used vendor CAD numbers plus assumptions; the second applies the three usable measurements.

## Printing notes

- PLA or PETG, 0.4 mm nozzle, 0.2 mm layers, no supports.
- **Body**: the front face goes on the bed (as exported). The button tabs are the first 0.8 mm. The end-wall opening bridges about 16 mm at its top. The sensor cone has a 50° overhang on a small circle, which usually prints without support.
- **Lid**: the outer face goes on the bed (as exported).
- If the lid is too tight, raise `LID_LIP_CLR` to 0.2–0.25 and re-export the lid only.
