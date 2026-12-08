# WSPRAmp rev 1.3 - GND thermal reliefs (branch `rev-1.3`, from `rev-1.2` @ 58f5c17)

Request: add thermal relief to the ground connections, as far as the RF design allows.

## What was already there
Rev 1.2 GND pours (F.Cu and B.Cu) used KiCad's default **thermal** pad connection (4 spokes at 45 deg,
0.3 mm spoke / 0.3 mm gap). Only these GND pads had a per-pad *solid* override: U3.3, C4.2, C5.2, C6.2 and the four
J1 SMA ground pads. All other GND pads (headers, bypass caps, RV1, D3, U5, RZ1...) were already relieved.
GND vias are solid (as in rev 1.2).

## Changes in rev 1.3
| Item | Rev 1.2 | Rev 1.3 |
|---|---|---|
| Thermal spoke width (both GND pours) | 0.30 mm | **0.50 mm** (stronger spokes, less spoke inductance) |
| Thermal gap (both GND pours) | 0.30 mm | **0.50 mm** (better heat isolation, easier hand soldering) |
| C2.2 (10 nF PA supply / transformer-primary bypass) | thermal | **solid** (carries the PA RF return current) |
| U6.3 (optional IRL510 / TO-220 FET source) | thermal | **solid** (PA source return, same role as U3.3) |
| Title block, silk text | 1.2 | 1.3 (date 2026-12-08) |

Everything else (placement, tracks, outline, drills, mask, paste, BOM, pos) is unchanged. No footprint geometry was
changed (RV1 and J1 untouched; C7 stays 100 nF).

## Pads kept solid and why
- **U3.3** BS170 source, **U6.3** optional TO-220 source: the PA's RF/DC return; keep the shortest, lowest-inductance path.
- **J1 (4 GND pads)**: edge-launch SMA, SMD pads, ground continuity to the connector shell matters for impedance and the
  connector needs the copper as a heat sink anyway.
- **C4.2, C5.2, C6.2**: shunt capacitors of the output low-pass filter; their ground returns set the filter's shunt path.
- **C2.2**: bypass at the PA drain feed (transformer primary), carries the PA RF current.
Spoke inductance (4 x 0.5 mm spokes, roughly 0.2-0.5 nH total) is negligible at 28 MHz (0.5 nH = 0.09 ohm) and would
be fine for most of these; the solid choice is just conservative where RF current is highest.

## Pads now/still thermal (hand soldering easier)
All other GND pads: C9, C10, C11, C12, C13, C14, C15, C8, D3, U5, J2.2, J3.2, RZ1.22, RV1.3.

## Verification
- kicad-cli 10.0.8: zones refilled, DRC with all severities: 0 errors, 0 unconnected items, 35 warnings
  (`lib_footprint_issues` / `lib_footprint_mismatch`, due to footprint libraries not enabled in the CLI environment).
  Rev 1.2 baseline under the same conditions: identical 35 warnings, 0 errors, 0 unconnected. No new violations.
- Fab package: `docs/fab_rev1.3/WSPRAmp_rev1.3_gerbers.zip`. F.Cu and B.Cu differ from rev 1.2; mask, paste, edge and
  drill hits are identical; silk differs only by the rev text.
- Previews: `docs/fab_rev1.3/preview/` (full-board F/B copper with solid pads circled, plus close-ups of every GND pad).
