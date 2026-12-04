# WSPRAmp rev 1.2 case (3D-printable, parametric OpenSCAD)

`wspramp_case.scad` is a clean parametric design written for this board (no outside library). Board data comes
from `WSPRAmp-layout.kicad_pcb` at rev 1.2 (c65781f); all positions are KiCad PCB coordinates.
The callsign is a parameter: `callsign = "N2GF"` (engraved 0.8 mm into the lid top).

| file | what |
|---|---|
| `wspramp_case.scad` | the parametric model (`part = base / lid / lid_print / plate / assembly / open / lid_top / exploded`) |
| `wspramp_case_base.stl` | base, print floor-down |
| `wspramp_case_lid.stl` | lid, already flipped: print with the flat engraved top on the bed |
| `wspramp_case_plate.3mf` | both parts on one plate (119.7 x 169 mm) for Bambu Studio |
| `fit_check.py`, `FIT_CHECK.txt` | fit check against the .kicad_pcb (text parse only) and its last result |
| `renders/` | assembled (2 angles), lid off (iso and top), lid with the callsign |

Re-make the files: `openscad -D 'callsign="K1ABC"' -D 'part="plate"' -o plate.3mf wspramp_case.scad`

## Design

* **Size:** outside 107.7 x 69.6 x 31.4 mm (119.7 x 81.6 mm including the four screw ears). Cavity 103.3 x 65.2 mm.
  Board gap 0.6 mm on the left, top and bottom, and 1.7 mm on the right (the J1 SMA flange ends at x = 142.37).
  Wall 2.2 mm, floor 2.0 mm, lid top 2.4 mm. About 46 g (base) + 28 g (lid) if printed solid; much less at 15 % infill.
* **Board mount:** four standoffs under H1..H4 (x 43.5/137.5, y 37.5/94.5), 5.6 mm OD, 4.0 mm tall,
  so the board bottom sits 6.0 mm above the case bottom with 4 mm for solder tails.
  **Clip long leads (especially U6, the TO-220 option) to 3 mm or less.**
  1.7 mm pilot holes for M2 x 6 screws (they cut their own thread), or set `use_inserts = true` for M2 heat-set inserts (3.2 mm holes).
* **Lid:** lap joint (1 mm lip on the base, 0.2 mm clearance) held by **four M3 screws in corner ears**, with pilot holes for self-tapping
  M3 or `use_lid_inserts = true` for inserts. The screws are outside the board, so the board is never loaded by them.
  Joint at z = 23 mm. Lid underside at z = 29.0, which is 2.6 mm above U6 (the tallest part, 20.4 mm over the board bottom).
  If you don't fit U6, set `max_part_h = 18.6` to save 1.9 mm of height.
* **No supports needed.** Round wall holes have a 45-degree teardrop top, the USB opening has chamfered corners,
  the lid prints upside down with every hole opening toward the bed or upward.

## Openings (PCB coordinates, z from the case bottom)

| opening | wall | position | size |
|---|---|---|---|
| J1 antenna SMA (on-board edge-launch) | right | PCB y 53.0, z 8.25 (the SMA axis, from its STEP model) | 7.0 mm hole plus a 12 mm x 1 mm pocket outside so the cable nut reaches 3.8 mm of thread |
| Power / USB grommet | right | PCB y 82.75 (J3 EXT PWR header centre), z 13.6 | 9.7 mm (3/8 in panel hole + print tolerance), parameter `grommet_d` |
| Pico USB-C | left | PCB y 72.84, z 14.2 | 15 x 9 mm (fits an overmoulded plug). `usb_on = false` removes it |
| GPS bulkhead SMA | top | PCB x 57, z 15.1 | 6.5 mm 1/4-36 hole with a D-flat (5.9 mm), parameter `gps_sma_d`, `gps_sma_flat` |
| RV1 bias trim | lid | PCB (83.5, 90.5) | 4 mm hole in a hanging tube that ends 3 mm above the trimmer |
| Pico BOOT / RESET | lid | PCB (57.5, 68.3) and (57.5, 77.3) | 3 mm pin holes in tubes, 3 mm above the buttons (check which button is BOOT on your Pico) |
| Vents | lid | over U3/U6 (x 60..76, y 38..60) and U5/F1 (x 108..124, y 84..96) | 1.8 mm slots, `vents_on` |

The Pico's USB-C faces left and sits 0.25 mm inside the board edge, so a USB cable plugs straight in through the left opening.
That means the grommet carries only the power cable (J3). A USB-C plug (about 12 x 6.5 mm) will not pass a 9.5 mm round hole,
so use the grommet for a plugless cable or a small-connector cable, or let it carry a USB cable that ends in wires.

## Parts

* 4 x M2 x 6 mm pan-head screws for the board (4 x M2 x 3 heat-set inserts optional)
* 4 x M3 x 16 mm screws for the lid (head 6 mm or less), or M3 x 4 inserts and 16 mm screws
* 1 x 3/8 in (9.5 mm) panel-hole rubber grommet, 1/16 to 1/8 in panel, with a bore that fits your power cable
* 1 x SMA bulkhead connector, 1/4-36 thread with D-flat (nut and washer; your panel is 2.2 mm, with 3.8 mm exposed on J1's side)
* 1 x u.FL/IPEX to SMA bulkhead pigtail (RG1.13): **100 mm** is the right length (the run is about 25-40 mm to the wall hole, and
  the cable must not bend tighter than about 10 mm radius); 150 mm gives slack. **Check the connector gender:** most GPS antennas end in an
  SMA male (pin), which needs a female bulkhead jack. The 8.1 mm between the wall and the J2 header is the most depth the bulkhead body and nut can use.

## Printing (Bambu P2S, PLA or PETG)

* 0.2 mm layers, 0.42 mm lines, 4 to 5 walls, 15 to 20 % infill, no supports, no brim needed.
* Base: floor on the bed. Lid: flat top on the bed (use the lid STL or the plate 3MF as is), 0.12 to 0.16 mm layers give crisp callsign letters.
* If the SMA, USB or grommet holes are tight, enlarge the parameter by 0.1 mm rather than drilling.

## Fit check summary (`FIT_CHECK.txt`)

The board outline, standoff axes, hole positions and part collisions were checked from the .kicad_pcb text and the KiCad 3D export (kicad-cli).
Result: all checks pass, with 0 mm3 overlap between 36 part blocks (board, parts, J1 SMA) and the printed parts.
**Estimated, not modelled:** the toroids (14 mm), F1 (18.5 mm), RV1 (7 mm) and the GPS module height. The 3D export did not include their models.
Confirm against the real board before printing the final lid. `max_part_h`, `rv1_top_above_board_bottom` and `rv1_tube_gap` are the parameters to tune.
