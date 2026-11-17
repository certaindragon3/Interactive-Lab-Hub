---
linear: SUN-4
---

# Badge enclosure: compact block

A two-part box for the D-Light light badge: a **body** (front plate and walls) and a friction-fit **lid** (back). It holds the ESP32-S3 Reverse TFT Feather, the LTR390 breakout and the 350 mAh LiPo. The block is the core of the badge; a sunflower form will attach to it later. **Not printed or fit-tested yet** (that is SUN-7).

![Dimensioned preview](out/badge_preview.png)

Outer size: **71.9 × 50.1 × 15.6 mm** (length along the USB-C axis × width × thickness).

History: the first version was a 95 × 32 mm bar with the sensor in line after the screen. With the measured battery plug it became 95.1 × 36.7 × 15.6 mm. On November 16, 2026 Jason chose the compact block instead (57.8 × 50.1 mm), with the block's long side becoming the diameter of a sunflower's centre disc. The same day the magnetic tip was measured at 15 mm out of the port, so the end wall moved out into a shroud around it: +14.1 mm of length, giving 71.9 mm.

## Files

| File | What it is |
| --- | --- |
| `badge_enclosure.py` | Parametric source. All sizes are named values at the top. It also runs the fit check and draws the preview. |
| `out/badge_body.stl` | Body, already in print orientation: front face on the bed, open side up. |
| `out/badge_lid.stl` | Lid, already in print orientation: outer face on the bed, lip and posts up. |
| `out/badge_preview.png` | Dimensioned preview: front view, USB-C end view, long section, and cross-sections through the cable path and through the sensor. |
| `out/fit_report.txt` | Fit check output from the last run. |
| `sunflower_preview.py`, `out/sunflower_preview.png` | Sunflower form proposal (preview only). |

## Re-export

```bash
uv run --with manifold3d --with numpy --with matplotlib python badge_enclosure.py
```

