---
title: "WSPRAmp rev 1.2 case: build instructions"
subtitle: "3D-printed outdoor enclosure (OpenSCAD, Bambu P2S + AMS)"
geometry: margin=2cm
colorlinks: true
---

![Assembled case (callsign is the `callsign` parameter; example value N2GF)](renders/wspramp_case_assembled_front_right.png){width=75%}

# 1. Parts list

| Qty | Part | Notes |
|--|----------|-------------|
| 4 | M2 x 6 screw (pan head) | board to standoffs; self-taps the 1.7 mm pilot, or use M2 heat-set inserts with `use_inserts = true` |
| 4 | M3 x 20 screw (pan/cheese head) | lid to base ears (was M3 x 16 at the shorter lid); self-taps the 2.6 mm pilot, or use M3 heat-set inserts with `use_lid_inserts = true`. M3 x 16 is now too short (~5.6 mm engagement); M3 x 25 would bottom out in the 12 mm pilot. |
| 1 | Keystone 739 snap-in grommet | 9.5 mm hole, 1.57 mm panel, 6.4 mm bore (power cable) |
| 1 | Amphenol RF 901-10850 female SMA bulkhead jack, with nut and lock washer | GPS antenna; 6.5 mm D-hole, panel up to 3.8 mm |
| 1 | u.FL to SMA-female bulkhead pigtail, 100-150 mm | GPS module to bulkhead (or use the 901-10850 with its own pigtail) |
| ~150 g | filament, colour 1 (case) | PETG Basic/HF, or ASA for full sun |
| ~5 g | filament, colour 2 (callsign, optional) | same material as colour 1 |
| - | neutral-cure RTV silicone, self-amalgamating tape or SMA boot (optional) | outdoor sealing |

# 2. Before you print: measure

The case is sized from the KiCad 3D models. Check the real parts with calipers (heights from the **bottom** of the PCB):

* **Tallest part** (U6 TO-220 at 20.4 mm, toroid, F1): must be at most `max_part_h` = 20.5 mm. The lid underside sits 7.5 mm above that (`top_margin`, 5 mm extra room). If the toroid or a fuse holder is taller, raise `max_part_h`.
* **RV1**: about 7 mm. It is not reachable with the lid on (`rv1_access = false`). Set it before closing, or turn the access hole back on.
* **GPS module + pigtail**: the bulkhead is 7.5 mm above the board top at x = 57 (`gps_sma_pos`). Check that the pigtail bend clears the module.
* **Leads under the board**: the standoffs are 4 mm (`standoff_h`), so clip U6 and the other through-hole leads to 3 mm or less.
* **SMA gender**: J1 on the board and the GPS antenna plug. Most GPS antennas are SMA **male**, which mates with the **female** 901-10850 jack.

# 3. Printing (Bambu Studio, P2S)

1. Open `wspramp_case_plate.3mf`. The plate holds the base (floor down), the lid (top face down, already flipped) and the USB plug (flange down).
2. **Filament**: PETG Basic/HF is fine for shade or partial sun; use **ASA** for full sun or hot cars. **Don't use PLA** outdoors: it softens around 55 °C and creeps.
3. **Settings**: 0.2 mm layers (0.12-0.16 mm gives crisper letters), 4-5 walls, 5 top/bottom layers, 15-20 % gyroid infill, **no supports** (the holes are bridged). For ASA, close the enclosure and add a brim; for PETG, use a textured PEI plate or a glue stick.
4. Slice and check the preview: the callsign is on the first 0.8 mm of the lid.

![Lid, top view](renders/wspramp_case_lid_callsign.png){width=55%}

# 4. Two-colour callsign with the AMS

The callsign is engraved 0.8 mm into the lid. `wspramp_case_lid_callsign_inlay.stl` fills it exactly, and in the 3MF the lid is **one object with two parts**: "lid" = filament 1 and "callsign inlay" = filament 2.

1. Load the case colour in AMS slot 1 and the callsign colour in slot 2.
2. In the Objects list, expand the lid. Check that the "callsign inlay" part is on filament 2; if not, select it and set it to 2. The base, plug and lid body stay on 1.
3. Slice. Only about 4 layers have colour swaps, so the purge is small.
4. To cut waste: turn on **Flush into objects' infill** (and *Flush into this object* on the base), lower the flushing volumes, or use a prime tower.

