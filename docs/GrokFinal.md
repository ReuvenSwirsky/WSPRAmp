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
| Seq. | Swap order to RF first, then PA_EN (`keyup_seq_sim`) | **KEEP PA_EN-first (Claude's proposal not adopted)** | Verified Claude's sim exactly: PA_EN-first key-up peak 1.37 A, rail dip to 4.56 V, gate overshoot 6.70 V; RF first +2 us: 0.131 A, 4.96 V, gate 2.37 V. The spike is real, but it lasts well under 1 ms, sits inside the IRL510's 5.6 A continuous / 20 A pulsed rating, and the USB rail stays above 4.5 V. PA_EN-first is the specified, documented sequence (bias settled before RF; never RF into an unbiased amp) and both were hardware-untested. Picked the documented order; RF-first is a one-line change (`PioDCOStart` before `gpio_put(PA_EN,1)` in `TxChannelStart`) if the bench shows the spike matters. | Manual Section 9 describes the order and the burst. |
| Park-low | GP6 parked low at stop | **KEEP** | Stop-side spike 1.453 A to 0.148 A (SPICE). | none (already in `2de68de`) |
| CW | CW keys the DCO with PA_EN held high, so every dot/dash gets the key-up burst (not simulated) | **KEEP as open item** | Same burst per element; harmless by the numbers above, but not simulated in CW timing. | Open items; manual Section 9 note |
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

Sequencing re-checked in the merged code: `TxChannelStart`: PA_EN high, `sleep_us(1500)`, `PioDCOStart`.
`TxChannelStop`: `PioDCOStop` (parks GP6 low), then PA_EN low. CW: PA_EN high + settle, keyed by
`PioDCOStart/Stop`, then stop and PA_EN low. Matches the specification.

UF2 (compile-check only, 0 warnings, not hardware-tested):
`D:\repos\pico-WSPR-tx-enhanced\build-grokbot\pico-wspr-tx-enhanced.uf2`, 234,496 bytes,
SHA-256 `107186DCA327A63F43985F8ED87F31007CE87FF405FFE6FD083DD85CB273AC15`.

## 3. Standard values and parts (all E12/E24, all buyable)

| Ref | Value | Series | Part (MPN) | Dielectric / rating | Lead pitch |
|---|---|---|---|---|---|
| C1 | 1 nF (220 pF if U3) | E12 | KEMET C317C102J1G5TA (C317C221J1G5TA) | C0G 100 V | 5.08 |
| C2 | 10 nF | E12 | KEMET **C317C103K5R5TA** (was C315, 2.54 mm: did not fit the 5 mm pads) | X7R 50 V | 5.08 |
| C3 | 33 pF | E12 | KEMET C317C330J1G5TA | C0G 100 V | 5.08 |
| C4, C6 | 120 pF | E12 | KEMET C317C121J1G5TA | C0G 100 V | 5.08 |
| C5 | 180 pF | E12 | KEMET C317C181J1G5TA | C0G 100 V | 5.08 |
| C7 | 4.7 nF | E12 | KEMET C322C472J5G5TA | C0G 50 V | 5.08 |
| C8 | 100 uF 25 V | E12 | Panasonic EEU-FR1E101 | Al, low ESR | 2.5 |
| C9, C11, C13, C15 | 100 nF | E12 | KEMET C315C104K5R5TA | X7R 50 V | 2.54 |
| C10, C12, C14 | 10 uF 25 V | E12 | KEMET C322C106K3R5TA | X7R 25 V | 5.08 |
| R1 | 100 k | E12 | Yageo CFR-25JB-52-100K | 1/4 W | 12.7 |
| R3 | 100 ohm | E12 | Yageo CFR-25JB-52-100R | 1/4 W | 12.7 |
| R4 | 2.2 k | E12 | Yageo CFR-25JB-52-2K2 | 1/4 W | 2.54 upright |
| RV1 | 10 k | E12 | 10 mm side-adjust, 5x5 mm triangle (e.g. Same Sky PTN10-C10HB20; Piher PT10LH05-103A2020-S) | - | 5.0 / 5.0 |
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
| C1-C7 | C_Disc_D10.5mm_W5.0mm_P5.00mm, drill 0.8 | C317/C322: 5.08 +/-0.78 mm, lead 0.51 mm; body 3.81 x 2.54 (C317), 5.08 x 3.18 (C322 4.7 nF) inside the 10.5 x 5 outline | **OK** (C2 OK only with the C317 part) |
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
| RV1 | Triangle P5.00 H5.00, drill 1.0 (**not changed**) | Same Sky PTN10-C10HB20: 5 x 5 mm triangle matches; maker hole 1.3 mm vs board 1.0 mm (leads about 1.0 mm); body 10.3 mm vs 7.4 mm courtyard | **OK geometry; 2 open items** (hole fit; clearance to R4 at 89.5, 84.3) |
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

- Firmware now `eef2000`; UF2 SHA-256 `107186DC...`; factory defaults listed (10 m, WSPR, hop ON, every slot).
- **Hop is ON by default**; how to turn it off (`FREQHOP OFF`, then `EXIT`).
- Every-slot default and `SLOTSKIP n`; U3 builders use `SLOTSKIP 1`-`4`; v14 migration resets SLOTSKIP to 0.
- PA_EN/RF order and the short key-up burst described.
- Supply: **regulated 5-9 V, measure under 10 V with nothing connected, never 12 V or more**.
- BOM: C2 = C317C103K5R5TA; RV1 wording with the PT10LH01 / PT10LH02 / PT6KH "do not fit" warning;
  J1 = CONSMA003.062, SparkFun PRT-14084 alternate; F1 footprint fixed.
- LP1/LS1: no turn count; Robert's winding guide is coming.
- Board picture updated to the final layout; open items refreshed.

## 7. Open items (for Robert)

1. **Prototype fit checks:** F1 on the new footprint; RV1 leads in the 1.0 mm holes and body clearance to R4; C10/C12/C14 next to the 100 nF parts.
2. **Winding guide** for LP1/LS1 (Robert).
3. **Bench test:** output power, supply current, harmonics (H2 is about -44 to -47 dBc in SPICE, close to -43 dBc).
4. **Key-up burst:** measure the 1.37 A / under 1 ms supply burst; switch to RF-first only if it causes trouble. CW per-element burst not simulated.
5. **Firmware on hardware:** PA_EN, park-low, hop, every-slot, watchdog reset detection.
6. GPS module still not named.

## 8. Not verified

- Nothing measured on hardware; all performance numbers are SPICE with generic FET models.
- Distributor stock changes daily; "stock?" lines in the manual need a re-check at order time.
- The RV1 and J1 parts were checked against drawings, not with a physical part in the board.