Run it from this folder. It rewrites everything in `out/` and prints the fit check, which ends in `RESULT: PASS` or `FAIL`. The model is built with [manifold3d](https://github.com/elalish/manifold), a CSG library installed by `uv` on the fly. OpenSCAD was not used because its Homebrew cask is disabled on current macOS, and this needs no system install.

## Layout

The front view (screen side) has two zones:

- **Shroud** (the first 14 mm from the USB-C end, full width): the magnetic tip sits inside it, next to the cable slack zone.
- **Feather zone** (the rest of the length, the first 23 mm of the width): the three buttons D0/D1/D2, the screen window, and the reset pin-hole.
- **Side strip** (the remaining 22 mm of the width), from the USB-C end:
  - the battery's JST-PH plug and spare lead;
  - the QT cable's turn;
  - the LTR390, with its sensor hole at the far end of the strip.

The screen and the sensor face the same way.

Behind the front:

- **Feather**: display side faces forward. It sits on two edge ledges at the USB-C end and on two standoffs with locating pins at the other end. Four lid posts press it from behind at its four mounting holes.
- **LTR390**: in the side strip at the far end, sensor side forward, on four standoffs with locating pins. Its QT socket faces the USB-C end. The pins are a light friction fit; add a dot of hot glue if the board moves.
- **Battery**: lies behind the LTR390 in the side strip, long side along the badge, starting 0.5 mm past the JST-PH plug. It is held by foam tape on the lid, inside a low locating fence; where it runs next to the walls, the lid lip does the locating. No screw or post touches it. Gaps: 0.3 mm to the LTR390, 0.5 mm to the plug and the fence, 2.5 mm to the Feather.
- **QT cable (100 mm, measured: the shortest Jason has)**: from the Feather's vertical (top-entry) socket on the back, it runs across the back to the Feather's long edge and wraps round that edge in a 2.3 mm strip kept free beside the board. It then runs along the front plane into the LTR390's socket. The direct route is about 37 mm. The remaining ~63 mm loops in the **slack zone**, a free 22 × 23 × 9 mm space beside the tip shroud, in front of the battery plug and clear of the battery. The fit check includes this zone: it stays 0.34 mm from the battery plug and 0.6 mm from the Feather, and is not near the battery.
- **Battery lead**: from the battery's end straight into the JST-PH socket next to it. The spare length of the 10 cm lead coils in the same slack zone.
- **Thickness**: 15.6 mm, set by the stack behind the sensor: front plate 1.6, QT sockets 2.95 + 0.3, LTR390 board 1.6, gap 0.3, lead allowance 1.0, battery 5.2, foam tape 1.0, lid 1.6.

Openings and features:

- **Sensor hole**: open, no cover, a cone 7.2 mm at the inner face and 11.0 mm at the outer face. The chip top is 4.2 mm below the front face. Light arriving up to 50° from straight-on reaches the photodiode without touching the hole wall.
- **Buttons D0/D1/D2**: printed flexure tabs in the front plate (0.8 mm thick, 10.4 mm long, hinge at the USB-C end). A nub under each tab rests 0.1 mm above the button. The buttons themselves sit 1.9 mm behind the outer face, too deep to press through a plain hole.
- **Reset**: a 2 mm pin-hole for a paper clip, so a coat or seat belt cannot reset the badge by accident.
- **USB-C shroud**:
  - The magnetic tip stays in the port and sticks out 15 mm (measured), so the end wall is moved out past it. The tip sits inside the enclosure with its face 1.0 mm behind the end face (`TIP_RECESS`). It is no longer a lever hanging off the port.
  - The end-wall opening is a 13.1 × 8.1 mm rounded rectangle (corner R 1.0): the measured 12 × 7 mm tip face and cable head, plus 0.5 mm ruler tolerance, plus 0.3 mm clearance per side. The cable head enters it 1 mm deep, which centres it before the magnets pull it home. The smallest gap to the tip is 0.36 mm, at the corners.
  - Cost: +14.1 mm of length.
- **Clip**: the lid's back is flat. The zone shown on the preview is a placeholder, centred on the lid. Where the clip goes depends on how the badge is worn, which the sunflower step will settle.
- **Lid**: friction fit. A 1.2 mm lip goes 2.5 mm into the body with 0.15 mm side clearance. There is a fingernail notch on the end opposite the USB-C end.

## Sunflower form (proposal, preview only)

![Sunflower preview](out/sunflower_preview.png)

Drawn by `sunflower_preview.py` (same `uv run` command, different script name). Not a print file yet.

- **How it attaches: a "flower lid".** It is the normal lid (same lip, posts and battery fence), but its back plate is cut as a sunflower. The centre disc's diameter is the block's long side (71.9 mm with the shroud), with 18 pointed petals 14 mm long around it. The plain rectangular lid stays for fit-testing the box. The flower lid swaps in afterwards and can be reprinted freely, because only the lid plate changes. No extra joint, no glue.
- **Why at the back, not as a front ring**:
  - The petals lie in the back plane, 14 mm behind the front face and behind the sensor chip, so they can never enter its 50° cone.
  - They cover nothing on the front: screen, buttons, reset and sensor stay as they are.
  - The back stays one flat plate for the clip.
  - A front ring would have to step around the button tabs and would deepen the sensor hole, which widens the cone opening needed.
- **Size**:
  - 85.9 mm from the USB-C end to the top petal × 98.4 mm across.
  - The full petal circle would be 99.9 mm. That is large for a chest badge; with 10 mm petals it is about 92 mm (`PETAL_L`).
  - Thickness is unchanged at 15.6 mm.
  - About 41 g with 100% PLA; infill makes it lighter.
- **USB-C end**:
  - No petals within 70° of the USB-C direction, so the end face stays flat and the bottom reads as the flower's stem side.
  - The lowest part of the flower outside the block (the edge of the centre disc) starts 10.2 mm from the end face, just clear of the dock's 10 mm rail zone.
- **Worn USB-C end down.** The screen is then portrait, so the firmware has to rotate the display 90°.
- **Clip**: a 28 mm bar pin glued across the back, centred 53.4 mm from the USB-C end and 26.1 mm from the Feather-side wall. That is 12 mm above the estimated centre of mass (41.4 mm from the USB-C end), so it hangs straight. The masses used are vendor weights where known (battery 8.2 g, tip 0.9 g), assumed for the Feather (6 g) and the LTR390 (1.2 g).
- **Printing**: the flower lid is a flat plate printed outer face down, with the lip and posts growing up. It needs no supports and fits on any MakerLab bed (about 100 mm).
- **Risk**: the clip is on the lid. When worn, the body, the Feather and the sensor hang on the friction lip; the battery is taped to the lid. A knock could pop the body off. Before wearing it outdoors, add two snap latches or two M2 screws. This is not modelled yet.

## Fit with the future dock (SUN-9)

The three dock provisions still hold in the block layout:

1. The USB-C end face is flat and square to the port axis. The tip's position relative to that face is `TIP_PROUD` = −`TIP_RECESS` = −1.0 mm, i.e. recessed. The 13.1 × 8.1 mm opening is a socket the cable head can enter and self-align in.
   For the dock: the cable head is 20 mm long (along the cable), 12 mm wide and 7 mm thick (measured). The tip face is 12 × 7 mm and stands 15 mm out of the port.
2. The two long outer walls are straight and parallel along the whole badge, only rounded at the four vertical corners (R 2 mm).
3. Nothing protrudes anywhere on the outside.

The USB-C port is not centred on the end face. Its axis is 13.3 mm from one long side and 36.8 mm from the other, because the side strip is on one side. A cradle has to be keyed to that, which also stops the badge going in the wrong way round.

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
| `PH_X1` | 14.74 | vendor 3D model | end of the JST-PH socket; the battery starts after it |
| `BUTTONS`, `RESET_XY` | D0 (7.62, 4.45), D1 (7.62, 11.43), D2 (7.62, 18.42), Reset (44.45, 11.43) | vendor `.brd` (net names) | tabs, pin-hole |
| `TFT_WIN` | X 11.14–36.98, Y 3.86–18.82 (25.8 × 15.0) | glass outline vendor; position of the active area in the glass **assumed** | screen window |
| `TFT_CHAMFER` | 0.5 | assumed | window edge chamfer |
| `STEMMA_PLUG_EXTRA` | 1.8 | **measured**; reading as "plug + bend above the socket top" not confirmed | room above the Feather's QT socket |
| `PH_PLUG_ROOM` | 10.0 | **measured** (wire bent as tight as it goes) | battery plug + wire past the PCB edge |
| `TIP_PROTRUSION` | 15.0 | **measured** (A, tip inserted, no cable) | magnetic tip out of the USB-C port; sets the shroud length |
| `TIP_W` × `TIP_H` | 12.0 × 7.0 | **measured** (B, C) | tip face |
| `HEAD_L` × `HEAD_W` × `HEAD_H` | 20 × 12 × 7 | **measured** | magnetic cable head (for the dock) |
| `TIP_TOL` | 0.5 | ruler tolerance | added to the tip / head size |
| `TIP_RECESS` | 1.0 | assumed (design choice) | tip face behind the end face; depth the head enters |
| `OPEN_W` × `OPEN_H` | 13.1 × 8.1 | derived = max(tip, head) + `TIP_TOL` + 2 × `CLR` | end-wall opening |
| `OPENING_R` | 1.0 | assumed | opening corner radius; a full pill shape would clip the tip's corners |
| `LTR_L` × `LTR_W` × `LTR_T` | 25.4 × 17.78 × 1.6 | vendor (4831 `.brd`) | breakout board |
| `LTR_CHIP`, `LTR_HOLES` | chip (12.7, 8.89); holes at 2.54 / 22.86 × 2.54 / 15.24 | vendor `.brd` | hole position, standoffs |
| `LTR_CHIP_H` | 0.65 | vendor (LTR-390UV datasheet) | chip height |
| `LTR_CONN_H` | 2.95 | assumed (JST SM04B-SRSS-TB datasheet value, not checked on the board) | side-entry socket height; sets the sensor depth |
| `LTR_QT_PLUG_L` | 4.0 | assumed | QT plug length out of the breakout's socket |
| `QT_EDGE_WRAP` | 2.3 | assumed | free strip beside the Feather's long edge for the QT cable |
| `QT_CABLE_L` | 100 | **measured** (shortest cable Jason has) | slack to stow |
| `QT_SLACK_X1` | 6.5 | assumed | end of the slack zone, before the battery plug |
| `SENSOR_MIN_HOLE` | 6.0 | brief | smallest hole diameter |
| `SENSOR_UNSHADED_DEG` | 50° | assumed (design choice) | cone angle; 55° gives a 13 mm outer hole |
| `SENSOR_ACTIVE_R` | 0.5 | assumed | photodiode area used for the shading rule |
| `BAT_L` × `BAT_W` × `BAT_T` | 36 × 19.6 × 5.2 | vendor (2750); measured thickness 4.0, vendor value kept because pouches swell | battery; with the lead and tape it sets the thickness |
| `BAT_LEAD_ALLOW` | 1.0 | assumed | lead taped on the battery face (vendor says it is taped there) |
| `BAT_TAPE_T` | 1.0 | assumed | foam tape to the lid |
| `BAT_PH_GAP` | 0.5 | assumed | battery end to the JST-PH plug |
| `BAT_FENCE_*` | 1.5 tall, 1.0 thick, 0.5 clearance | assumed | battery locating fence |
| `STANDOFF_D`, `LTR_STANDOFF_D`, `LID_POST_D` | 3.6, 4.0, 3.0 | assumed | standoff and post diameters |
| `FEATHER_PIN_D`, `LTR_PIN_D`, `PIN_LEN` | 2.2 / 1.9, 2.2, 1.2 | assumed | locating pins |
| `LID_POST_PRELOAD` | 0.0 | assumed | extra press of lid posts on the PCB |
| `LID_LIP_H`, `LID_LIP_T`, `LID_LIP_CLR` | 2.5, 1.2, 0.15 | assumed | friction lip |
| `EDGE_LEDGE` | 3.0 × 1.0 | assumed | PCB edge supports at the USB-C end |
| `FLEX_T`, `FLEX_W`, `FLEX_SLOT`, `FLEX_X0`–`FLEX_X1` | 0.8, 4.0, 0.6, −0.8 to 9.6 | assumed | button tabs |
| `NUB_D`, `NUB_GAP` | 2.0, 0.1 | assumed | nub under each tab |
| `RESET_HOLE_D` | 2.0 | assumed | reset pin-hole |
| `CLIP_HALF` | 15 | assumed placeholder | clip zone ±15 mm around the lid centre |

The positions of the battery, the LTR390 and the inner walls are derived from these values (see the DERIVED block in the script).

## Fit check (last run)

The script builds a keep-out solid for each part from the vendor numbers, the measurements and the assumed allowances. It intersects each one with the body and the lid, and the parts with each other, and reports the overlap volume and the smallest gap.

Last run: **PASS**.

- No part overlaps the body, the lid or another part.
- Every gap that is not an intended contact is at least 0.3 mm. The QT cable room is 0.3 mm from the battery. The cable slack zone is 0.34 mm from the battery plug and nowhere near the battery.
- The intended contacts (the standoffs and lid posts holding the Feather, the standoffs under the LTR390) touch with a gap of 0.
- The lid lip has 0.15 mm side clearance.

Full table: `out/fit_report.txt`.

This check is only as good as the keep-outs: parts are boxes, and plugs and cables are allowances.

## Measured values

Jason, ruler, November 16, 2026, about ±0.5 mm:

| Item | Measured | Used in the model |
| --- | --- | --- |
| Battery JST-PH plug past the board edge, wire bent as tight as it goes | 10 mm | `PH_PLUG_ROOM` = 10.0 |
| Battery thickness | 4 mm (vendor: 5.2) | `BAT_T` stays 5.2 because pouches swell. Using 4.0 would make the badge 1.2 mm thinner (14.4 mm). |
| Feather STEMMA QT plug height | 1.8 mm | `STEMMA_PLUG_EXTRA` = 1.8, read as plug + bend above the socket top (not confirmed) |
| Magnetic tip: out of the port when inserted (A), face width (B), face height (C) | 15, 12, 7 mm | `TIP_PROTRUSION`, `TIP_W`, `TIP_H` (an earlier reading of "15 × 7 mm face" was a misread and is withdrawn) |
| Magnetic cable head: length, width, thickness | 20, 12, 7 mm | `HEAD_L`, `HEAD_W`, `HEAD_H` |
| QT cable | 100 mm (shortest available; the 500 mm one now in use will not fit) | `QT_CABLE_L`; ~63 mm of slack in the slack zone |

## Still unmeasured

Each of these changes the model if the real part differs:

Everything asked of Jason is now measured. These still rest on vendor values or assumptions:

1. Confirmation that 1.8 mm is the STEMMA QT plug + bend above the socket top.
2. Thickness of the battery's taped lead (`BAT_LEAD_ALLOW`).
3. Height of the LTR390's side-entry QT sockets (`LTR_CONN_H`). Sets how deep the sensor sits.
4. Where the TFT's active area sits inside its glass (`TFT_WIN`).
5. Whether the real tip is centred on the USB-C axis.

## Deviations from the brief

- **Python + manifold3d instead of OpenSCAD or CadQuery**, for the reason given under "Re-export".
- **Scope widened by Jason on November 16, 2026**: the brief said "plain box, no decoration". The block stays a plain box; the sunflower form is a separate, removable part, so the box can be fit-tested on its own first.

## Printing notes

- PLA or PETG, 0.4 mm nozzle, 0.2 mm layers, no supports.
- **Body**: the front face goes on the bed (as exported). The button tabs are the first 0.8 mm. The end-wall opening bridges about 13 mm at its top. The sensor cone has a 50° overhang on a small circle, which usually prints without support.
- **Lid**: the outer face goes on the bed (as exported).
- If the lid is too tight, raise `LID_LIP_CLR` to 0.2–0.25 and re-export the lid only.
