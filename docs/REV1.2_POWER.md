# WSPRAmp rev 1.2 - power / bias rework (branch `rev-1.2-power`)

## Which FET fits where (verified against the PCB pad-to-net map)
Existing footprints kept unchanged (no crossed leads or bridges). Fit ONE of U3 / U6.
| Device | Position | Pins on the board | How to insert |
|---|---|---|---|
| BS170 (D-G-S) | U3 TO-92 | pad 1 = /FET_D, pad 2 = /FET_G, pad 3 = GND (source) | native orientation, flat side as drawn |
| 2N7002-class TO-92 (T2N7002AK, D-G-S per silk) | U3 | same | native; check the datasheet pinout of the exact part first |
| 2N7000 (S-G-D) | U3 | gate is the middle pin in both, so only D and S swap | turn the part 180 deg (flat side opposite); kink the middle lead toward the middle pad; nothing crossed |
| IRL510 / IRLZ44N / other logic-level TO-220 (G-D-S, tab = D) | U6 TO-220-3 vertical | pad 1 = /FET_G, pad 2 = /FET_D, pad 3 = GND (source) | native; tab is drain, so keep it insulated or isolated from other metal; clip-on heatsink at 9 V |
C1 must follow the FET: 220 pF with U3 (TO-92), 1 nF with U6 (TO-220). This is noted on the board silk ("C1 220p/U3  1n/U6") and in this document; no solder-pad option added (a part swap is simple). DRC is clean aside from baseline, no shorts.

### Gate bias range (changed R4, RV1 value)
Vb_max = 3.3 V x RV1 / (R4 + RV1) (wiper at the top; 3.3 V = PA_EN high). RV1 was unspecified in the BOM; now **RV1 = 10 k trimmer** and **R4 changed 6.8 k -> 2.2 k**, so Vb reaches 0 to ~2.7 V (was 0 to 1.96 V, which could not reach what the 2N7000 needs). PA_EN current 0.27 mA. Needs: 2N7002-class 1.5-1.9 V, IRL510 ~1.9 V, 2N7000 2.2-2.5 V. Not bench-verified; the wiper is loaded by R1 100 k so the real max is a few percent lower (about 2.6 V). Set Vb with the amp keyed and a current meter on the rail, starting at 0 V.

## 10 m FINAL parts (buildable, premade inductors) - supersedes the 10 m filter table below

| Ref | Value | Part (through-hole) | Notes |
|---|---|---|---|
| L2, L3 | **0.39 uH** | Bourns/JW Miller **8230-10-RC** (DigiKey M8164-ND; phenolic core, axial 3.05 x 7.62 mm, +/-10 %, Q >= 30 @ 25 MHz, SRF >= 380 MHz, DCR 0.30 ohm max, 640 mA) | Fits the existing L2/L3 footprint (2 mm pads, 0.8 mm drill, 15.24 mm pitch; 0.51 mm leads; bend leads away from the body). Phenolic is an air-like core so L holds at 28 MHz (the FT37-43 ferrite did not). RF current at 1 W into 50 ohm is 0.14 A rms, well under 640 mA. |
| C4, C6 | **120 pF** C0G/NP0 (E12) | Kemet C317 series radial C0G 100 V, e.g. C317C121J1G5TA | stock NOT checked |
| C5 | **180 pF** C0G/NP0 (E12) | Kemet C317C181J1G5TA | stock NOT checked |
| C7 | 100 nF X7R | radial X7R, C317 5.08 mm | DC block (t606u); 0.057 ohm at 28 MHz, 0.87 ohm at 1.84 MHz. KEMET C317C104K5R5TA |
| C2 | 10 nF | radial C0G or X7R (bypass only) | |
| C1 | 220 pF (U3) / 1 nF (U6) | C0G or X7R | |

Alternatives: 0.33 uH Bourns 78FR33K-RC (Q 40 @ 25 MHz, SRF 335 MHz, 1.11 A, Mouser 542-78FR33K-RC about 10.8 k in stock) with 120/220/120 pF: nominal -0.26 dB, H2 -31.9 dB, worst case (L +/-10 %, C +/-5 %) -0.47 dB / H2 -29.3 dB. 0.47 uH (TDK B78108E1471M009) with 100/150/100 pF: -0.63 dB, H2 -30.7 dB, but its Q and SRF were not looked up. Fastron MICC-R33K-01 has 0 stock at Mouser (4000 MOQ). Fallback: 11 turns on T37-6 (0.363 uH).

Response (50 ohm ladder, inductor Q = 40; 0 dB = matched maximum), 0.39 uH with 120/180/120 pF: loss at 28.1246 MHz -0.68 dB, H2 (56.2 MHz) -31.3 dB, H3 -50.9 dB. Worst case over L +/-10 % and C +/-5 %: loss -0.74 dB, H2 -27.3 dB, H3 -47.4 dB. The -3 dB corner is 34.0 MHz nominal and 31.6 to 36.9 MHz over tolerance, so 28.1 MHz stays in the passband. The old design had its -3 dB point AT 27.8 MHz; the real FT37-43 coil (about 0.30 uH, not 0.46) moved it to about 36 MHz, which is why Robert's v1.1 peaked high. Neighbours (nominal loss / H2 / worst-case H2): 100/180/100 -0.52 / -28.5 / -24.6; 120/220/120 -0.85 / -33.6 / -29.7 (worst loss -1.96 dB); 150/220/150 -0.83 / -37.3 / -33.4 (worst loss -2.1 dB).

