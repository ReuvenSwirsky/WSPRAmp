# WSPRAmp rev 1.2 - schematic and PCB review (ClaudeReport)

Review date: 2026-12-03. Reviewed at commit `96dfdf9` (branch `rev-1.2-power`), files
`WSPRAmp-layout.kicad_sch` and `WSPRAmp-layout.kicad_pcb`.

This file is the single main notes file for the review: findings, evidence, what was checked,
what was not, and how to pick the work up again.

## Summary

- **No wiring errors found.** Schematic and PCB netlists agree, nothing is unconnected or shorted,
  and the board should work as drawn.
- **5 things to fix before ordering** (items 1-5): wrong part data and one assembly trap.
- **5 things worth fixing** (items 6-10): a key-up current spike, BOM and footprint loose ends,
  and two layout choices.
- **5 cleanup items** (items 11-15).
- Nothing was built or measured. All numbers below are from KiCad checks, hand tracing and SPICE
  with generic FET models.
- Nothing in the repo was changed by the review itself, apart from adding this file. The Status column below was filled on 2026-12-04 (Pacific) after the approved fixes; schematic/PCB cleanup is commit `528db03`, firmware GP6 park-low is `2de68de` on branch `grokbot`.

## How it was checked

1. KiCad 10.0.5 `kicad-cli` ERC, and DRC with `--schematic-parity --severity-all`, run on a scratch
   copy of the project.
2. Schematic netlist exported and compared by hand against every pad's net and position on the PCB.
3. Every track, via and zone listed by net, layer and width; top and bottom renders inspected.
4. Output filter recomputed independently (ABCD matrix, inductor Q = 40) including tolerance and
   L2/L3 coupling cases.
5. Key-up and key-down transients simulated in LTspice, because the project harness skips them.
6. Docs ([REV1.2_POWER.md](./REV1.2_POWER.md), [USER_MANUAL.md](./USER_MANUAL.md)) and the fab
   folders cross-checked against the design files.

## Fix before ordering

| # | Status | Finding |
|---|---|---|
| 1 | done — U3 value is BS170 in sch, PCB and the manual; Toshiba Sim fields kept for SPICE | U3 is labelled with a part that does not exist in TO-92 |
| 2 | done — PCB R4 MPN is now "2.2 kohm 1/4 W"; other parity fields aligned; DRC parity is 0 | R4 still says 6.8 k in the PCB's MPN field |
| 3 | done — silk dots at pad 1 of LP1 and LS1; manual 4c has a start/finish drawing. Turn count/wire still undocumented (not invented) | Transformer winding polarity is not marked anywhere |
| 4 | done — silk says "rev 1.2"; new Gerbers/drills/BOM/pos in docs/fab_rev1.2/. pcbway_production/ and dkred-export/ left in place as rev 1.1 | Fab files in the repo are rev 1.1 |
| 5 | done — Littelfuse P6KE12A figures confirmed (VR 10.2 V, VBR 11.4-12.6 V, VC 16.7 V); sch, PCB, REV1.2_POWER.md and the manual ("never use 12 V or more") updated | D3's MPN text has the wrong voltages |

### 1. U3 is labelled with a part that does not exist in TO-92

- The schematic and PCB value of U3 is `T2N7002AK_G0_00`. Toshiba makes that part only in SOT-23.
- [USER_MANUAL.md](./USER_MANUAL.md) (the "U3 instead of U6" row) repeats it as a TO-92 option.
- The footprint itself is right for a BS170: pad 1 = `/FET_D`, pad 2 = `/FET_G`, pad 3 = GND,
  which is D-G-S.
- **Fix:** rename U3 to BS170 in the schematic, PCB and manual. Keep the SPICE model field only if
  it is still wanted for simulation.

### 2. R4 still says 6.8 k in the PCB's MPN field

- PCB footprint R4: value `2.2k`, MPN field `6.8 kohm 1/4 W`. The schematic says `2.2 kohm 1/4 W`.
- DRC parity reports it: "Field 'MPN' differs (PCB: '6.8 kohm 1/4 W', Schematic: '2.2 kohm 1/4 W')".
- The earlier PCBWay BOM was exported from the PCB, so a new one would carry the wrong resistor.
  With 6.8 k the bias only reaches about 1.96 V instead of about 2.7 V.
