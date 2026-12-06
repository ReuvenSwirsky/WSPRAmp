# WSPRAmp rev 1.2 case (3D-printable, parametric OpenSCAD, outdoor version)

`wspramp_case.scad` is a parametric design written for this board; it doesn't use an outside library. The board data comes from
`WSPRAmp-layout.kicad_pcb` at rev 1.2, and all positions are KiCad PCB coordinates. The callsign is a parameter,
`callsign = "N2GF"`, engraved 0.8 mm into the lid top. The lid is otherwise solid: no vents and no access holes.

| file | what |
|---|---|
| `wspramp_case.scad` | the model (`part = base / lid / lid_print / plate / assembly / open / lid_top / exploded`) |
| `wspramp_case_base.stl` | base, print floor-down |
| `wspramp_case_lid.stl` | lid, already flipped: print with the engraved top on the bed |
| `wspramp_case_usb_plug.stl` | plug for the Pico USB-C slot, print flange-down |
| `wspramp_case_lid_callsign_inlay.stl` | callsign inlay for a second AMS color (same frame as the lid STL) |
| `wspramp_case_plate.3mf` | base, two-part lid (lid + callsign inlay, filaments 1/2) and USB plug on one plate for Bambu Studio |
| `make_plate_3mf.py` | builds the two-color Bambu plate from the STLs |
| `fit_check.py`, `FIT_CHECK.txt` | fit check against the .kicad_pcb (text parse only, no KiCad API) and its last result |
| `renders/` | assembled, lid off, callsign, and close-ups of the grommet at the split, the GPS SMA hole and the USB plug, plus the plug alone |

Re-make: export the parts with `openscad -D 'callsign="K1ABC"' -D 'part="base"'` (and `lid_print`, `callsign_inlay`, `usb_plug`) to the STL names above, then run `python3 make_plate_3mf.py`.
(`part="plate"` still exports a one-color plate straight from OpenSCAD.)

## Design
* **Size:** outside 107.7 x 69.6 x 36.4 mm (119.7 x 81.6 mm with the four screw ears). Cavity 103.3 x 65.2 mm.
  Board gap 0.6 mm on the left, top and bottom, and 1.7 mm on the right (the J1 SMA flange). Wall 2.2 mm, floor 2.0 mm, lid top 2.4 mm.
* **Board mount:** standoffs under H1..H4, 4 mm tall (board bottom 6 mm above the case bottom), M2 x 6 self-tapping screws
  (1.7 mm pilot holes), or `use_inserts = true` for M2 heat-set inserts. **Clip leads to 3 mm or less**, especially U6 (TO-220).
* **Lid:** lap joint (1 mm lip on the base, 0.2 mm clearance) with four M3 x 20 screws in the corner ears. The joint is at z = 23.
  The lid underside is 7.6 mm above U6, the tallest part. Set `max_part_h = 18.6` if U6 isn't fitted.
* **Holes are truly round** (`teardrop = false`). `hole_tol = 0.15` mm is added to every datasheet hole for FDM shrinkage.
  No supports are needed: the round holes are small, and the grommet half-holes open toward the top of each printed part.
* `rv1_access`, `boot_access` and `vents_on` are **off by default**, so the lid has no tubes, pinholes or slots. Turn them back on if needed.

## Openings (z from the case bottom)
| opening | wall | position | size |
|---|---|---|---|
| J1 antenna SMA (on-board edge-launch) | right | PCB y 53.0, z 8.25 (the SMA axis, from its STEP model) | 7.0 mm round + a 12 mm x 1 mm outside pocket (3.8 mm of thread exposed) |
| Cable grommet, **in the base/lid split** | right | PCB y 82.75 (J3 EXT PWR), centred on the joint z = 23 | 9.5 mm hole (half in the base, half in the lid), wall thinned to 1.57 mm |
| GPS female SMA bulkhead | top | PCB x 57, z 15.1 | 6.5 mm round with one D-flat 5.85 mm |
| Pico USB-C (option, `usb_on`) | left | PCB y 72.84, z 14.2 | 15 x 9 mm |