SPICE at 28.1246 MHz, 0.39 uH / 120 / 180 filter, inductor Rser 2.3 ohm (Q30 worst case). Scripts `sim/final3.py`, results `sim/results/final10m_390nH.json`, `final3.log`. 30 ohm = ideal drive, 100 ohm = realistic.
| FET | rail | Vb | 30R Pout | Pd | Isup (idle) | Vds pk | H2 | 100R Pout / H2 |
|---|---|---|---|---|---|---|---|---|
| U3 Toshiba-class | 5 V | 1.9 | 137 mW | 0.42 W | 102 mA (5) | 6.9 V | -43.2 | 66 mW / -41.1 |
| U3 Toshiba-class | 9 V | 1.9 | 198 mW | 1.04 W (too hot) | 124 mA | 11.3 V | -43.8 | 99 mW / -41.4 |
| U3 as 2N7000 (generic model) | 5 V | 1.9 | 109 mW | 0.44 W | 100 mA (0) | 6.7 V | -50 | 58 mW / -42.8 |
| U3 2N7000 | 5 V | 2.2 | 214 mW | 0.58 W | 145 mA (2) | 7.4 V | -54 | 116 mW / -45.4 |
| U3 2N7000 | 5 V | 2.5 | 364 mW | 0.68 W | 199 mA (34) | 8.1 V | -57 | 197 mW / -48.7 |
| U3 2N7000 | 7 V | 2.2 | 256 mW | 0.94 W | 155 mA (2) | 9.6 V | -52 | 150 mW / -44.1 |
| U3 2N7000 | 9 V | 2.2 | 263 mW | 1.30 W | 156 mA (2) | 11.6 V | -52 | 163 mW / -43.5 |
| U6 IRL510-class | 5 V | 1.9 | 530 mW | 0.64 W | 234 mA (92) | 8.6 V | -47.0 | 107 mW / -47.5 |
| U6 | 9 V | 1.9 | 837 mW | 1.72 W (heatsink) | 275 mA (92) | 13.5 V | -44.0 | 121 mW / -46.1 |
Notes: the generic 2N7000 model has a higher threshold (2.1 V), so it needs Vb 2.2-2.5 V and then gives more power and lower H2 than the Toshiba-class part; at the same Vb it gives about 40 % of the power. A TO-92 2N7000 (about 0.35-0.4 W) is limited to roughly 5 V and about 200 mW. It is S-G-D, so rotate it 180 deg compared with a D-G-S part (board silk note). Vb up to 2.5 V must be reachable from the PA_EN divider (R4/RV1); not re-checked. Q30 inductors cost about 20 % of Pout versus the earlier low-loss run. 2N7000 and IRL510 models are generic guesses, not vendor models.

## 10 m ONLY revision (28.1246 MHz, Technician) - supersedes all 160-20 m content below

