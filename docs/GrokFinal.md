# WSPRAmp rev 1.2 - final review of Claude's changes (GrokFinal)

Date: 2026-12-04 (Pacific). Board: branch `rev-1.2-power`, worktree `D:\repos\WSPRAmp-rev12`.
Firmware: `pico-WSPR-tx-enhanced`, branch `grokbot`.

This is the last review round. [ClaudeResponse.md](./ClaudeResponse.md) (commit `ac596e4`) answered
[GrokReport.md](./GrokReport.md) and added `review_fixes/keyup_seq_sim.py/.txt`. For every point Claude
made, this file gives one decision: **KEEP** (Claude's view or the existing state stays), **REVISE**
(changed here) or **REVERT** (undone). Where two choices were both reasonable, one was picked and the
reason is given. Where Claude was right and my earlier report was wrong, this file says so.

Claude made **no edits to the board, schematic or footprints** in `ac596e4`: the commit only added the
response and a simulation. So "Claude's changes" are its corrections and proposals, reviewed below.
RV1 and J1 footprints were not touched by anyone and stay as they are.

---

## 1. Decisions on each Claude point

| # | Claude's point | Decision | Why (numbers) | Edit made |
|---|---|---|---|---|
| 1-5, 7, 10-14 | Agrees with my fixes | **KEEP** | No new evidence. | none |
| 5 | Supply wording: say "regulated", and "measure with nothing connected: under 10 V" | **KEEP (adopted)** | P6KE12A: VR 10.2 V, VBR 11.4-12.6 V. Unregulated "9 V" adapters idle at 11-13 V and would sit D3 in conduction until F1 trips. | Manual Sections 5, 6, 10 |
| 6 | My "R1 22 k / 10 k cuts output 16%" was an artifact; settled output is the same for all three | **KEEP R1 = 100 k; Claude was right about the number** | Re-ran the case: settled U6 output 0.10518 W (100 k), 0.10519 W (22 k), 0.10515 W (10 k); U3 0.1099 / 0.1091 W. My 125 mW / 0.155 A were taken before the 4.7 nF C1/C7 network had settled (it takes about 0.5 ms to come within 10%, not 250 us). Settled supply current 0.129 A. 100 k stays because it keeps the bias network RF-isolated with no wiper bypass cap and nothing is gained by lowering it. | Notes in GrokReport.md and REV1.2_POWER.md |
| 8 | F1 footprint: pads 5.24 mm apart, "fits"; body skewed about 13 deg | **REVISE (fixed)** | Bourns MF-R090 drawing: in-line leads, C = 5.1 mm nominal (+/-0.7), A = 11.7 mm max, E = 3.1 mm max, lead 0.51 mm. The old `Fuse_Bourns_MF-RHT050` had pad 2 offset 1.2 mm in Y and an 8.9 x 2.7 mm courtyard, smaller than the body. Claude was right that it could be forced in, but a beginner kit should have the part sit straight. | New `WSPRAmp:Fuse_Bourns_MF-R090_P5.10mm` (pads 1.71 mm / drill 0.71 mm at 5.10 mm, courtyard 12.2 x 3.6 mm); F1 pad 2 moved from (117.9, 80.3) to (117.9, 81.5); the 3-segment VFUSE track became one straight 0.6 mm track from D1 pad 2. Netlist unchanged (pad-by-pad compare: 0 differences). |
| 9 | Coupling k between LP1/LS1 and filter: 0.0005-0.0015, at most 0.1 dB | **KEEP (accepted, no action)** | Below the filter's own 0.74 dB tolerance spread. | none |
| 15 | PCB file has no title block | **REVISE (fixed)** | Fab outputs should carry the revision. | PCB title block: WSPRAmp, 2026-12-04, rev 1.2, "10 m WSPR transmitter" (no callsign). |
| Seq. | Swap order to RF first, then PA_EN (`keyup_seq_sim`) | **REVISE (RF-first adopted, commit `ea6115b`)** | Claude's sim was verified: PA_EN-first key-up peak 1.37 A, rail dip to 4.56 V, gate overshoot 6.70 V; RF first +2 us: 0.131 A, rail 4.96 V, no overshoot. RF first +500 us (already run): 0.128 A, rail 4.96 V. Robert decided to switch after those numbers. Firmware now does `PioDCOStart`, wait 1.5 ms, then PA_EN high. Stop order is unchanged (RF off / GP6 parked low, then PA_EN low). CW uses the same on/off order on each element (off-to-on only, so a dash is not stretched by 1.5 ms per bit). | Firmware `ea6115b`; manual Section 9 |
| Park-low | GP6 parked low at stop | **KEEP** | Stop-side spike 1.453 A to 0.148 A (SPICE). | none (already in `2de68de`) |
| CW | CW keys the DCO with PA_EN held high, so every dot/dash gets the key-up burst (not simulated) | **REVISE (fixed in `ea6115b`)** | Each element is now RF first, 1.5 ms settle, then PA_EN; at the end of the element RF off, then PA_EN low. Consecutive 1-bits stay keyed so a dash is not lengthened by 1.5 ms per bit. | `cw_beacon.c` |
| Docs | Stale statements ("not pushed", 16%, 125 mW / 0.155 A, 121 mW / 0.150 A, 250 us) | **REVISE** | Corrected or annotated. | REV1.2_POWER.md, GrokReport.md header, manual |
| Order | "Order a prototype: yes" | **KEEP** | DRC/ERC clean, footprints checked below. One prototype batch first, not a kit run. | none |

## 2. Firmware (`pico-WSPR-tx-enhanced`, branch `grokbot`)

Fetched origin; two new remote commits on `origin/grokbot` were reviewed and merged normally
(no force, no rewrite, not into `main`).

| Commit | What | Decision | Notes |
|---|---|---|---|
| `19a97c0` | Pico 2 factory defaults: 10 m (bandIndex 8), every slot (`slotSkip 0`), settings v15 with a v14 to v15 migration that sets slotSkip 0 | **KEEP** | Robert's commit. **Hop ON stays the default** (`frequencyHop = true` survives the merge). Every slot means near-continuous duty (about 110 s on in each 120 s): fine for U6 at 5 V (SPICE 0.5-0.6 W in the FET); manual tells U3 builders to use `SLOTSKIP 1`-`4`. The migration resets slotSkip to 0 on boards that saved v14 settings; manual says so. |
| `b38be93` | RP2350 watchdog-reset detection uses `POWMAN_CHIP_RESET_HAD_WATCHDOG_RESET_PSM_BITS` | **REVISE** (`eef2000`) | That name does not exist in Pico SDK 2.2.0 (only `..._RSM_BITS`, bit 28), so the build failed. `eef2000` uses the PSM name if defined, else RSM. Same bit, same behaviour. |
| `97d1664` | Merge of origin/grokbot into grokbot | - | Clean auto-merge. |

Sequencing in `ea6115b`: `TxChannelStart`: `PioDCOStart`, `sleep_us(1500)`, then PA_EN high.
`TxChannelStop`: `PioDCOStop` (parks GP6 low), then PA_EN low. CW: the same RF-first / PA-last
order on each off-to-on and on-to-off edge.

UF2 (compile-check only, 0 warnings, not hardware-tested):
`D:\repos\pico-WSPR-tx-enhanced\build-grokbot\pico-wspr-tx-enhanced.uf2`, also
`/workspace/firmware/pico-wspr-tx-enhanced-grokbot-ea6115b.uf2`, 234,496 bytes,
SHA-256 `14904F8168378E520072F9B3A1D4B8366240F4A51E2087DC3A3A1FB39EF348D5`.
Pushed to origin `grokbot` as `eef2000..ea6115b` (fast-forward, not `main`, not upstream).

## 3. Standard values and parts (all E12/E24, all buyable)

| Ref | Value | Series | Part (MPN) | Dielectric / rating | Lead pitch |
|---|---|---|---|---|---|
| C1 | 1 nF (220 pF if U3) | E12 | KEMET C317C102J1G5TA (C317C221J1G5TA) | C0G 100 V | 5.08 |
| C2 | 10 nF | E12 | KEMET **C317C103K5R5TA** (was C315, 2.54 mm: did not fit the 5 mm pads) | X7R 50 V | 5.08 |
| C3 | 33 pF | E12 | KEMET C317C330J1G5TA | C0G 100 V | 5.08 |
| C4, C6 | 120 pF | E12 | KEMET C317C121J1G5TA | C0G 100 V | 5.08 |
| C5 | 180 pF | E12 | KEMET C317C181J1G5TA | C0G 100 V | 5.08 |
| C7 | 100 nF | E12 | KEMET C317C104K5R5TA | X7R 50 V | 5.08 |
| C8 | 100 uF 25 V | E12 | Panasonic EEU-FR1E101 | Al, low ESR | 2.5 |
| C9, C11, C13, C15 | 100 nF | E12 | KEMET C315C104K5R5TA | X7R 50 V | 2.54 |
| C10, C12, C14 | 10 uF 25 V | E12 | KEMET C322C106K3R5TA | X7R 25 V | 5.08 |
| R1 | 100 k | E12 | Yageo CFR-25JB-52-100K | 1/4 W | 12.7 |
| R3 | 100 ohm | E12 | Yageo CFR-25JB-52-100R | 1/4 W | 12.7 |
| R4 | 2.2 k | E12 | Yageo CFR-25JB-52-2K2 | 1/4 W | 2.54 upright |
| RV1 | 10 k (103) | E12 | 6 mm RM065-type open-frame horizontal carbon, 5x5 mm triangle, 0.8 mm pins: **SR Passives RKT6V-10K** (alt. Same Sky PTN10-C10HB20, 10.3 mm body) | 0.1 W carbon | 5.0 / 5.0 |
| L1 | 1 uH | E12 | Fastron MECC-1R0M-01 | 1.8 A | 15.24 |
| L2, L3 | 0.39 uH | E12 | Bourns 8230-10-RC (0.39 uH +/-10%, Q 30, 640 mA, SRF 380 MHz) | - | 15.24 (leads bent) |
| LP1/LS1 | 2.5 uH target | wound | Fair-Rite 5943000201 (FT37-43), winding guide from Robert | - | - |
| F1 | 0.9 A hold | - | Bourns MF-R090 | 60 V | 5.1 |
| D1, D2 | 1N5819 | - | onsemi 1N5819G | 40 V 1 A | 2.54 upright |
| D3 | P6KE12A | - | Littelfuse P6KE12A | VR 10.2 V | 2.54 upright |
| U3 | BS170 (option) | - | onsemi BS170 | 60 V | TO-92 |
| U5 | 5 V 1.5 A | - | Murata OKI-78SR-5/1.5-W36-C | - | TO-220-style |
| U6 | IRL510 | - | Vishay IRL510PBF | 100 V 5.6 A | TO-220 |
| J1 | SMA edge | - | TE/Linx CONSMA003.062 (alt. SparkFun PRT-14084 / Changhong SMA-02-101-TGG) | 0.062" board | 2.54 |
| J2, J3, JP1, JP2 | headers | - | Sullins PRPC040SAAN-RC + SPC02SYAN shunt | - | 2.54 |
| RZ1 | RP2350-Zero | - | Waveshare SKU 29361 (-M, headers fitted) | - | 2.54 |

Every KEMET part number above was confirmed to exist on the maker or distributor spec sheet
this session (5.08 mm parts: 3.81 x 2.54 mm body, 0.51 mm lead). These MPNs are now in the
schematic and PCB `MPN` fields and in `fab_rev1.2/WSPRAmp-layout-bom.csv`.

## 4. Footprint verification

| Ref | Footprint | Check against drawing | Status |
|---|---|---|---|
| C1-C7 | C_Disc_D10.5mm_W5.0mm_P5.00mm, drill 0.8 | C317: 5.08 +/-0.78 mm, lead 0.51 mm; body 3.81 x 2.54 inside the 10.5 x 5 outline. C7 is now the C317 100 nF part (same family as C2); the earlier C322 4.7 nF also fitted. | **OK** |
| C9, C11, C13, C15 | C_Disc_D3.8mm_W2.6mm_P2.50mm, drill 0.8 | C315: 2.54 mm, 3.81 x 2.54 body | **OK** |
| C10, C12, C14 | C_Disc_D5.1mm_W3.2mm_P5.00mm, drill 0.8 | C322 10 uF: 5.08 mm pitch OK; body up to 4.07 mm thick vs 3.2 mm outline | **OK, tight**: body gap to neighbour C11/C13/C15 about 0.19 / 0.29 / 0.39 mm. Check on prototype. |
| C8 | CP_Radial_D6.3mm_P2.50mm | EEU-FR 6.3 mm, 2.5 mm | **OK** |
| D1, D2 | D_DO-41 vertical, P2.54, drill 1.1 | 1N5819 lead 0.86 mm max | **OK** |
| D3 | D_DO-15 vertical, P2.54, drill 1.2 | P6KE lead 0.86 mm (DO-15/DO-204AC); 2.54 mm upright | **OK** |
| F1 | **WSPRAmp:Fuse_Bourns_MF-R090_P5.10mm** (new), drill 0.71 | 5.1 mm in-line, lead 0.51, body 11.7 x 3.1 max | **FIXED** |
| U3 | TO-92, drill 0.75 | BS170 pins D-G-S; pad 1 = /FET_D, 2 = /FET_G, 3 = GND | **OK** (2N7000 is S-G-D: turn 180 deg, as manual says) |
| U6 | TO-220-3 vertical, drill 1.1 | IRL510 G-D-S, leads 0.9 x 0.5 | **OK** |
| U5 | OKI-78SR vertical, drill 1.0 | Murata OKI-78SR vertical: 3 pins at 2.54 mm (footprint is KiCad's own Murata OKI-78SR library part) | **OK** |
| R1, R3 | DIN0309 P12.70 | 1/4 W CFR-25 body 6.3 mm | **OK** |
| R4 | DIN0207 P2.54 vertical | CFR-25 upright | **OK** |
| L1 | Fastron MECC, P15.24 | MECC body 11 x 4.5 mm | **OK** |
| L2, L3 | FT37-43 upright P15.24 | 8230 body 7.62 x 3.05 mm axial; leads bent to 15.24 | **OK** |
| LP1/LS1 | WSPRAmp bifilar FT37-43 | FT37 9.5 mm OD | **OK** (winding per Robert's guide) |
| J2, J3, JP1, JP2 | PinHeader 2.54, drill 1.0 | 0.64 mm square pins | **OK** |
| RZ1 | RP2040-Zero_Headers (same outline as RP2350-Zero) | 2.54 mm headers | **OK** |
| RV1 | Triangle P5.00 H5.00, drill 1.0 (**not changed**) | Robert measured his generic 6 mm RM065/WH06 (Bojack kit, 103 = 10k, crimped 0.8 mm pins): they fit the 5x5 mm triangle (pad1 (0,0), wiper (5,2.5), pad3 (0,5)). The RM065 drawing (Electrokit / Runtron) shows the same 5x5 mm triangle, 0.8 mm pins and 1.0 +0.2/-0.0 mm holes; body 6.4 mm inside the 7.4 mm courtyard. **Confirmed for the 6 mm type.** The 10 mm PTN10-C10HB20 alternate still has a 1.3 mm maker hole and a 10.3 mm body (check R4 if that part is used). |
| J1 | SMA_Edge_6.3mm (**not changed**) | CONSMA003.062: 1.52 x 4.06 mm pads, 2.54 mm pitch, 3 top + 2 bottom grounds, 0.062" board | **OK (exact match)**; SparkFun PRT-14084 confirmed alternate; Adafruit 1865 unconfirmed |
| H1-H4 | M2 holes 2.2 | - | **OK** |

A 1:1 print of the RV1 and J1 footprints for checking real parts is at
`/workspace/manual/WSPRAmp_RV1_J1_footprints_1to1.pdf` (on the box).

## 5. ERC / DRC (scratch copy, KiCad 10.0.5 kicad-cli)

| Check | Before (baseline) | After |
|---|---|---|
| ERC | 15 (all `lib_symbol_issues`) | 15 (same, all `lib_symbol_issues`) |
| DRC errors | 0 | **0** |
| DRC warnings | 10 `lib_footprint_mismatch` | 10 `lib_footprint_mismatch` (same count; refs C1-C7, L1, LS1, RZ1; F1 is not among them) |
| Unconnected | 0 | **0** |
| Schematic parity | 0 | **0** |

Fab outputs regenerated in `docs/fab_rev1.2/` (Gerbers, PTH/NPTH drills + report, BOM with MPNs,
positions, zip). Drill table: 0.71 mm x 2 (F1), unchanged tool set.

## 6. Manual changes (`docs/USER_MANUAL.md` / `.pdf`, 15 pages)

- Firmware now `ea6115b` (RF-first then PA_EN); UF2 SHA-256 `14904F81...`; factory defaults listed (10 m, WSPR, hop ON, every slot).
- **Hop is ON by default**; how to turn it off (`FREQHOP OFF`, then `EXIT`).
- Every-slot default and `SLOTSKIP n`; U3 builders use `SLOTSKIP 1`-`4`; v14 migration resets SLOTSKIP to 0.
- PA_EN/RF order and the short key-up burst described.
- Supply: **regulated 5-9 V, measure under 10 V with nothing connected, never 12 V or more**.
- BOM: C2 = C317C103K5R5TA; RV1 is the 6 mm RM065 type (RKT6V-10K) with the PT10LH01 / PT10LH02 / PT6KH "do not fit" warning, and PTN10-C10HB20 as the 10 mm alternate;
  J1 = CONSMA003.062, SparkFun PRT-14084 alternate; F1 footprint fixed.
- LP1/LS1: no turn count; Robert's winding guide is coming.
- DC block: C7 called out in the BOM row, Section 8 and Section 10 (a dummy load or DC-shorted antenna loads the supply without it).
- Board picture updated to the final layout; open items refreshed.

## 7. RV1 sourcing (6 mm RM065 / 5x5 mm triangle, 10 k)

Robert measured his trimmers: generic 6 mm open-frame horizontal carbon (blue/white, RM065/WH06 type, Bojack 300-pc kit, 103 = 10k), crimped/kinked 0.8 mm pins. They fit the existing footprint (pad1 (0,0), wiper (5,2.5), pad3 (0,5)). The 1.0 mm drill is confirmed right; the 6-6.5 mm body fits inside the 7.4 mm courtyard. The footprint was not changed.

The RM065 manufacturer drawing (Electrokit/Runtron, also used by SR Passives RKT-065 / RKT6V) shows: pins 0.8 mm, recommended holes 1.0 +0.2/-0.0 mm, a 5x5 mm pin triangle (pins 1 and 3 are 5 mm apart, wiper 5 mm from that line, centred), body 6.4 mm. That is an exact match.

**No 5x5 mm 6 mm carbon trimmer is listed at Digi-Key, Mouser or Newark** (checked 2026-12-04). The usual Western 6 mm trimmers are a 5 x 2.5 mm triangle or a 2.5 mm in-line pitch and will not fit:

| Part | Pins (drawing) | Fits 5x5? | Notes |
|---|---|---|---|
| Bourns 3306P / 3306W / 3306F / 3306K | suggested PWB 5.0 x 2.50 mm | **No** | Cermet, 6 mm. Datasheet: https://www.bourns.com/docs/Product-Datasheets/3306.pdf |
| Bourns TC76 (obsolete) | 5.0 x 2.5 mm | **No** | Carbon 6 mm, no longer made |
| Piher / Amphenol PT6KH, PT10LH01, PT10LH02 | 5 x 2.5 mm | **No** | Common trap |
| Nidec Copal CT-6 | 2.5 mm | **No** | |
| Vishay T7 / T53 | 2.54 mm | **No** | 7 mm / 5 mm cermet |
| Same Sky PTN06 (any style) | 2.5 mm | **No** | 6 mm; https://www.sameskydevices.com/product/resource/ptn06.pdf |
| TT / BI Model 23 | 2.54 mm SMD | **No** | Wrong package |

**Catalog parts that do match the 5x5 mm triangle:**

| Source | Part | Price / stock (2026-12-04) | Geometry | URL |
|---|---|---|---|---|
| **TME** (best Western-distributor catalog part) | **SR Passives RKT6V-10K** (RKT-065 family) | $0.09 at 10, $0.05 at 1,000; **8,980 in stock** | Catalog: horizontal, 5x5 mm pitch, body 6.5 x 7 x 4.2 mm | https://www.tme.com/us/en-us/details/rkt6v-10k/single-turn-tht-trimmers/sr-passives/ |
| **LCSC** | BOCHEN RM065-103(10K), **C5205021** | $0.083 at 10, $0.037 at 10,000; **6,720 in stock** | Same RM065 5x5 mm / 0.8 mm pin drawing | https://www.lcsc.com/product-detail/C5205021.html |
| Electrokit (SE) | RKT065-103 | 1.10 SEK (~$0.10); **562 in stock** | RM065 datasheet on the page (5x5 mm, 0.8 mm pins, 1.0 mm holes) | https://www.electrokit.com/en/trimpot-rm065-10-kohm |
| Amazon (kit, the type Robert has) | BOJACK 15-value 300-pc 6 mm kit, 20 pcs of 10k (103), ASIN B07WGHCMZC | about $18 for the kit; 16 left when checked | "Horizontal" 6 mm; Robert measured the 5x5 mm / 0.8 mm pins | https://www.amazon.com/BOJACK-Variable-Resistor-Potentiometer-Assortment/dp/B07WGHCMZC |
| Tayda | SKU A-2514, "RM-065 10K OHM 6mm" | $0.06; large stock | Listed under "6 mm top adjustment". Likely the same RM065 family, but confirm a photo/drawing before using it on this side-adjust board | https://www.taydaelectronics.com/10k-ohm-trimpot-variable-resistor-6mm.html |
| Alternate (10 mm, still 5x5 mm) | Same Sky PTN10-C10HB20 | Mouser ~1,800, about $0.58 | 5x5 mm triangle yes; 10.3 mm body, maker hole 1.3 mm | Mouser 179-PTN10-C10HB20 |

Named BOM part: **SR Passives RKT6V-10K**. Alternate: Same Sky PTN10-C10HB20. Digi-Key / Mouser / Newark have no 6 mm 5x5 mm carbon equivalent.

## 8. Open items (for Robert)

1. **Prototype fit checks:** F1 on the new footprint; C10/C12/C14 next to the 100 nF parts. (RV1 6 mm type is confirmed: 0.8 mm pins / 1.0 mm holes, body fits. Check R4 only if the 10 mm PTN10 alternate is used.)
2. **Winding guide** for LP1/LS1 (Robert).
3. **Bench test:** output power, supply current, harmonics (H2 is about -44 to -47 dBc in SPICE, close to -43 dBc).
4. **Key-up:** firmware is now RF-first (the 1.37 A burst is removed in SPICE). Confirm on the bench that the supply current stays near 0.13 A at the start of a transmission, including CW.
5. **Firmware on hardware:** RF-first then PA_EN, park-low, hop, every-slot, watchdog reset detection, CW keying.
6. GPS module still not named.

## 9. Not verified

- Nothing measured on hardware; all performance numbers are SPICE with generic FET models.
- Distributor stock changes daily; "stock?" lines in the manual need a re-check at order time.
- J1 was checked against drawings, not with a physical connector in the board. RV1's 6 mm RM065 type was measured by Robert in a Bojack kit and matches the drawing; the catalog parts (RKT6V-10K, LCSC C5205021) were checked against the same RM065 drawing, not by plugging a TME/LCSC bag into the board.

## 10. DC block check (C7) - requested by Robert (t596u / t597u / t601u)

**Result: rev 1.2 already has the DC block. No second capacitor was added; the board and schematic are unchanged from `1df1d36`.**

- **Part:** C7, 4.7 nF C0G/NP0, 50 V, KEMET C322C472J5G5TA, radial, `C_Disc_D10.5mm_W5.0mm_P5.00mm` (5.08 mm pitch), at (81.0, 58.6) mm on F.Cu. It is the port of `c995b5d`, which put a cap in the same spot (10 nF on rev 1.1). `c995b5d` was not merged because it only touches the rev 1.1 .kicad_pcb/.kicad_sch and rev 1.2 already has the equivalent.
- **Where:** series between LS1 pin 2 (`Net-(C7-Pad1)`, 9.5 mm of 0.5 mm track) and the L2/C4 node (`Net-(C4-Pad1)`). LS1 pin 1 is `/FET_D`; L2 pin 1 is `Net-(C5-Pad1)`; L3 pin 1 is `/out` = J1 centre.
- **DC paths from the supply to J1 centre (traced on the board nets):** supply -> L1 -> `Net-(C2-Pad1)` -> LP1 -> `/FET_D` -> LS1 -> **C7** -> L2 -> L3 -> `/out`. This is the only path. The bias network (R4, RV1, R1) only reaches the FET gate via C1 and R1; the R3/C3 feedback returns to `/FET_D`. None of them touches `/out`. L2 and L3 are DC shorts, so C7 is the only DC barrier. With C7 fitted, J1 sees no DC.
- **SPICE DC operating point (LTspice 26, rev 1.2 nets, 50 ohm at J1, gate bias on):**

| Case | Supply | DC current into 50 ohm | DC at J1 | Supply current |
|---|---|---|---|---|
| Before (C7 shorted) | 5 V | **99.2 mA** | 4.96 V | 193 mA |
| After (C7 4.7 nF fitted) | 5 V | **0 A** (2e-20) | 0 V | 94 mA (idle bias) |
| Before (C7 shorted) | 9 V | **178.8 mA** | 8.94 V | 273 mA |
| After (C7 4.7 nF fitted) | 9 V | **0 A** (4e-20) | 0 V | 94 mA |
| After, C7 = 10 nF | 5 V | 0 A | 0 V | 94 mA |

- **Filter effect of C7 (small-signal, 50/50, 10 nH lead):** insertion loss at 28.1246 MHz 0.151 dB (4.7 nF), 0.143 dB (10 nF), 0.136 dB (C7 shorted). H2 31.0 dB and H3 50.7 dB of attenuation are the same in all three cases. So 4.7 vs 10 nF changes nothing measurable.
- **Verification (committed files, scratch copy, KiCad 10.0.5):** ERC 15 `lib_symbol_issues` (baseline); DRC with schematic parity 0 errors, 0 unconnected, 0 parity, 10 `lib_footprint_mismatch` warnings (baseline). The nearest other-net copper to the C7 nets on F.Cu is 0.75 mm (netclass clearance 0.2 mm); none on B.Cu within 2 mm (ground pour clearance is checked by DRC).
- **Not measured on hardware.** Bench check: dummy load on J1, supply current should stay at the idle value with no RF.
- **Update (t606u):** C7 is now 100 nF X7R, KEMET C317C104K5R5TA. See section 11.

## 11. C7 value change, 4.7 nF C0G -> 100 nF X7R (Robert t606u, 2026-12-04)

Robert approved changing the DC block to 100 nF (his 2026-12-02 rule was 47-100 nF so 160 m and 80 m are not hurt). The footprint and all copper were left alone.

- **Part chosen:** KEMET C317C104K5R5TA, 100 nF +/-10%, 50 V, X7R, GoldMax 300, radial, lead spacing 5.08 mm +/-0.78 mm, lead 0.51 mm. Body L 3.81 mm MAX x T 2.54 mm MAX x H 5.08 mm MAX (KEMET GoldMax X7R datasheet / KEMET-generated sheet). DigiKey 399-9759-ND (seen, about 13,000). This is the same C317 family and 5.08 mm pitch as C2 (C317C103K5R5TA). Do not use the 2.54 mm C315C104K5R5TA (that is C13/C15/C9/C11).
- **Courtyard fit:** the C7 footprint is still C_Disc_D10.5mm_W5.0mm_P5.00mm. The 3.81 x 2.54 mm body sits well inside the 10.5 x 5.0 mm courtyard; lead spacing matches the 5.00 mm pads the same way the other C317 parts already on the board do. A C0G 100 nF in this C317 size is not a standard GoldMax offering, so the part is X7R, as Robert named.
- **SPICE (same filter netlist as before, 10 nH lead on C7, 50/50):**

| C7 | Insertion loss 1.8366 MHz (160 m) | 3.5686 MHz (80 m) | 28.1246 MHz (10 m) | DC into 50 ohm at 5 V |
|---|---|---|---|---|
| 4.7 nF | 0.200 dB | 0.098 dB | 0.151 dB | 0 A (earlier .op) |
| 100 nF | **0.012 dB** | **0.020 dB** | **0.136 dB** | **0 A** (5e-19) |

- **Verification vs 7f16df0 (scratch copy, KiCad 10.0.5):** ERC 15 lib_symbol_issues (baseline). DRC with schematic parity: 0 unconnected, 0 parity, 10 lib_footprint_mismatch (baseline). Five copper_edge_clearance errors on J1 (edge SMA, 0.381 mm vs 0.500 mm rule) are **identical on 7f16df0**; no copper was changed, and the J1/RV1 footprints were not edited. Netlist diff vs 7f16df0 (ignoring source path and date) shows only C7 value, MPN, Description and Sim.Params. RV1 and J1 footprint blocks in the .kicad_pcb are byte-identical to 7f16df0.