### Cable grommet: Keystone 739
Source: Keystone catalog M65, "Rubber grommets" table. Buna-N rubber, inside diameter 6.4 mm (.250), mounting hole 9.5 mm (.375),
panel thickness 1.57 mm (.062), outside diameter 14.3 mm (.562), height 6.4 mm (.250).
Parameters: `grommet_hole_d = 9.5`, `grommet_panel_t = 1.57`, `grommet_wall = "right"`, `grommet_pos = 82.75`.

The hole is centred on the joint line. The lower half is in the base wall and the upper half is in the lid skirt. On both parts the wall is
thinned from the inside to 1.57 mm over a 15.8 mm square pad, so the grommet groove seats. Across the grommet band the lap joint becomes a
plain butt joint: the base lip and the lid groove are removed there, and the lap joint continues everywhere else.
To fit it, put the grommet on the cable (6.4 mm bore, so a 3 to 6 mm cable), plug the cable into J3 or the board inside, and press the grommet
into the base half-hole. Then lower the lid: its half-hole closes over the grommet. The plug never has to pass through the hole, so its size doesn't matter.

**Why the right wall:** J3 (5-9 V EXT PWR) is 11 mm from that wall. A USB-C cable can't plug into the Pico from inside the case,
because the Pico's USB-C faces the left wall with only 0.25 mm + 0.6 mm between the receptacle and the wall, and a plug needs about 15-20 mm.
So the Pico keeps its own left-wall USB-C opening (`usb_on = true`, default). For a sealed outdoor build powered through J3, set `usb_on = false`
and use the grommet only. USB is then needed only on the bench, with the lid off.

### GPS bulkhead: Amphenol RF 901-10850 (female SMA jack, rear mount)
Source: Amphenol RF customer drawing 901-10850 (amphenolrf.com). 1/4-36 UNS-2A thread, 8 mm hex nut. Recommended panel hole is 6.5 mm (.256)
with one 'D' flat 5.85 mm (.230), and maximum panel thickness is 3.8 mm (.150). The 2.2 mm wall is within that, so no local thinning is needed
(the model thins it automatically only if `wall > gps_sma_max_panel`). Other jacks with the same 6.5/6.6 mm D-cutout and ≥ 2.2 mm panel range
also fit, for example Amphenol 132397 (6.60/6.10). Ready-made u.FL to SMA-female bulkhead pigtails (RG1.13, 100 mm) are common; check the drawing of the one you buy.
There is 8.1 mm between the inside of the wall and the J2 header, which is the depth the jack body behind the wall can use.

## USB-C slot plug (`part = "usb_plug"`)
After the Pico is programmed, press the plug into the left-wall USB-C slot.
* **Size:** the slot is 15.15 x 9.15 mm (15 x 9 + `hole_tol`). The body is 14.85 x 8.85 x 2.2 mm (`plug_clear = 0.15` per side), the same depth
  as the wall, so it ends flush with the inside face, 0.85 mm short of the Pico's USB-C receptacle. The flange is 1.25 mm larger all round and 1 mm thick
  (overall 17.65 x 11.65 x 3.2 mm). It prints flat on the flange with no supports.