Board is now 10 m WSPR only (dial 28.1246 MHz, signal ~28.1246-28.1260 MHz). Everything below that discusses 160/80/40/30/20 m is historical.
Silk title now reads "RP2350-Zero / Pico 2 Zero 2350 / 10 m WSPR" (no frequency printed on the board: the firmware defaults to frequency-hop mode; 28.1246 MHz is only the band's WSPR dial frequency).

### Output filter (L2, C4, C5, C6, L3): 5th-order 0.1 dB Chebyshev, ~30 MHz ripple edge
| Ref | Old | New | Notes |
|---|---|---|---|
| C4, C6 | 70.26 pF | **120 pF** (C0G/NP0, E24) | |
| C5 | 227.36 pF | **200 pF** (C0G/NP0, E24) | 220 pF also works (about 1 dB worse H2) |
| L2, L3 | 0.46 uH on FT37-43 | **0.36 uH on T37-6 (red powdered iron), 11 turns** (AL ~3.0 nH/N^2 -> ~0.363 uH) | Same upright toroid footprint (same 9.5 mm OD). FT37-43 (ferrite 43) is the wrong material at 28 MHz (lossy, falling mu); 0.46 uH on it is also ~1 turn which cannot be trimmed. Wind 11 t, spread to tune. |
| C7 (DC block) | 100 nF | **100 nF X7R** (was 4.7 nF C0G until t606u, 2026-12-04) | Robert: 47-100 nF so 160 m / 80 m are not hurt. SPICE IL: 0.012 dB @ 1.84 MHz, 0.020 dB @ 3.57 MHz, 0.136 dB @ 28.12 MHz. Part: KEMET C317C104K5R5TA. |
| C2 | 100 nF | **10 nF** | Rail bypass at the drain choke; ripple 0.24 V p-p vs 1.7 V p-p with 1 nF. 100 nF disc/leaded parts are self-resonant well below 28 MHz. C14/C15 (100 nF) stay as low-frequency bypass. |
| C1 | 220 pF | unchanged for U3 (1 nF in SPICE for U6) | |
| LP1/LS1 | | unchanged | ratio not re-optimised (see unverified) |

AC response, 50 ohm in / 50 ohm out, C7 4.7 nF, ideal parts (inductor Rser 0.03 ohm):
| Filter | 28.12 MHz | H2 56.25 | H3 84.37 | H4 112.5 | H5 140.6 |
|---|---|---|---|---|---|
| OLD (Butterworth, -3 dB at 27.8 MHz) | **-3.14 dB** | -30.1 | -47.6 | -60.0 | -69.8 |
| Butterworth 38 MHz (51p/0.33u/160p) | -0.14 | -15.6 | -33.0 | -45.5 | -55.2 |
| Chebyshev 33 MHz (110p/0.33u/180p) | -0.17 | -25.5 | -45.8 | -59.2 | -69.3 |
| **Chebyshev 30 MHz (120p/0.36u/200p) CHOSEN** | **-0.05** | **-30.3** | **-50.1** | -63.3 | -73.3 |

Harmonics at the SMA in the full amplifier SPICE are dominated by H2 (H3-H5 are all below -65 dBc).
The old filter in the amp sim at 5 V gave only 69 mW (U3) because of its 3 dB loss; the new one gives about 2.5x more at the same bias.

### SPICE, 28.1246 MHz, new filter, GPIO square 3.3 V p-p (netlists `sim/cases/*.cir` regenerated by `sim/final.py`; raw `sim/results/final10m.json`, `final.log`, `tune.log`, `tune10m.json`)
Models: U3 = generic 2N7002/T2N7002AK-class LEVEL=1 model; U6 = generic IRL510-class VDMOS (Vto 1.5, Kp 1.2, Cgs 210p etc., NOT a vendor model). Ideal 30 ohm GPIO driver = optimistic; 100 ohm driver = realistic (Pico pad ~12 mA drive spec; the 30 ohm case needs 30 mA / 84 mA peak which a pin cannot supply).
Pd = FET dissipation; Isup = average supply current from the amp rail; Idle = Isup with no drive; Vds peak; H2..H5 in dBc at SMA.

**Chosen Vb per rail (gate bias, set with RV1 via PA_EN divider) and results (ideal 30 ohm drive / realistic 100 ohm drive at the same Vb):**

| FET | Rail | Vb | Pout 30R / 100R | Pd 30R / 100R | Isup 30R / 100R | Idle | Vds pk 30R | H2 / H3 / H4 / H5 (30R) |
|---|---|---|---|---|---|---|---|---|
| U3 | 5 V | 1.9 | 171 / 83 mW | 0.41 / 0.30 W | 102 / 68 mA | 5 mA | 7.0 V | -43.0 / -75 / -78 / -84 |
| U3 | 7 V | 1.3 | 27 / 9 mW | 0.28 / 0.15 W | 38 / 20 mA | 0 | 7.8 V | -40.8 / -68 / -78 / -80 |
| U3 | 9 V | 1.0 | 7 / 1 mW | 0.18 / 0.08 W | 18 / 8 mA | 0 | 9.4 V | -39.7 / -64 / -73 / -76 |
| U6 | 5 V | 1.9 | 668 / 133 mW | 0.59 / 0.52 W | 233 / 126 mA | 92 mA | 8.8 V | -47.1 / -72 / -92 / -98 |
| U6 | 7 V | 1.9 | 918 / 146 mW | 1.08 / 0.78 W | 262 / 127 mA | 92 mA | 11.6 V | -45.2 / -68 / -76 / -76 |
| U6 | 9 V | 1.9 | 1059 / 151 mW | 1.64 / 1.04 W | 275 / 128 mA | 92 mA | 13.9 V | -43.9 / -75 / -78 / -84 |

Rules used: U3 Pd <= ~0.4 W (TO-92 limit, so U3 is only useful at 5 V; at 7/9 V the Vb that keeps it cool gives mW-level output), U6 Pd <= ~1.2 W bare TO-220 (1.64 W at 9 V wants a small clip-on heatsink), H2 <= -43 dBc where achievable.
Vds peaks: U3 max 12.7 V (9 V rail, Vb 2.2) vs 60 V rating for 2N7002; U6 max 15 V vs 100 V for IRL510-class. Bias is a fixed DC voltage from PA_EN, not tied to the rail, so idle current does not track the supply; but Vb 1.9 on U6 idles at 92 mA (0.46 W at 5 V, 0.83 W at 9 V), so keep PA_EN low except when keyed.
Realistic 100 ohm drive costs 4-7x the power; U6 at 5 V gives ~130 mW (about +21 dBm), U3 at 5 V ~80 mW. Raising Vb recovers some (U6 5 V Vb 2.2, 100 ohm: 256 mW, Pd 1.23 W, idle 276 mA - not recommended).
**Harmonics are marginal:** best H2 at the SMA is -43 to -47 dBc (U6) and -41 to -43 dBc (U3). FCC 97.307 wants -43 dBc, so U3 does NOT meet it with margin at the Pout-optimised bias, U6 passes at Vb >= 1.9. A 22 pF capacitor across L2 (and L3) would add a 56 MHz notch (1/(2*pi*sqrt(0.36uH*22pF)) = 56.5 MHz) and buy roughly 10+ dB more H2 rejection - NOT simulated or placed (needs two pads on the L2/L3 pins, e.g. piggy-backed C0G disc). Measure with a spectrum analyser before transmitting.

### F1 polyfuse
Supply current in mode (b)/(c): U6 up to 0.28 A average at Vb 1.9 plus 0.1 A for Pico/GPS (and more at 9 V Vb 2.2: 0.43 A). A 0.5 A-hold part is at its warm derated limit. **F1 changed to Bourns MF-R090 (0.9 A hold / 1.8 A trip, 60 V radial, 5.1 mm lead pitch)**. Same footprint (Fuse_Bourns_MF-RHT050 uses 5.1 mm pitch; both radial through-hole) - value/MPN change only. Body width of R090 vs the courtyard was NOT checked against the datasheet; DRC clean. Keep MF-R050 if only U3 is fitted.

### Files changed in this revision
Schematic + PCB values (C2, C4, C5, C6, C7, L2, L3, F1), title silk; `sim/wspr_sim.py` defaults (10 m, new filter), `sim/tune.py`, `sim/final.py`, `sim/results/*10m*`. The generator scripts on the box (`make_sch.py`/`rev12_pcb.py`) were not regenerated; these values were edited directly in the .kicad_sch/.kicad_pcb text. DRC: only the baseline lib_footprint_mismatch x10 (+7 schematic-parity field notes, none new from this change); ERC identical to previous commit (19 pin_not_connected, 2 unconnected_wire_endpoint, 15 lib_symbol_issues).

Board: RP2350-Zero ("Pico 2 Zero 2350") + 3.3 V GPIO-driven 2N7002-class stage + 5-pole LPF.
Outline unchanged: 101.05 x 64.05 mm (before and after, incl. edge line width). Footprints 23 -> 41.
Everything here was generated by `tools/rev12_pcb.py` (+ `tools/rev12_parts.json`) from the v1.1 PCB and edited in the schematic;
checks are in `sim/` (DRC/ERC JSON, SPICE harness, results, plots). Nothing has been built or measured on hardware.

## Power modes (silkscreened on the back of the board too)

| Mode | JP1 (amp supply) | JP2 (Pico from ext. reg.) | J3 (EXT PWR) | Result |
|---|---|---|---|---|
| a) everything from USB | 2-3 (USB) | open | nothing | Amp rail VAMP = +5V = Pico 5 V pad (VBUS). GPS on Pico 3V3. |
| b) Pico + GPS from USB, amp external | 1-2 (AMP/EXT) | open | 5-9 V on J3 (+ on pin 1) | Pico stays on USB (programming friendly); amp rail = ext. supply after F1/D1. |
| c) all external, 8-9 V | 1-2 (AMP/EXT) | closed | 8-9 V on J3 | OKI-78SR-5 makes 5 V -> D2 -> +5V (Pico 5 V pad); GPS on Pico 3V3. **Unplug USB.** |