- **Fix:** run "Update PCB from schematic" with field updates enabled.

### 3. Transformer winding polarity is not marked anywhere

- LP1 and LS1 are two windings on one FT37-43 core, wired as a series-aiding autotransformer.
- Pad nets on the board:

  | Winding | Pad 1 (x = 91.24 mm, the C2 side) | Pad 2 (x = 76.00 mm, the U3 side) |
  |---|---|---|
  | LP1 | `Net-(C2-Pad1)` (supply side) | `/FET_D` |
  | LS1 | `/FET_D` | `Net-(C7-Pad1)` (output) |

- So the netlist is correct only if **both wires start at the pad-1 end and finish at the pad-2
  end**. A straight bifilar winding with each wire kept on its own row does this.
- If one winding is reversed the two halves oppose each other and the output falls to nearly zero.
- The footprint description says "Verify winding polarity", but there is no dot on the silk and no
  instruction in the manual. The manual also has no confirmed turn count (its section 4c).
- **Fix:** add a start dot at pad 1 of both LP1 and LS1 on the silk, and one sentence in the manual.

### 4. Fab files in the repo are rev 1.1

- [pcbway_production/](../pcbway_production) is dated 2026-09-10 and
  [dkred-export/](../dkred-export) 2026-10-13. The PCB was last changed on 2026-12-03.
- Their drill files hold 80 plated holes with only 0.40, 0.75, 0.80 and 1.00 mm tools. The current
  board has 123 plated holes (101 pads and 22 vias) and also uses 0.30 mm (PA_EN via), 0.71 mm
  (F1), 1.10 mm (D1, D2, U6) and 1.20 mm (D3).
- The last BOM there still lists C4/C6 70.26 pF, C5 227.36 pF, L2/L3 0.46 uH and RP2040-Zero.
- The silk has no revision mark, so a rev 1.1 and a rev 1.2 board cannot be told apart by reading
  them.
- **Fix:** regenerate Gerbers, drills, BOM and position files from the current board, and add
  "rev 1.2" to the silk.

### 5. D3's MPN text has the wrong voltages

- The MPN field and [REV1.2_POWER.md](./REV1.2_POWER.md) say "P6KE12A, 10.2 V standoff,
  13.3-14.7 V breakdown, 19.9 V clamp".
- The 13.3-14.7 V and 19.9 V figures belong to the SMBJ12A. From memory of the Littelfuse
  datasheet, a P6KE12A breaks down at 11.4-12.6 V and clamps at about 16.7 V. The 10.2 V standoff
  is right. **Confirm against the datasheet before editing.**
- The part choice is fine for a 5-9 V supply. The consequence of the real numbers is that a 12 V or
  13.8 V supply makes D3 conduct continuously until F1 trips.
- **Fix:** correct the text in the schematic field, PCB field and the doc.

## Worth fixing

| # | Status | Finding |
|---|---|---|
| 6 | done (partial by design) — "RF before PA_EN" not adopted. LTspice R1 sweep kept R1 at 100 k (22 k/10 k cut U6 Pout ~16%). Firmware 2de68de parks GP6 low after PioDCOStop, which removes the key-down spike. Key-up ~1.37 A / 250 us remains | Supply current spike at key-up and key-down |
| 7 | done — C1 value is "1nF (220pF if U3)" in sch, PCB, BOM and manual; Sim.Params stays C=1n | C1 is 220 pF on the schematic but the main build needs 1 nF |
| 8 | partial — F1 is Bourns MF-R090 (DK MF-R090-ND): right part, but the MF-RHT050 footprint has staggered pads and a courtyard smaller than the 11.7 mm body (not straightened, to avoid a late layout change). RV1 candidate PT10LH05-103A2020-S (geometry matches); J1 is a SparkFun-style edge SMA, MPN not locked. BOM/manual list the candidates | F1, RV1 and J1 footprints are not checked against real parts |
| 9 | not done — rotating L2 or L3 90° would break the short linear C4–L2–C5–L3–C6–J1 path and needs a large RF re-route. Left as is; measure coupling on the first board | L2 and L3 sit end to end on one axis |
| 10 | not done — not a simple clean re-route around the filter; effect should be small (C2 bypass, top pour). Left as is | Drain-feed trace runs under L2 on the bottom layer |

