---
linear: SUN-9
---

# Dock cradle

A small printed piece that sits on the rim of the flower's pot and holds the magnetic USB-C cable's head. The badge drops in stem (USB-C end) first. Gravity seats it on the cable head; the magnet only aligns and connects. Modelled together with the badge enclosure (`../badge_enclosure.py`), so the cable head and the badge's shroud opening line up in the model. **Not printed or tested yet** (SUN-7).

![Badge docked on the pot rim](out/dock_preview.png)

## How it works

- **Mounting**:
  - A 3 mm **saddle** rests on the pot rim's flat top. It stops at r 70.3 mm, so it never reaches inside the rim, where the separate pot ring and the flower's stem are.
  - A 3 mm **skirt** runs 26 mm down the outside of the pot with a 0.3 mm glue line.
  - Glue both. Two optional countersunk M3 holes in the saddle take screws into the rim top; drill pilot holes in the rim first.
- **Badge pose**:
  - The badge leans **10°** back toward the pot, front facing out and slightly up.
  - Its end face is 30 mm below the rim top.
  - The cup is set out far enough that even the flower lid's top petal stays 1 mm outside the rim's outer edge, clear of the flower head. The badge top is about 55 mm above the rim.
- **Cup**:
  - It holds the bottom 12 mm of the badge (the shroud only), with 0.4 mm play per side and a 3 mm 45° lead-in at the top.
  - The front lip is only 6 mm high. The lowest front feature (the button tabs) starts 16.4 mm up, so the screen, buttons, reset hole and sensor stay uncovered. The sensor's 50° cone touches nothing while docked.
- **Cable head (20 × 12 × 7 mm)**:
  - It is glued into a pocket in the cup floor (0.2 mm play), and bottoms out on a seat, which fixes its height.
  - Its face stands **0.5 mm** higher than flush, so the badge rests on the magnet: if the head ends up 0.5 mm low, the badge sits on the cup floor and the faces still touch.
  - It enters the badge's 13.1 × 8.1 mm shroud opening 1 mm deep, with 0.36 mm to the opening walls.
  - The cup play plus the pocket play (0.6 mm worst case) is covered by the 0.55 mm margin per side plus the opening's 0.8 mm lead-in chamfer.
- **Cable**:
  - It leaves the bottom of the pocket through a slot open to the front, so the cable can be slid in sideways (its far plug will not pass through a hole).
  - **Strain relief**: a zip tie through the two slots in the lug below the pocket, round the cable.
  - Route the cable from there over the rim into the pot.
- **Lift-off**: one hand pulls the badge straight up; nothing is above it.

## Fitting it

1. Glue the cable head into its pocket. Push it down onto the seat and keep the cable in the slot. Zip-tie the cable to the lug.
2. Dry-fit on the pot. Check the saddle sits flat on the rim and the badge docks and lifts off. Then glue the saddle and skirt.
3. Check the Pi sees the badge over the cable (SUN-2/SUN-3 test).

## Parameters and sources

**POT-CAD** = read from the teammate's pot STL `3D_printings/plant_pot_body.stl` (sunflower repo, read-only), not measured on the printed pot. **measured** = Jason, ruler, ±0.5 mm.

| Parameter | Value (mm) | Source |
| --- | --- | --- |
| `POT_TOP_Z` | 71.4 (floor underside to rim top) | POT-CAD |
| `RIM_R_OUT`, `RIM_R_IN` | 80.0, 70.0 (flat rim face 10 mm wide) | POT-CAD |
| `POT_R_AT`, `POT_R_LOW` | r 75.8 at Z 38; r 71.7 / 60.9 at Z 9.5 (wall tapers inward going down) | POT-CAD |
| `POT_CLR` | 0.3 | assumed (glue line) |
| `SADDLE_T`, `SKIRT_T`, `SKIRT_DEPTH` | 3, 3, 26 | assumed |
| `MOUNT_SCREW_D`, `MOUNT_SCREW_CSK` | 3.4, 6.4 (optional M3) | assumed |
| `TILT_DEG` | 10° | Jason (11-16: "slightly tilted"); value assumed |
| `BADGE_BOTTOM_BELOW_RIM`, `TOP_CLR` | 30, 1.0 | assumed |
| `CUP_CLR`, `CUP_WALL`, `CUP_H`, `FRONT_LIP_H`, `FLOOR_T`, `LEAD_IN` | 0.4, 2, 12, 6, 2, 3 | assumed |
| Cable head 20 × 12 × 7 (`HEAD_*` in the enclosure) | | **measured** |
| `HEAD_PRELOAD` | 0.5 (= ruler tolerance) | assumed |
| `HEAD_POCKET_CLR`, `BOOT_WALL` | 0.2, 2 | assumed |
| `CABLE_D` | 4.0 | **assumed, measure** |
| `TIE_SLOT`, `LUG_L` | 4 × 2, 12 | assumed |

## Not verified / still to measure

1. **Pot rim on the printed pot**: outer diameter (CAD 160 mm), rim face width (CAD 10 mm) and whether the top face is flat where the cradle goes. The pot's decorative bumps lower down were kept clear in CAD only.
2. **Where the pot ring sits.** If it stands on the outer part of the rim, the saddle needs moving.
3. **Cable diameter** (`CABLE_D`, 4 mm assumed). It sets the slot and the zip-tie slots.
4. **Whether the magnet alone lifts the badge.** The design does not need it to; gravity seats the badge.
5. **Where on the rim to mount it**: away from the proximity sensors and the speaker, and where the cable can reach the Pi. Not checked against the flower's layout.
6. **Whether the flower head clears the docked badge.** The badge stays outside the rim's outer edge, but the head's swing radius was not checked.
7. Printing on its side: no supports per the slicer; the roof over the cup bridges about 17 mm.