JP1 pins: 1 = VIN (ext), 2 = VAMP (to L1), 3 = +5V. JP2: 1 = 5V_EXT (D2 cathode), 2 = +5V.
No diode in the Pico's 5 V pin: D2 only blocks the regulator output; USB VBUS is not diode-dropped.

## Input protection chain
J3 -> F1 (Bourns MF-R090 polyfuse, 0.9 A hold) -> D1 (1N5819, reverse-polarity) -> VIN, with D3 (P6KE12A TVS, 10.2 V standoff, 11.4-12.6 V breakdown, 16.7 V clamp) and C8 100 uF / C9 100 nF on VIN.
(Superseded: F1 is now MF-R090, 0.9 A hold.) The earlier 0.5 A part derated to ~0.41 A at 40 C against a worst simulated supply draw of ~0.3 A (TO-92 FET) / 0.55 A (TO-220 at 9 V), which is why it was upsized, see the U6 section.

## PA bias (idle current no longer tracks the rail)
PA_EN (GP15, 3.3 V) -> R4 2.2 k -> RV1 10 k (top) ; RV1 wiper -> R1 -> gate of U3/U6. Vb_max = 3.3 x RV1/(R4 + RV1) (about 2.7 V; 1.96 V was the old 6.8 k value), **independent of the amp rail**.
PA_EN low / floating -> gate pulled to ground through R4 + RV1: amp off during reset and programming. Firmware must drive GP15 low as an output at boot and high only to transmit.
v1.1 had RV1 fed from the amp rail: SPICE idle current was 1.0 mA @ 5 V but **284 mA @ 9 V and 1.2 A @ 12 V** at the same pot setting. v1.2: 0.5 / 0.9 / 1.2 mA at the same wiper voltage.