### 6. Supply current spike at key-up and key-down

- Cause: C1 holds its DC voltage when the drive starts or stops, so the average gate voltage steps
  by about half the drive swing and then settles back through R1. The time constant is R1 x C1:
  100 us with 1 nF (U6), 22 us with 220 pF (U3).
- The harness in [wspr_sim.py](../sim/wspr_sim.py) ramps the drive in to avoid this on purpose
  ("avoids the C1 charge-up transient"), so the documented results do not show it.
- Simulated here: 5 V supply through 0.3 ohm, 100 ohm drive, generic FET models, bias already on,
  GP6 low before RF and parked high after RF.

  | | U6, C1 1 nF, Vb 1.9 V | U3 as 2N7000, C1 220 pF, Vb 2.2 V |
  |---|---|---|
  | Supply current, bias on, no RF | 0.092 A | 0.002 A |
  | Supply current, steady RF | 0.150 A | 0.110 A |
  | RF output, steady | 121 mW | 112 mW |
  | Peak supply current at key-up | 1.37 A | 0.30 A |
  | Peak supply current at key-down (GP6 parked high) | 1.45 A | 0.31 A |
  | Lowest rail voltage during the spike | 4.56 V | 4.91 V |
  | Highest RF output during key-up | about 290 mW | about 455 mW |
  | Time to settle | about 250 us | about 60 us |
  | Peak drain voltage | 8.5 V | 9.5 V |

- It is not destructive. In USB mode (a) the dip lands on the Pico's own 5 V, and the burst is a
  short over-power click at the start of each transmission.
- The manual says the firmware raises PA_EN about 1.5 ms before RF starts. That is the order that
  produces the spike.
- **Suggested fix (not simulated, firmware not seen):**
  - Park GP6 low, never high, when RF stops. A low park steps the gate down instead of up.
  - Drop PA_EN before RF stops.
  - Start RF before raising PA_EN. This should reduce the key-up spike rather than remove it: by
    estimate, C1 still passes about 2.7 V peak-to-peak to the U6 gate for the first 100 us.
  - Hardware alternative: a smaller R1 shortens the spike in proportion (10 k gives 10 us with U6).

### 7. C1 is 220 pF on the schematic but the main build needs 1 nF

- The schematic and PCB value is `220pf`. The manual's main build fits U6 and tells the builder to
  use 1 nF (its Step 2).
- A BOM generated from the design will list the U3 value.
- **Fix:** set the value to the main-build part (for example "1nF (220pF with U3)").

### 8. F1, RV1 and J1 footprints are not checked against real parts

- F1 uses the `Fuse_Bourns_MF-RHT050` footprint (0.71 mm drill, 5.1 mm pitch) for an MF-R090. The
  project doc already notes that the body size was not checked. The lead diameter is not checked
  either; the Bourns datasheet could not be read during this review.
- RV1 (10 k horizontal trimmer, 5.00 mm pin spacing) and J1 (edge-launch SMA, 1.5 x 4 mm pads at
  2.54 mm pitch on a 1.6 mm board) have no part number chosen. The manual lists both as open.
- **Fix:** pick parts and compare the datasheet drawings with the footprints before ordering boards.

### 9. L2 and L3 sit end to end on one axis

- Both are at y = 53 mm, L2 from x = 95 to 110 and L3 from x = 114 to 129, so their axes line up.
  For unshielded axial inductors this orientation couples the most at a given spacing.
- Effect of a coupling factor k on the filter (recomputed, Q = 40):

  | Case | Loss at 28.12 MHz | 2nd harmonic | 3rd | 5th |
  |---|---|---|---|---|
  | k = 0 (nominal) | -0.67 dB | -31.3 dB | -50.9 dB | -74.0 dB |
  | k = +0.02 | -0.73 dB | -29.8 dB | -48.0 dB | -67.6 dB |
  | k = -0.02 | -0.62 dB | -33.1 dB | -55.3 dB | -94.4 dB |
  | k = +0.05 | -0.86 dB | -27.9 dB | -44.9 dB | -62.5 dB |
  | k = -0.05 | -0.59 dB | -36.5 dB | -88.3 dB | -69.2 dB |