* **Friction fit is the default:** six crush ribs (0.8 mm, standing 0.2 mm proud of the slot wall, tapered tips) press in snugly despite printer tolerance.
  To remove it, put a fingernail or a small screwdriver in the pry notch on the flange's bottom edge.
  Parameters: `plug_ribs`, `plug_rib_interf` (raise to 0.25-0.3 if it's loose on your printer), `plug_grooves` (glue grooves, off), `plug_notch`.
* **Sealing / glue (optional):** add a dab of RTV silicone around the flange for a weather seal that can still come out. For a permanent fit,
  use CA or epoxy (both bond PETG and ASA). **Once the plug is glued, the Pico can only be reprogrammed by opening the case.**

## Outdoor use
* **Material:** print in **ASA** for UV and heat (best outdoors). PETG is acceptable. Avoid PLA in sun: it softens at about 55 °C.
* **Openings:** the grommet seals the cable entry, and the SMA bulkhead jack seals with its nut and lock washer.
  Close the USB-C opening with the printed plug (or `usb_on = false`) for a sealed build, and seal J1's SMA thread with a weatherproof boot or self-amalgamating tape.
* **Lid joint:** for rain, run a thin bead of silicone/RTV around the lip before closing, or cut a 1 mm foam or rubber gasket for the joint.
  I didn't add a gasket groove; the lap joint already sheds water. Mount the case with the grommet facing down or sideways.

## Parts
* 4 x M2 x 6 screws (board), 4 x M3 x 20 screws (lid); heat-set inserts optional
* 1 x Keystone 739 grommet (9.5 mm hole, 1.57 mm panel, 6.4 mm bore)
* 1 x female SMA rear-mount bulkhead jack, 6.5 mm D-hole (Amphenol RF 901-10850 or equivalent) / u.FL to SMA-female bulkhead pigtail, 100 mm
  (150 mm for slack). Most GPS antennas end in SMA male, which mates with this female jack.

## Printing (Bambu P2S)
ASA or PETG, 0.2 mm layers (0.12-0.16 mm on the lid for crisp letters), 4-5 walls, 15-20 % infill, no supports. For ASA use the enclosure and a brim.
Base floor-down; lid with the engraved top on the bed (the files are already oriented). Regenerate the plate with `python3 make_plate_3mf.py` after exporting the STLs.

### Two-color callsign (AMS)
The lid's callsign is engraved 0.8 mm deep, and `wspramp_case_lid_callsign_inlay.stl` (`part = "callsign_inlay"`) fills it exactly.
It is built from the same 2D text as the engraving and is in the same frame as `wspramp_case_lid.stl`, so the two fill a solid lid with no gap or overlap.
In `wspramp_case_plate.3mf` the lid is already **one object with two parts**: lid = filament 1, callsign inlay = filament 2. Base and plug use filament 1.
1. Load the case color in AMS slot 1 and the callsign color in slot 2. Open the 3MF and, if asked, use the plate's settings.
2. Check the Objects list: the lid has the parts "lid" (1) and "callsign inlay" (2). If not, select the inlay part and set its filament to 2.
3. Pick the P2S printer/filament profiles and slice.
The callsign is printed face-down, so only the first ~4 layers (0.8 mm) need filament swaps, and the purge is small.
To cut waste further, turn on *Flush into objects' infill* (or *Flush into this object* on the base) and/or use a prime tower and lower the flush volumes.

Fallback (if the 3MF's colors don't come through): import `wspramp_case_lid.stl` and `wspramp_case_lid_callsign_inlay.stl` **together** and answer **Yes** to
"Load these files as a single object with multiple parts?". Then set the inlay part's filament to 2 and add the base and plug STLs as separate objects.
Don't move the parts; they share one frame. Single color: set `callsign_inlay = false` or just ignore the inlay STL; the engraving prints as normal.

## Fit check (`FIT_CHECK.txt`): all checks pass
These are checked: the board outline vs the cavity, the standoff axes vs H1..H4, the J1 hole on the SMA axis (0.00 mm offset), the USB-C opening,
the grommet centred on the joint with the wall at 1.56 mm, the GPS D-hole, no part collisions (36 solids, 0 mm3), the lid 7.6 mm above U6, and the USB plug (body clears the slot, ribs give 0.2 mm interference, no contact with the Pico or the lid).
**Estimated, not modelled:** the toroids (14 mm), F1 (18.5 mm), RV1 (7 mm) and the GPS module height. Confirm against the real board before the final print.