## Changes (refdes / value / nets / part)
| Ref | Value | Nets | Part / source |
|---|---|---|---|
| J3 | EXT PWR 5-9V, 1x02 2.54 mm | 1 VEXT, 2 GND | generic header |
| F1 | MF-R090 (was MF-R050) | VEXT / VFUSE | Bourns MF-R090, DigiKey MF-R090-ND (stock not re-checked) |
| D1 | 1N5819 | A VFUSE, K VIN | onsemi 1N5819G (DigiKey 1N5819GOS-ND, 34k) or Diodes 1N5819-T (1N5819DICT-ND, 23.6k) |
| D3 | P6KE12A (was P6KE18A) | K VIN, A GND | Littelfuse P6KE12A, 600 W DO-15, 10.2 V standoff / 11.4-12.6 V breakdown / 16.7 V clamp at 36.5 A (datasheet, 2026-12-04). For a 5-9 V supply only. **Never use 12 V or more** — D3 will conduct until F1 trips. Stock not re-checked. |
| C8 | 100 uF 25 V | VIN / GND | Panasonic EEU-FR1E101, DigiKey P14413-ND ($0.48, 19.5k) |
| C9 | 100 nF 50 V X7R radial, 2.54 mm pitch | VIN / GND | KEMET C315C104K5R5TA |
| U5 | OKI-78SR-5/1.5-W36-C | 1 VIN, 2 GND, 3 +5V_REG | Murata, DigiKey 811-2196-5-ND (~$6); alternates Traco TSR 1-2450 (1951-2747-ND), Recom R-78E5.0-0.5, R-78B5.0-1.0 (Mouser 919-R-78B5.0-1.0, $10.44) |
| C10, C11 | 10 uF 25 V X7R radial 5.08 mm, 100 nF 50 V X7R radial 2.54 mm | +5V_REG / GND | KEMET C322C106K3R5TA, C315C104K5R5TA |
| D2 | 1N5819 | A +5V_REG, K 5V_EXT | as D1 |
| JP2 | 1x02 + shunt | 1 5V_EXT, 2 +5V | |
| JP1 | 1x03 + shunt | 1 VIN, 2 VAMP, 3 +5V | |
| C12, C13 | 10 uF 25 V X7R radial 5.08 mm, 100 nF 50 V X7R radial 2.54 mm | +5V / GND | Pico +5V filter; C322C106K3R5TA, C315C104K5R5TA |
| C14, C15 | 10 uF 25 V X7R radial 5.08 mm, 100 nF 50 V X7R radial 2.54 mm | VAMP / GND | amp rail bypass; C322C106K3R5TA, C315C104K5R5TA |
| R4 | 2.2 k (was 6.8 k) | 1 PA_EN, 2 BIAS_TOP | 1/4 W axial |
| C7 | 100 nF X7R (t606u; earlier committed value was 4.7 nF C0G) | LS1 -> filter | DC block; KEMET C317C104K5R5TA, 5.08 mm, same family as C2 |
| C2 | 10 nF (final; an earlier row said 100 nF for 160 m) | amp rail RF bypass | 10 m only: 10 nF gives 0.24 V p-p rail ripple in SPICE; Kemet C315C103K5R5TA |
| RZ1 | value RP2350-Zero | | silk: "RP2350-Zero / Pico 2 Zero 2350" |
| U6 | IRL510 (option) | 1 G -> FET_G, 2 D -> FET_D, 3 S -> GND | Vishay IRL510PBF, TO-220AB, DigiKey IRL510PBF-ND ($2.65, 3,679 in stock); alternates IRLZ44N (symbol used), IRLB8721 |
| L1 | unchanged (Fastron MECC 1 uH, 1.8 A DC rated, DCR 0.13 ohm) | VAMP -> autotransformer | |
Nets renamed/added: VAMP, VIN, VEXT, VFUSE, 5V_EXT, +5V_REG, PA_EN, BIAS_TOP. +5V is no longer tied to L1.

## C7 DC block (100 nF X7R as of t606u; earlier text used 4.7 nF C0G)
Xc of 100 nF: 0.87 ohm @ 1.84 MHz (160 m), 0.45 ohm @ 3.57 MHz, 0.23 ohm @ 7.04 MHz, 0.11 ohm @ 14.1 MHz. Against a 50 ohm load: -0.01 dB at every band (SPICE .ac, `sim/plots/filter_c7.png`);
10 nF would cost 0.04 dB @ 160 m and 0.4 dB @ 0.6 MHz. 100 nF at 1 W / 50 ohm: ~0.14 A rms, ~0.12 V across the cap - trivial. No measurable effect on the filter.

## GPS 3.3 V
J2: pin 1 = Zero 3V3 pad (RZ1.21), 2 GND, 3 = GP1 (UART0 RX), 5 = GP2, 4 not connected.
The Zero's 3V3 pad is the output of its onboard 3.3 V LDO (800 mA class), fed from the 5 V/VBUS rail, so it is present in all three modes (in mode c via D2, minus the diode drop, still above LDO dropout).
Sufficient for a NEO-6M/7M/8M-class module (~25-70 mA) with the Pico's own ~50 mA. **Not verified:** the actual GPS module (not named in the repo), 5V-only breakout boards, active antennas (bias drawn through the module).

## SPICE (LTspice batch, Toshiba T2N7002AK model; sim/ has netlists, logs, JSON, plots)
Drive: 3.3 V square through C1 (220 pF), R1, Vb on gate; 50 ohm load; Pd limit used = 0.40 W (TO-92 2N7000 class; BS170 ~0.8 W unverified).
Peak Vds is about 1.6-2x the rail: 21 V max at 12 V rail vs 60 V (2N7002) - fine. Id peak 0.1-0.7 A.

Vb chosen to keep U3 <= 0.40 W on all bands (RV1 wiper voltage):
| Rail | Vb | 160 m | 80 m | 40 m | 30 m | 20 m (Pout mW) | idle |
|---|---|---|---|---|---|---|---|
| 5 V | 1.52 V | 128 | 135 | 125 | 119 | 98 | 0.3 mA |
| 9 V | 1.01 V | 25 | 26 | 25 | 23 | 20 | 0.0 mA |
| 12 V | 0.85 V | 13 | 14 | 13 | 12 | 10 | 0.0 mA |
Supply current at those points: 5 V: 78-104 mA; 9 V: 32-46 mA; 12 V: 23-33 mA.