- The real k was not estimated. The sign depends on how each part is inserted.
- The project doc already rates the 2nd harmonic as marginal against the -43 dBc limit, so there is
  little margin to give away.
- **Fix:** turn one of the two inductors 90 degrees, or measure with a spectrum analyser first.

### 10. Drain-feed trace runs under L2 on the bottom layer

- `Net-(C2-Pad1)` (L1 to C2, LP1 and the C3 snubber) runs 67.5 mm on the bottom layer, including a
  straight section at x = 102 mm from y = 51.5 to 70, which passes under L2 and between C4 and C5.
- It cuts the bottom ground pour under the filter. The top ground pour bridges the cut, and the
  node is bypassed by C2 (0.57 ohm at 28 MHz), so the effect should be small.
- **Fix:** optional. Reroute around the filter, for example along the bottom edge of the board.

## Cleanup

| # | Status | Finding |
|---|---|---|
| 11 | done — 17 no-connects added; hierarchical labels converted to local; two 1.27 mm dangling stubs removed (they were not 0.0127 mm). ERC is 15 lib_symbol_issues only | ERC reports 19 harmless errors. Add no-connect flags to the 16 unused GPIOs and J2 pin 4. Replace the hierarchical labels `PiGPIO4in` and `out` with local labels, since this is the root sheet. Two 0.0127 mm wire stubs also give "unconnected wire endpoint" warnings. |
| 12 | done — net renamed RF_DRV on schematic and PCB | The net `PiGPIO4in` is actually on GP6 (RZ1 pin 7). Rename it, for example `RF_DRV`. |
| 13 | done — stale SPICE sheet text removed | Stale SPICE text on the sheet: `K1 LP LS 0.998` (the parts are LP1 and LS1), `.model VN66AF`, `.param RV 500k`, `.param ALPHA`, `.tran` and `.meas` lines. |
| 14 | done — C3 value is 33 pF in sch, PCB, BOM and manual | C3 is 32 pF, which is not a standard value. The manual already says to buy 33 pF. |
| 15 | done — title WSPRAmp, date 2026-12-04, rev 1.2, comment "10 m WSPR transmitter"; no callsign | The title block is empty (no title, date or revision). |

Other tool output, no action needed unless tidying:

- DRC: 10 `lib_footprint_mismatch` warnings (C1-C7 disc capacitors, RZ1, LS1, L1 differ from their
  library copies). These are the project's known baseline.
- DRC parity: besides R4 (item 2), J1 and J2 have an empty Description on the PCB, and L2, L3, LP1,
  LS1 and RV1 lack the `Sim.Device` field on the PCB. "Update PCB from schematic" clears all of them.
- ERC: 15 `lib_symbol_issues` warnings.

## Checked and correct

- **Netlist:** 0 unconnected items, no shorts, schematic and PCB nets identical.
- **RZ1 module:** pad order and position match the Waveshare Zero pinout (GP0-GP8 on one row,
  GP9-GP13 on the end, GP14, GP15, GP26-GP29, 3V3, GND, 5V on the other row, 15.24 mm row spacing).
  USB connector faces the board edge.
- **GPS header J2:** VCC = 3V3, GND, TX to GP1, RX unconnected, PPS to GP2. Silk matches.
- **FETs:** U3 pads 1-3 = D, G, S. U6 pads 1-3 = G, D, S, matching an IRL510.
- **Power input:** D1, D2 and D3 cathodes on the right nets, C8 positive on VIN, U5 pins 1-3 =
  IN, GND, OUT. JP1 (EXT / AMP / USB) and JP2 (REG / 5V) silk matches the nets.
- **Bias:** maximum Vb = 3.3 V x 10 k / 12.2 k = 2.70 V, as documented.
- **Output filter:** -0.67 dB at 28.12 MHz, 2nd harmonic -31.3 dB, 3rd -50.9 dB, -3 dB point at
  34.5 MHz. Worst case over L +/-10 % and C +/-5 %: -0.74 dB and 2nd harmonic -27.3 dB. These match
  [REV1.2_POWER.md](./REV1.2_POWER.md). Input return loss is about 14.5 dB nominal.