**Fallback** (if the colours don't come through from the 3MF): add the base and plug normally. Then select `wspramp_case_lid.stl` **and** `wspramp_case_lid_callsign_inlay.stl` and import them together; answer **Yes** to *"Load these files as a single object with multiple parts?"* Don't move the parts (they share one frame). Set the inlay to filament 2.

![Two-colour lid preview](renders/wspramp_case_lid_two_color.png){width=55%}

# 5. Customising (OpenSCAD)

Edit the parameters at the top of `wspramp_case.scad` (or use the Customizer):

| Parameter | Default | What it does |
|---|---|---|
| `callsign` | `"N2GF"` (example) | text engraved in the lid; `""` for none |
| `callsign_size`, `callsign_font`, `callsign_pos` | 15 mm, Liberation Sans Bold | size, font, centre (PCB coordinates) |
| `engrave_depth`, `callsign_inlay` | 0.8 mm, true | engraving depth; export the inlay |
| `max_part_h`, `top_margin` | 20.5, 7.5 mm | inside height (7.5 mm air over the tallest part) |
| `use_inserts`, `use_lid_inserts` | false | heat-set inserts instead of self-tapping |
| `hole_tol` | 0.15 mm | added to every hole for FDM shrinkage |
| `plug_rib_interf` | 0.2 mm | USB plug crush-rib interference |
| `grommet_wall/pos`, `gps_sma_wall/pos` | right / 82.75, top / 57 | cable and GPS hole positions |

Re-export (use the same file names; then rebuild the plate):

```
openscad -D 'part="base"'           -o wspramp_case_base.stl wspramp_case.scad
openscad -D 'part="lid_print"'      -o wspramp_case_lid.stl wspramp_case.scad
openscad -D 'part="callsign_inlay"' -o wspramp_case_lid_callsign_inlay.stl wspramp_case.scad
openscad -D 'part="usb_plug"'       -o wspramp_case_usb_plug.stl wspramp_case.scad
python3 make_plate_3mf.py
python3 fit_check.py ../WSPRAmp-layout.kicad_pcb > FIT_CHECK.txt
```

# 6. Post-processing

* Remove the bridge skins and stringing from the round holes (J1, GPS SMA, grommet half-holes) with a 6-10 mm drill bit turned by hand or a deburring tool. Don't enlarge the GPS D-flat.
* Test the M3 and M2 pilots by driving a screw in once and backing it out.
* **USB plug fit**: push it into the slot. It should need firm thumb pressure and stay put. Too loose: reprint with `plug_rib_interf = 0.3`. Too tight or cracking: use 0.1, or sand the ribs. A drop of glue in the optional grooves (`plug_grooves = true`) makes it permanent.

![USB plug](renders/wspramp_case_usb_plug.png){width=40%}

# 7. Assembly

1. **Clip the U6 leads** (and any other long leads) to **3 mm or less** under the board.
2. **Mount the board** on the four standoffs with the M2 x 6 screws. Snug them, don't crank them.
3. **GPS bulkhead**: pass the 901-10850 through the top-wall D-hole from the inside (flat at the bottom), then fit the lock washer and nut outside. Snap the u.FL onto the GPS module.
4. **J1**: the SMA thread of J1 comes through the right-wall hole as the board goes in. The outside recess lets the cable nut reach the thread.
5. **Power cable**: thread the cable through the Keystone 739 grommet, plug it into **J3**, and seat the grommet's groove in the half-hole in the base wall. The lid captures the other half.
6. **Program the Pico** through the USB-C slot in the left wall, then press in the **USB plug**.
7. **Close the lid**: check that the grommet sits in the lid half-hole, then fit the four M3 x 20 screws, tightening them in a cross pattern.
8. **Outdoor sealing**: a thin bead of RTV around the base/lid joint and the grommet (or a gasket), RTV under the GPS bulkhead nut, and self-amalgamating tape or a rubber boot over the J1 connection. Mount the case with the cable exits pointing down.

![Inside, lid off](renders/wspramp_case_lid_off_iso.png){width=65%}

![Grommet at the split](renders/wspramp_case_closeup_grommet_split.png){width=48%} ![GPS SMA bulkhead](renders/wspramp_case_closeup_gps_sma.png){width=48%}

*Left: grommet half-hole at the base/lid split. Right: GPS SMA D-hole in the top wall.*