At Vb = 2.0 V (not allowed by the FET): 5 V 310-500 mW @ 0.45-0.55 W; 9 V 560-800 mW @ 1.3-1.6 W; 12 V 685-970 mW @ 2.0-2.5 W; idle 10.8 / 17.2 / 22.1 mA; supply 150-280 mA.
**Conclusion: with the TO-92 U3, a higher rail does not give more output power - U3 dissipation, not the rail, is the limit (numbers above are for 5/9/12 V; the supply range is now 5-9 V).** The rev 1.2 board therefore also takes a TO-220 FET (U6, below).
Generic 2N7000 (Vth 2.1 V) cross-check gives about 40% of the Toshiba model's power at Vb = 1.4-1.5 V / 5 V (73% at Vb = 2.0 V) and almost nothing at the 9-12 V Pd-limited Vb: RV1 must be trimmed per device.

Harmonics (as built): the filter is a 5-pole Butterworth with -3 dB at 27.8 MHz, so it does nothing for 160-20 m harmonics (20 m: H2 only -3.3 dB, H3 -17.8 dB).
20 m at 5 V/Vb=1.52: H2 -8 dBc, H3 -29 dBc; 160 m: H2 -22, H3 -9; 80 m H2 -20 H3 -10. Far from the usual -43 dBc spec. Per-band LPF (fc = 1.3 x f0) simulated in `sim/results/alt_filters.json`: H2 -26 to -34 dBc, H3 -39 to -53 dBc, 0.3 dB loss.

## ERC / DRC
DRC (kicad-cli, schematic parity on): 0 unconnected, 0 shorts, 0 clearance, 0 courtyard, 0 silk warnings; 10 `lib_footprint_mismatch` which exist on main too. Parity: 7 pre-existing items on main (J1/J2 description, Sim.Device on L2, L3, LP1, LS1, RV1).
ERC: 19 `pin_not_connected` (unused RZ1 GPIOs, J2 pin 4, two hierarchical labels) + 2 wire endpoints + 15 lib_symbol_issues - all pre-existing; main has these plus 3 `power_pin_not_driven` and the GP15 pin that rev 1.2 fixes.

## Not verified
Hardware behaviour; regulator operating point in SPICE; model fidelity of the Toshiba encrypted model above ~0.5 A; U3 true part/ratings (BOM shows TO-92 `T2N7002AK`, no MPN); physical/3D fit of the new parts (only DRC courtyards + renders);
core flux of the FT37-43 autotransformer; USB+external simultaneously (mode c needs USB unplugged); GPS module current; RP2350 errata E9 (drive GP15 low as output, do not rely on pulls);
`pcbway_production/` files are stale for rev 1.2 and must be regenerated.

## Supply range 5-9 V and the 5 V regulator (mode c)
External supply is 5 to 9 V. Protection re-scoped: TVS D3 = P6KE12A (standoff 10.2 V > 9.9 V worst case; breakdown 11.4-12.6 V, clamps at 16.7 V), C8 100 uF/25 V and C14 10 uF/25 V stay (>= 25 V vs 16.7 V clamp), C10/C12 are now 25 V through-hole parts (5 V rail; a 16 V radial ceramic is not a stock item).
**Mode b** works over the whole 5-9 V range (VAMP = Vext minus F1/D1 drops, ~0.5-0.7 V; the amp simply sees 4.5-8.5 V).
**Mode c needs about 8 V or more at J3**: the OKI-78SR-5 needs Vin >= 7 V for a regulated 5 V, plus ~0.4 V (D1) and ~0.1-0.2 V (F1) drop = 7.6 V; use 8-9 V. At 5 V external the regulator cannot make 5 V (it passes ~VIN-1.x V): do not use mode c below 8 V; use mode b (Pico on USB) instead.

## U3 / U6 footprints (no board growth)
U3 (TO-92, existing) and U6 (TO-220-3 vertical, new, above U3 at x 66-71 mm, y 41 mm, tab up, free space above for a clip-on heatsink) are two alternate footprints on the same nets /FET_G (gate, via R1/C1), /FET_D (drain, to LP1) and GND. **Fit only ONE of them.** The unpopulated footprint only adds a short copper stub (gate ~12 mm, drain ~10 mm).
Pin orders:
- U3 TO-92 footprint pads 1-3 = D, G, S (BS170 order). A 2N7000 (S, G, D) goes in turned 180 degrees. Silkscreened on the back.
- U6 TO-220-3 pins 1-3 = G, D, S, tab = drain (IRL510PBF, IRLZ44N, IRLB8721 all G-D-S). The tab is at drain RF potential: use an insulated heatsink mount.
No jumpers are needed because each footprint has its own correct pad-to-net mapping.
Gate coupling C1 is **1 nF** for the recommended U6 (IRL510) build, or **220 pF if U3 (BS170)** is fitted instead. The schematic value is written `1nF (220pF if U3)`. (SPICE: 220 pF with the IRL510 gives only 0.3-0.7 W; 1 nF is the knee.)
Verified: DRC clean with U6 on the board, 0 unconnected.