- **Reactances at 28.12 MHz:** C7 1.2 ohm, C2 0.57 ohm, C1 (220 pF) 25.7 ohm, L1 177 ohm,
  LP1 442 ohm.
- **Layout basics:** ground pour on both layers, 20 ground vias, track widths 0.3-0.6 mm, mounting
  holes have copper-free areas, SMA pads meet the board edge by a deliberate rule.

## Not verified

- No hardware was built or measured.
- FET models are generic guesses (the project's own `MBIG` and `M7000` models), not vendor models.
- Part availability and prices were not checked.
- P6KE12A numbers (item 5) and the "SOT-23 only" statement (item 1) are from memory, not from a
  datasheet fetched during the review.
- MF-R090 lead diameter and body size against the F1 footprint.
- LP1/LS1 turn count and wire size (still undocumented in the project).
- The firmware was not read; the PA_EN timing in item 6 comes from the manual's description.
- The firmware-sequence fix in item 6 was not simulated.
- Thermal behaviour, and harmonic levels of the whole amplifier, were not re-simulated.

## Notes for continuing

### Next steps, in order

1. Apply items 1, 2, 5, 7 and 11-15: text and field edits, no netlist change.
2. Add the winding dots and "rev 1.2" to the silk (items 3 and 4).
3. Decide on items 9 and 10 (the only ones that move copper).
4. Re-run ERC and DRC, then regenerate the fab outputs (item 4).
5. Simulate the proposed key sequence from item 6: RF first, then PA_EN; PA_EN off, then RF off,
   GP6 parked low. Also try R1 = 10 k.
6. Read the Bourns MF-R datasheet for the MF-R090 lead diameter (item 8).
7. Confirm the P6KE12A figures from the Littelfuse datasheet (item 5).

### How to re-run the checks

```powershell
$k = 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe'
& $k sch erc --severity-all --format json --units mm -o erc.json WSPRAmp-layout.kicad_sch
& $k pcb drc --schematic-parity --severity-all --format json --units mm -o drc.json WSPRAmp-layout.kicad_pcb
& $k sch export netlist --format kicadsexpr -o sch.net WSPRAmp-layout.kicad_sch
```

- Run these on a copy of the project (the `.kicad_sch`, `.kicad_pcb`, `.kicad_pro`, `.kicad_dru`,
  both lib tables and `LocalModels/`). Running DRC in place rewrites `WSPRAmp-layout.kicad_pro`,
  which is why [check.ps1](../sim/check.ps1) ends with a `git checkout` of that file.
- `WSPRAmp-layout.kicad_pro` already showed as modified in `git status` before this review started.
- Expected results: ERC 36 violations (19 `pin_not_connected`, 2 `unconnected_wire_endpoint`,
  15 `lib_symbol_issues`); DRC 10 `lib_footprint_mismatch`, 0 unconnected, 8 parity notes.

### Simulation pitfalls found

- LTspice path: `C:\Users\rober\AppData\Local\Programs\ADI\LTspice\LTspice.exe` (run with `-b`).
- With default tolerances and a maximum step of T/50, the 2N7000 model gave a **false** result:
  the average gate voltage drifted from 2.2 V up to 2.87 V and the output read 334 mW instead of
  111 mW. Adding `method=gear reltol=1e-5` with a maximum step of T/200 gives the correct result.
  The project harness uses T/150 and its documented 2N7000 figure (116 mW at 100 ohm drive) agrees
  with the correct value, so the documented results do not appear to be affected.
- `read_raw()` in [wspr_sim.py](../sim/wspr_sim.py) assumes 32-bit values. A `.raw` written with
  `numdgt=7` holds 64-bit values and reads back as garbage, so use a 64-bit reader for those.
- Long transients produce very large `.raw` files (about 60 MB per 900 us). Save only the needed
  signals with `.save` and delete the `.raw` afterwards.

### Transient test netlist used for item 6

Amplifier netlist as generated by [wspr_sim.py](../sim/wspr_sim.py), with these changes:

- Supply: `Vsup` 5 V, `Rsup` 0.3 ohm, C14 10 uF with 0.02 ohm in series, C15 100 nF.
- L1 series resistance 0.13 ohm.
- Bias: 3.3 V to R4 2.2 k to RV1 10 k split at the wiper for the wanted Vb, R1 100 k to the gate.
- Drive: 0 V until t0, then a 3.3 V square wave at 28.1246 MHz through 100 ohm and C1, then held
  at 3.3 V after t1.
- U6 case: t0 = 20 us, RF for 450 us, 400 us tail. U3 case: RF for 150 us, 150 us tail.

## Follow-up (2026-12-04)

Work applied on branch `rev-1.2-power` (owner-approved, keep it simple for a first build). Firmware
change is local on `pico-WSPR-tx-enhanced` branch `grokbot` only; nothing was pushed.

### ERC / DRC counts

| | ERC | DRC |
|---|---|---|
| At review (`96dfdf9`) | 36 (19 pin_not_connected, 2 unconnected_wire_endpoint, 15 lib_symbol_issues) | 10 lib_footprint_mismatch (baseline) plus schematic-parity field differences |
| After cleanup (`528db03`) | 15 (lib_symbol_issues only) | 10 lib_footprint_mismatch, 0 unconnected, 0 parity |

Checks were run with `kicad-cli` on a scratch copy of the project (in-place DRC rewrites `.kicad_pro`).

### R1 key-up / key-down sweep (LTspice, gear, reltol=1e-5)

R1 was swept at 100 k, 22 k and 10 k for U6 (C1=1 nF, Vb=1.9 V) and U3 (C1=220 pF, Vb=2.2 V),
park-high and park-low after RF. Bias still sets correctly in every case (`vg_bias` = Vb).

| Case | i_bias | i_steady | Pout_steady | i_peak_up | i_peak_dn | vrail_min |
|---|---:|---:|---:|---:|---:|---:|
| U6 100k, park high | 0.0925 A | 0.155 A | 125 mW | 1.367 A | 1.453 A | 4.56 V |
| U6 100k, park low | 0.0925 A | 0.155 A | 125 mW | 1.367 A | 0.148 A | 4.56 V |
| U6 22k | | | 105 mW (−16%) | 1.11 A | | |
| U6 10k | | | 104 mW (−17%) | 0.93 A | | |
| U3 100k, park high | 2.2 mA | | 118 mW | 0.304 A | 0.308 A | |
| U3 100k, park low | | | 118 mW | | 0.109 A | |
| U3 22k / 10k | | | 108 mW | smaller | | |

**Decision: keep R1 = 100 k.** 22 k and 10 k cut the key-up spike but drop U6 steady output about
16%, which fails the "no downside / steady output unchanged" test. Parking GP6 low (firmware
`2de68de`) essentially removes the key-down spike at 100 k. The remaining key-up burst (~1.37 A
for ~250 us, rail to 4.56 V) is not judged destructive. "Start RF before PA_EN" was not adopted.
Log: [review_fixes/r1_spike_sim.txt](./review_fixes/r1_spike_sim.txt).

### Fab and renders

- New outputs: [fab_rev1.2/](./fab_rev1.2/) (Gerbers, PTH/NPTH drills, BOM, positions). Generated
  2026-12-04 Pacific from the cleaned board. Drill tools include 0.30, 0.71, 1.10 and 1.20 mm.
- Leave [pcbway_production/](../pcbway_production/) (2026-09-10) and [dkred-export/](../dkred-export/)
  (2026-10-13) in place; they are **rev 1.1** and must not be used to order this board.
- Before/after PCB renders: [review_fixes/pcb_before_front.png](./review_fixes/pcb_before_front.png)
  (commit `d4e0942`) and [review_fixes/pcb_after_front.png](./review_fixes/pcb_after_front.png).

### Still for Robert to decide

- Whether to straighten the F1 footprint (in-line 5.1 mm pads and an 11.7 mm courtyard, short
  pad-2 re-route) before a board order.
- Lock or change the RV1 and J1 candidate part numbers after checking stock and drawings.
- Confirm LP1/LS1 turn count and wire (still unknown; not invented).
- Merge `grokbot` (`2de68de`) into firmware `main` only after a hardware test. UF2:
  `D:\repos\pico-WSPR-tx-enhanced\build-grokbot\pico-wspr-tx-enhanced.uf2`, SHA-256
  `5CAA93DE30CDE417F7020596E2FFD561F9E792C9C1AA3AF35C89C123C25D4BA6` (compile-checked, not flashed).