## SPICE, TO-220 option (U6), 5 / 7 / 9 V rails
Model: generic LTspice VDMOS IRL510-class fit (Vto 1.5 V, Kp 1.2, Rd 0.25, Rs 0.08, Cgs 210 pF, Cgd 12-45 pF, Cjo 80 pF) matched to the IRL510 datasheet figures Ciss 250 pF / Coss 80 pF / Crss 15 pF / Vth <= 2 V / Rds(on) 0.54 ohm @ 5 V. **It is not the Vishay model**; Id at high Vgs and the switching behaviour are estimates.
Drive: 3.3 V square via 30 ohm (ideal GPIO), C1 = 1 nF, Vb = 1.6 V (RV1 wiper) on every rail; C2 = 100 nF. `sim/results/big_sweep.json` (Vb 0.8-2.2 V, 160-20 m), `big_c1.json`, `big_rdrv.json`.
| Rail | Pout 160/80/40/30/20 m (W) | U6 Pd (W) | Isup | Vds peak | idle (Vb 1.6) |
|---|---|---|---|---|---|
| 5 V | 1.40 / 1.24 / 0.98 / 0.97 / 0.56 | 0.26-0.49 | 0.20-0.34 A | 12-16 V | 5.9 mA |
| 7 V | 2.61 / 2.29 / 1.76 / 1.57 / 0.93 | 0.58-0.86 | 0.25-0.46 A | 16-22 V | 5.9 mA |
| 9 V | 3.66 / 3.22 / 2.34 / 1.89 / 1.25 | 1.15-1.35 | 0.29-0.55 A | 19-26 V | ~6 mA |
Vb = 1.6 V keeps U6 at or below 1.4 W on all bands and rails (no heatsink at 5-7 V, a small clip-on heatsink at 9 V). Vb of 2.0-2.2 V raises idle to 140-280 mA (rail dependent) and is not recommended. Vds peak < 28 V (IRL510: 100 V).
Harmonics are unchanged by the FET: H2/H3 at 20 m -5/-25 dBc, 80 m -18/-10 dBc (the existing filter does not filter the 160-20 m harmonics, see above).
**GPIO drive caveat:** the model assumes an ideal 30 ohm driver (peak gate-drive current 60-90 mA). A real RP2350 pad (<= 12 mA drive setting) is closer to 100 ohm: with 100 ohm the 20 m output drops to 0.18-0.23 W (160/80 m stay 1.0-3.0 W). Not hardware verified.
**F1 is too small for this:** the 9 V case draws up to 0.55 A (160 m); F1 (MF-R050) holds 0.5 A (0.41 A at 40 C). For U6 at 7-9 V fit an MF-R090/R110-class polyfuse (a different footprint) or limit Pout with Vb; D1/D2 1N5819 (1 A avg) is fine up to ~0.7 A.

## GPS connector J2
J2 (unchanged footprint 1x05) is wired VCC, GND, TX, RX, PPS as on the generic NEO-6M modules: pin 1 = Zero 3V3 pad (RZ1.21) = VCC, 2 = GND, 3 = module TX -> GP1 (UART0 RX), 4 = module RX (not connected; GP0 / UART0 TX is free if you want to configure the module), 5 = PPS -> GP2. Silkscreen above the header: VCC GND TX RX PPS.
Generic NEO-6M breakouts usually have an onboard 3.3 V LDO and accept 3.3-5 V on VCC, so 3.3 V is fine; some bare modules and some 5 V-only boards are not - check the board's marking. Level: the GPS TX is 3.3 V, the RP2350 is not 5 V tolerant, so never feed a 5 V-logic module.

## Firmware: what drives GP15 (PA_EN)
Searched read-only: D:\repos\pico-WSPR-tx-enhanced (branch `grokbot`, clean, HEAD 8cf293b) and D:\repos\pico-wspr-n2gf-10m (no .git), plus D:\repos\pico_tx, learnpico (MicroPython blink demos). **No firmware touches GP15.** The only mentions are pinout docs (`docs/n2gf/BRINGUP_RP2350_ZERO.md:21`).
Pins used (pico-WSPR-tx-enhanced): RF out = GP6 via PIO DCO (`defines.h:109 RFOUT_PIN 6`, `pico-hf-oscillator/piodco/piodco.c:118-125` gpio_init + pio_gpio_init), GPS UART0 TX GP0 / RX GP1 (`pico-hf-oscillator/gpstime/GPStime.c:79-80`), PPS GP2 (`defines.h:108`, `GPStime.c:92-93`), button GP21 (`main.c:191-192`), LED GP25 (`init.c:109-110`). There is no PA/PTT enable pin at all.
Keying: the oscillator is started/stopped by `TxChannelStart()` (`TxChannel/TxChannel.c:150-153`, `PioDCOStart`) and `TxChannelStop()` (`TxChannel.c:167-169`, `PioDCOStop`), called from `WSPRbeacon/WSPRbeacon.c:149`; the CW beacon does the same in `cw_beacon.c:104,109`.
Status: DONE in firmware (commit a274d88 on branch `wspramp-pa-en`); merged together with the hop-ON default (2b81b1e) into the branch `grokbot` (merge bcfe5fc; later merged with origin/grokbot as 97d1664 and fixed in eef2000, see GrokFinal.md; to be merged into main after testing). A UF2 from `grokbot` is at `D:\repos\pico-WSPR-tx-enhanced\build-grokbot\pico-wspr-tx-enhanced.uf2` (compile-checked only, not tested on hardware; works on the old +5 V-bias board because GP15 is unconnected there). Original request: (1) in `init.c` next to the LED init (line 109): `gpio_init(15); gpio_set_dir(15, GPIO_OUT); gpio_put(15, 0);` - drive it low as an output at boot, do not leave it floating or rely on pulls (RP2350 erratum E9: an input with a weak pull-down can sit near 2 V; the external 16.8 k bias divider is far weaker than the 8.2 k limit). (2) in `TxChannelStart()` set GP15 high (and wait ~1-2 ms for the gate bias to settle) *before* `PioDCOStart`; in `TxChannelStop()` call `PioDCOStop` then set GP15 low; same in `cw_beacon.c` around lines 104/109 and on any assert/fault path. With GP15 low the bias gate is at 0 V and the amp is off during reset (pin is Hi-Z, the divider pulls to ground) and programming.

## Additional unverified items (rev 1.2b: U6 / 5-9 V)
- The IRL510-class SPICE model is a generic fit, not the Vishay model; GPIO drive is modelled as 30 ohm (ideal) - real pads are weaker, see the 100 ohm case.
- The TO-220 footprint's heatsink/mechanical room (vertical, tab up, nothing within ~25 mm above U6) was checked only in the 3D render and DRC courtyards.
- P6KE12A stock/price not looked up; F1 is undersized for U6 at 7-9 V (decision below); C7 is now KEMET C317C104K5R5TA (DK 399-9759-ND, seen).
- Firmware on `pico-WSPR-tx-enhanced` branch `grokbot` (now at `eef2000`, see GrokFinal.md) drives GP15 as PA_EN and parks GP6 low in `PioDCOStop` (commit `2de68de`). Compile-checked only, not flashed or hardware-tested.
- The GPS module is a generic NEO-6M-type breakout: its VCC range and onboard regulator were not verified.

## Through-hole capacitors (all SMD capacitors replaced)
Rev 1.2 had seven chip capacitors (C9-C15). They are now all through-hole, so the whole board is hand-solderable. Nothing else changed (schematic nets identical; only the footprint of C9-C15 and the rating of C10/C12, 16 V -> 25 V).

| Ref | Value | Rail | Footprint | MPN | DigiKey |
|---|---|---|---|---|---|
| C9, C11, C13, C15 | 100 nF 50 V X7R | VIN, +5V_REG, Pico +5V, VAMP | C_Disc_D3.8mm_W2.6mm_P2.50mm (2.54 mm pitch) | KEMET C315C104K5R5TA (3.8 x 2.5 mm body) | 399-C315C104K5R5TA-ND (in stock when checked; Mouser 80-C315C104K5R5TA showed 0 stock) |
| C10, C12, C14 | 10 uF 25 V X7R | +5V_REG, Pico +5V, VAMP | C_Disc_D5.1mm_W3.2mm_P5.00mm (5.08 mm pitch) | KEMET C322C106K3R5TA (5.08 x 4.07 x 6.6 mm body) | 399-13968-ND (in stock when checked) |

Layout: pad 1 of each cap stayed where the old chip pad was, so the existing copper still lands on it; pad 2 (GND) sits on the ground pours. C13 moved down 0.6 mm, C14 and C15 moved to the left of the VAMP trunk (the C14/C15 spurs and one +5V spur were re-run); nothing else was rerouted. Board outline unchanged. DRC (with schematic parity) = identical to the previous baseline (10 `lib_footprint_mismatch` items, nothing else); ERC unchanged (19 / 2 / 15). Generator: `docs/thc_caps/thc_caps_pcb.py`.

Notes: the 3D bodies were not checked; the C322 body is 4.07 mm thick against a 3.2 mm footprint outline (it fits inside the courtyard clearance next to it, but check when the board is built). X7R 10 uF loses about 20-30 % of its capacitance at 5 V bias; fine for bypass. The 100 nF X7R radial parts are low-frequency bypass only; the RF bypass is C2.

## Follow-up (2026-12-04)

Board files on `rev-1.2-power` (cleanup commit `528db03`): U3 = BS170, C1 = `1nF (220pF if U3)`,
C3 = 33 pF, net `RF_DRV`, title block filled (rev 1.2, no callsign), silk reads
**"10 m WSPR  rev 1.2"**, winding-start dots at pad 1 of LP1 and LS1. R1 stays **100 k**
(correction, see GrokFinal.md: the earlier "22 k / 10 k cut output about 16%" was a measurement-window
artifact; settled output is 105 mW at 100 k, 22 k and 10 k alike. 100 k is kept for RF isolation of the bias network). DRC on a scratch copy: 0 unconnected,
0 schematic-parity, 10 baseline lib_footprint_mismatch. ERC: 15 lib_symbol_issues only.

New fab outputs are in [docs/fab_rev1.2/](./fab_rev1.2/). The older [pcbway_production/](../pcbway_production/)
(2026-09-10) and [dkred-export/](../dkred-export/) (2026-10-13) folders are **rev 1.1** and must
not be used to order this board.

F1 is specified as Bourns MF-R090 (Digi-Key MF-R090-ND). The current footprint
(`Fuse_Bourns_MF-RHT050`) has slightly staggered pads and a courtyard smaller than the 11.7 mm
body — confirm the fit, or straighten the footprint, before a large order. RV1 and J1 have
beginner-friendly candidates in the manual BOM but are not locked to one MPN.

R4 MPN on the PCB is `2.2 kohm 1/4 W`, matching the schematic.
