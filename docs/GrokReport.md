# WSPRAmp rev 1.2 - change rationale (GrokReport)

> **Superseded in part by [GrokFinal.md](./GrokFinal.md) (2026-12-04).** Corrections: the R1 "16%" output loss
> below was a measurement-window artifact (settled output is 105 mW / 0.130 A at 100 k, 22 k and 10 k; R1 stays
> 100 k for RF isolation). The 125 mW / 0.155 A "steady" figures were not yet settled. Both branches have since
> been pushed. F1 now has a straight 5.1 mm MF-R090 footprint and C2 is the 5.08 mm C317 part.

Date: 2026-12-04 (Pacific). Branch `rev-1.2-power`, worktree `D:\repos\WSPRAmp-rev12`.
This is the notes file for the changes made after the review in
[ClaudeReport.md](./ClaudeReport.md) (review written at `96dfdf9`, file committed as
`d4e0942`). Item numbers below match that report.

Robert approved the fixes except those judged wrong, and asked that the board stay simple
for a beginner to build and get going. Nothing was pushed. Nothing was built or measured
on hardware. Performance numbers are from LTspice with generic FET models, or from the
earlier filter work already in the manual, not from a bench. No ham callsign appears in
this file or in the other documentation that was updated.

## Summary

- **Items 1-5, 7 and 11-15** were applied to the schematic and PCB in `528db03`, then
  reflected in the manual, [REV1.2_POWER.md](./REV1.2_POWER.md) and a new fab folder.
- **Item 6:** R1 stays 100 k. Firmware commit `2de68de` on branch `grokbot` parks GP6
  low when transmit stops, which cuts the simulated key-down spike from 1.45 A to
  0.148 A (U6, 100 k). "Start RF before PA_EN" was not adopted.
- **Item 8** is only partial: beginner-friendly candidate parts are named, but the F1
  footprint was not changed and RV1/J1 are not locked.
- **Items 9 and 10** were skipped. Rotating L3 (or L2), or rerouting the drain-feed
  under L2, could not be done cleanly without a large layout change.
- The output filter is **kept as the 5th-order 0.1 dB Chebyshev**. No second-harmonic
  notch and no seventh-order stage were added. The reasons and the SPICE numbers are
  in the manual, Section 13 (commit `96dfdf9`).
- ERC went from 36 to 15, all of them harmless library warnings. DRC unconnected and
  schematic-parity counts are 0. Ten `lib_footprint_mismatch` warnings were already
  present at review and were left alone.

## How the work was done

Schematic and PCB edits were made directly in the KiCad s-expression files (the
generator scripts were not re-run). `kicad-cli` ERC and DRC were run only on a scratch
copy of the project, because an in-place DRC rewrite would change `.kicad_pro`.
`.kicad_pro` was left uncommitted. The R1 sweep used LTspice with `method=gear` and
`reltol=1e-5`, as the review asked. Firmware work stayed on
`D:\repos\pico-WSPR-tx-enhanced`, branch `grokbot`, and was compile-checked only.

## Fix before ordering (items 1-5)

### 1. U3 labelled BS170

**What / where / commit.** The schematic and PCB value of U3 was `T2N7002AK_G0_00`.
It is now `BS170` in `WSPRAmp-layout.kicad_sch`, `WSPRAmp-layout.kicad_pcb` and the
"U3 instead of U6" row of the manual (`528db03`, manual follow-up `18000bd`). The
Toshiba `Sim.Library` / `Sim.Name` fields were kept, so the existing SPICE model still
has a name to point at.

**Why.** Toshiba makes T2N7002AK only in SOT-23, so that string is not a part a
beginner can buy for the TO-92 footprint. The footprint is already D-G-S (pad 1 =
`/FET_D`, pad 2 = `/FET_G`, pad 3 = GND), which is the BS170 pin order. BS170 is a
common through-hole FET, so it is the straightforward name. A 2N7000 still fits if it
is turned 180 degrees (S-G-D); the manual says so. Dropping a working SPICE model
name would have been a needless breakage, so those fields stayed.

### 2. R4 PCB MPN set to 2.2 k

**What / where / commit.** The PCB MPN field on R4 said `6.8 kohm 1/4 W` while the
schematic value and MPN already said 2.2 k. It now reads `2.2 kohm 1/4 W` on the PCB,
matching the schematic (`528db03`). A few other schematic-parity field differences
(J1/J2 descriptions, inductor/pot Sim fields) were aligned in the same commit so DRC
parity would come out clean.

**Why.** A later BOM exported from the PCB would have ordered the wrong resistor.
With 6.8 k in the top of the bias divider the wiper can only reach about 1.96 V;
with 2.2 k it can reach about 2.7 V. The board was already designed around 2.2 k
(R4) and 10 k (RV1). This is a text correction, not a circuit change.

### 3. Winding-start dots on LP1 and LS1

**What / where / commit.** A small filled silk dot was added next to **pad 1** of both
LP1 and LS1, on the C2 side of the transformer (`528db03`). Manual section 4c and
assembly step 5 now say both wires start at the dotted pad-1 end and finish at pad 2
(the U3 side), with a short drawing, and that a reversed winding gives almost no
output (`18000bd`). The turn count and wire size were **not** invented; the manual
still flags them as unknown.

**Why.** LP1 and LS1 are two windings on one FT37-43, wired as a series-aiding
autotransformer. Pad 1 (about 91.24 mm, C2 side) and pad 2 (76.00 mm, U3 side) only
give the intended series-aiding connection if **both** wires start at pad 1 and
finish at pad 2. If one winding is reversed the two halves cancel. A beginner has no
other cue: the footprint text said "Verify winding polarity" but there was no mark
on the board and no instruction in the manual. A silk dot at pad 1 is the usual
transformer convention and is easy to see while winding. Guessing a turn count would
have been worse than leaving it open.

### 4. "rev 1.2" on the silk, and new fab outputs

**What / where / commit.** The front silk title now reads `RP2350-Zero` / `Pico 2 Zero
2350` / `10 m WSPR  rev 1.2` (`528db03`). "rev 1.2" sits on the same line as
"10 m WSPR" because a fourth line overlapped C6. New Gerbers, PTH/NPTH drills, a
grouped BOM, a position file and a zip are in [fab_rev1.2/](./fab_rev1.2/)
(`ee691bd`, Gerbers force-added in `e407a42` because `*.gbr` and `*.zip` are
gitignored). They were generated on 2026-12-04 (Pacific) from a scratch copy of the
cleaned board, after DRC was clean. The drill tools include 0.30, 0.71, 1.10 and
1.20 mm, which the old folders do not. The board photo in the manual was regenerated
from this silk.

The older folders [pcbway_production/](../pcbway_production/) (2026-09-10) and
[dkred-export/](../dkred-export/) (2026-10-13) were **left in place**. They are
**rev 1.1** and must not be used to order this board. They were not overwritten, so
the old zip remains as a record.

**Why.** A rev 1.1 board and a rev 1.2 board could not be told apart by reading the
silk, and the files in those two folders are stale: fewer holes, missing drill sizes,
and an old BOM (C4/C6 70.26 pF, C5 227.36 pF, L2/L3 0.46 uH, RP2040-Zero). A
beginner (or a board house) should have one obvious current folder and a warning
about the old ones.

### 5. D3 voltages (and the earlier SMBJ12A-number error)

**What / where / commit.** The MPN text on D3, and the same figures in
[REV1.2_POWER.md](./REV1.2_POWER.md), said "P6KE12A, 10.2 V standoff, 13.3-14.7 V
breakdown, 19.9 V clamp". Those breakdown and clamp numbers are not P6KE12A: they
are the **SMBJ12A** figures, written onto this part in error. The 10.2 V standoff
was already right.

The Littelfuse P6KE12A datasheet (checked on the web, 2026-12-04) gives:

- standoff (VR) 10.2 V
- breakdown (VBR) 11.4-12.6 V at 1 mA
- clamp (VC) 16.7 V at 36.5 A

Sch, PCB and REV1.2_POWER.md now use those figures (`528db03`, docs `a2ee26a`). The
manual says, in plain words, **never use 12 V or more** on the external supply
(`18000bd`). The part choice itself is unchanged: P6KE12A is still the right TVS for
a 5-9 V supply.

**Why.** The wrong numbers made the clamp look higher than it is (19.9 V vs 16.7 V)
and hid the real risk: a 12 V or 13.8 V supply sits above the 11.4-12.6 V breakdown,
so D3 conducts until F1 trips. A beginner might treat "12 V" as a normal ham-shack
voltage. The manual warning is the important part; the MPN text just needs to be
true.

## Worth fixing (items 6-10)

### 6. Key-up / key-down spike: park GP6 low, leave R1 at 100 k

**What / where / commit.** Two changes were considered: a smaller R1 on the board,
and a firmware change that parks the RF pin low when transmit stops. R1 is still
100 k (same footprint). The firmware change is commit `2de68de` on
`pico-WSPR-tx-enhanced` branch `grokbot` only (not pushed). After `pio_sm_set_enabled`
goes false in `PioDCOStop`, the code parks the pin low with
`pio_sm_set_pins_with_mask` while leaving it muxed to PIO. That covers
`TxChannelStop` and the CW path. The UF2 was compile-checked (0 warnings, 0 errors)
and not flashed:

- `D:\repos\pico-WSPR-tx-enhanced\build-grokbot\pico-wspr-tx-enhanced.uf2`
- SHA-256 `5CAA93DE30CDE417F7020596E2FFD561F9E792C9C1AA3AF35C89C123C25D4BA6`

**The R1 sweep.** LTspice, gear integration, `reltol=1e-5`, as the review specified.
U6 used C1 = 1 nF and Vb = 1.9 V; U3 used C1 = 220 pF and Vb = 2.2 V. Each value of
R1 (100 k, 22 k, 10 k) was run with the drive parked high after RF and parked low
after RF. Bias still set correctly in every case (`vg_bias` equals the target Vb).
Full log: [review_fixes/r1_spike_sim.txt](./review_fixes/r1_spike_sim.txt).

| Case | i_bias | i_steady | Pout_steady | i_peak_up | i_peak_dn | vrail_min |
|---|---:|---:|---:|---:|---:|---:|
| U6 100 k, park high | 0.0925 A | 0.155 A | 125 mW | 1.367 A | 1.453 A | 4.56 V |
| U6 100 k, park low | 0.0925 A | 0.155 A | 125 mW | 1.367 A | 0.148 A | 4.59 V |
| U6 22 k | 0.0925 A | 0.130 A | 105 mW (−16%) | 1.11 A | | |
| U6 10 k | 0.0925 A | 0.130 A | 104 mW (−17%) | 0.93 A | | |
| U3 100 k, park high | 2.2 mA | 0.114 A | 118 mW | 0.304 A | 0.308 A | 4.91 V |
| U3 100 k, park low | 2.2 mA | 0.114 A | 118 mW | 0.304 A | 0.109 A | 4.91 V |
| U3 22 k / 10 k | 2.2 mA | | 108 mW | smaller | | |

**Why R1 stays 100 k.** 22 k and 10 k do cut the key-up spike, but they drop U6
steady output from 125 mW to 105 mW and 104 mW, about 16-17%. That fails the test
the review set: pick the value that cuts the spike with **no downside** and with
steady output unchanged. For a first beginner build, leaving the already-chosen
100 k and fixing the key-down spike in firmware is the smaller, safer change.

**Why the firmware park-low is worth doing.** With R1 = 100 k and the drive left
high after RF, the simulated key-down peak is 1.453 A. Parking GP6 low brings that
down to 0.148 A, essentially the steady current, with no change in bias or in
steady output. The same pattern holds for U3 (0.308 A down to 0.109 A). The pin
stays PIO-muxed, so the next start does not have to re-claim it. This also works on
the old +5 V-bias board, where GP15 is unused.

**Why "start RF before PA_EN" was rejected.** The review suggested starting RF
before raising PA_EN as a way to shrink the key-up spike, and itself said that
would only reduce the spike, not remove it. The firmware already raises PA_EN about
1.5 ms before RF so that bias has settled, and drops PA_EN when RF stops. That
order is the point of the enable pin: the amplifier is biased only while
transmitting, and it is biased *before* it is driven. Starting RF with PA_EN still
low would drive the FET with bias off or still rising, which is the opposite of
that sequence and is a larger behavioural change than the requested park-low.
The remaining key-up burst at 100 k (1.367 A, rail down to 4.56 V, a few hundred
microseconds) was not judged destructive.

### 7. C1 value made clear for the main build

**What / where / commit.** The schematic value of C1 is now `1nF (220pF if U3)`,
and the same wording is on the PCB, in the exported BOM and in the manual
(`528db03`, `18000bd`). The SPICE parameter was set to `C=1n` so a `${VALUE}`
expansion would not break on the extra text.

**Why.** The recommended beginner build uses U6 (IRL510) and needs 1 nF. 220 pF is
only for the optional U3 (BS170) build. The schematic used to say 220 pF, which is
the wrong default for the build the manual tells a beginner to make. One value
field that states the rule in plain words is easier than two conflicting numbers.

### 8. F1, RV1 and J1 - candidates only (not finished)

**What / where / commit.** The manual BOM now names beginner-friendly through-hole
or edge parts (`18000bd`). The board footprints were not changed.

- **F1:** Bourns MF-R090, 0.9 A hold / 1.8 A trip, 60 V, Digi-Key MF-R090-ND. The
  electrical choice matches the design. The current footprint
  (`Fuse_Bourns_MF-RHT050`) has pads on a 5.1 mm pitch but staggered by 1.2 mm, and
  a courtyard smaller than the 11.7 mm body. The 0.71 mm drill is large enough for
  the 0.51 mm leads. The footprint was not straightened, to avoid a late layout
  change on a first build.
- **RV1:** Piher / Amphenol PT10LH05-103A2020-S (or the same PT10 H05 10 k
  geometry) matches the 5.00 / 5.00 mm triangle footprint. Stock was not confirmed.
  A top-adjust PT10LV05 would not sit the same way.
- **J1:** a SparkFun-style edge SMA for a 1.6 mm board with 2.54 mm launch pitch
  (examples: SparkFun PRT-14084, Adafruit 1865, Linx CONSMA003.062). No single MPN
  is locked; the drawing should be checked against the `SMA_Edge_6.3mm` footprint
  before ordering.

**Why this was left partial.** The review asked for real parts in the BOM, compared
to the footprints. Naming a part a beginner can actually buy is useful. Changing
the F1 footprint, or locking RV1 and J1 without a confirmed in-stock drawing, is a
decision for Robert before a large order, not something to force in at the end.

### 9. L2 / L3 rotation - skipped

**Why it was not done.** L2 and L3 sit end to end on one axis in the short linear
path C4-L2-C5-L3-C6-J1. Mutual coupling can hurt the already-marginal second
harmonic, which is why the review suggested rotating one of them 90 degrees. Doing
that cleanly would break that straight filter/SMA run and needs a large RF
re-route. The actual coupling was never estimated from a layout extract, and there
is no bench measurement yet. For a first beginner board, the filter was left as a
simple in-line chain. Coupling should be measured on the first board.

### 10. Drain-feed reroute under L2 - skipped

**Why it was not done.** The drain-side supply net (`Net-(C2-Pad1)`) runs under L2
on the bottom layer. A short, clean reroute around the filter was not obvious
without a messy detour. The likely effect is small: C2 bypasses that node, and the
top pour already ties the same net. It was left as is, rather than risk a worse
route for a first build.

## Cleanup (items 11-15)

All of these are in `528db03`. They do not change the circuit a beginner solders;
they make the schematic honest and the checks quiet.

### 11. ERC, 36 down to 15

**What.** No-connect flags were added on the unused RZ1 GPIOs and on J2 pin 4 (17
flags). The hierarchical labels `PiGPIO4in` and `out` were turned into local
labels, because this is the root sheet. Two dangling wire stubs were deleted; they
were 1.27 mm long, not the 0.0127 mm the review text said.

**Why.** Those were real ERC complaints, but they were not wiring errors. After the
cleanup, ERC is 15 `lib_symbol_issues` only. Those 15 are harmless library warnings
(symbols that do not match a library cache) and were not chased further. At review
the count was 36: 19 `pin_not_connected`, 2 `unconnected_wire_endpoint`, and the
same 15 `lib_symbol_issues`.

### 12. Net renamed `RF_DRV`

**What.** The net formerly called `PiGPIO4in` (it is on GP6, RZ1 pin 7) is now
`RF_DRV` on the schematic and the PCB, including the copper net names, so parity
stayed clean.

**Why.** The old name looks like "GPIO 4 input". The pin is GP6, and it is the RF
drive output, not an input. `RF_DRV` is the name a beginner (or a later editor)
can trust.

### 13. Stale SPICE text removed

**What.** Sheet text left over from an old simulation was deleted: `.model VN66AF`,
`.param RV 500k`, `.param ALPHA`, `.tran` / `.meas` lines, and `K1 LP LS 0.998`
(the parts are LP1 and LS1).

**Why.** That text was not connected to the current netlist or to the current
simulations. On a schematic meant for a beginner it is just noise, and some of it
was already wrong.

### 14. C3 is 33 pF

**What.** C3 was 32 pF on the schematic. It is now 33 pF in the schematic, PCB, BOM
and manual, which already told the builder to buy 33 pF.

**Why.** 32 pF is not a standard C0G value. 33 pF is. The circuit does not depend
on a 1 pF difference here; the schematic should agree with the part a beginner
will actually find.

### 15. Title block filled

**What.** The sheet title block now has title `WSPRAmp`, date `2026-12-04`,
revision `1.2`, and the comment `10 m WSPR transmitter`. No callsign.

**Why.** An empty title block is what the review found. The date and revision
belong on the drawing that will be archived with the fab files. A callsign does
not belong in the project docs; the builder uses their own.

## ERC and DRC counts

Checks were run with KiCad 10.0.5 `kicad-cli` (`sch erc --severity-all`,
`pcb drc --schematic-parity --severity-all --all-track-errors`) on a scratch copy.

| | ERC | DRC |
|---|---|---|
| At review (`96dfdf9`) | 36 (19 pin_not_connected, 2 unconnected_wire_endpoint, 15 lib_symbol_issues) | 10 lib_footprint_mismatch, plus schematic-parity field differences |
| After cleanup (`528db03`) | 15 (lib_symbol_issues only) | 10 lib_footprint_mismatch, 0 unconnected, 0 parity |

"DRC 0" in the everyday sense is 0 unconnected nets and 0 schematic-parity errors.
The ten `lib_footprint_mismatch` warnings are the same baseline the review already
had; they were not treated as new defects.

## Filter kept as a 5th-order Chebyshev (manual Section 13)

This decision predates the Claude review and is unchanged. The write-up is
[USER_MANUAL.md](./USER_MANUAL.md) Section 13, added in `96dfdf9`. Robert had
already chosen to keep the filter as it is: no seventh-order stage, and no
second-harmonic notch on the board.

The filter is a 5th-order 0.1 dB Chebyshev low-pass: 120 pF / 0.39 uH / 180 pF /
0.39 uH / 120 pF (C4, L2, C5, L3, C6). "0.1 dB" is the passband ripple; that
small ripple is the trade for a sharper roll-off above the 10 m WSPR frequency.
The simulation numbers already in the tech note (SPICE, generic models, **not**
measured on a built board) are:

| What | Number (SPICE) |
|---|---|
| Loss at 28.1246 MHz | −0.68 dB (nominal; about 0.74 dB in the worst case of part tolerances) |
| Second harmonic (H2, about 56 MHz) from the filter alone | −31.3 dB (about −27 dB worst case) |
| Third harmonic (H3) from the filter alone | −50.9 dB |
| Frequency where the filter is 3 dB down | 34.0 MHz |
| Overall H2 at the SMA, IRL510 (U6) or a 2N7000 biased at about 2.2 V or more | about −44 to −47 dBc |

The usual amateur / WSPR target is −43 dBc, so the calculated figure only just
clears it. That is why the ready-made 0.39 uH Bourns parts and the three C0G
capacitors should not be swapped for "close enough" values, and why harmonics
should be measured on a real board before going on the air.

A 22 pF C0G across each of L2 and L3 would form a notch near 54 MHz. That option
was described in the tech note and not added: the extra rejection is an
unsimulated estimate of roughly 10 dB or more, the notch is only as sharp as the
inductor Q (about 30 for the Bourns parts), part tolerances can slide it off the
harmonic, the passband would likely need retuning, and the board has no pads for
those capacitors. A seventh-order stage was also left off; the extra H2 rejection
is an estimate of roughly 10-15 dB, at the cost of more parts and board space.
For a beginner kit, the five-part filter that already meets the simulated target
(with a small margin) is the right place to stop.

## Manual and other documentation

[USER_MANUAL.md](./USER_MANUAL.md) and the 13-page PDF (`18000bd`, and the earlier
manual commits including the Section 13 tech note at `96dfdf9`) were updated so a
beginner sees the same facts as the board:

- silk text `10 m WSPR  rev 1.2`, hop-on default, no single frequency printed
- U3 = BS170 (or 2N7000 turned 180 degrees); C1 = 1 nF for U6, 220 pF if U3
- winding-start dots, the start/finish drawing, and the warning about a reversed
  winding; turn count still flagged as unknown
- "Never use 12 V or more" on the external supply
- R1 stays 100 k; firmware `grokbot` `2de68de` parks GP6 low; PA_EN on GP15
- F1 / RV1 / J1 candidates and the F1 footprint caveat
- the optional Chebyshev tech note, starting on its own page, clearly marked as
  optional reading

[REV1.2_POWER.md](./REV1.2_POWER.md) was corrected for the P6KE12A voltages, the
C1 wording, the firmware park-low, and the new fab folder (`a2ee26a`).
[ClaudeReport.md](./ClaudeReport.md) gained a Status column and a follow-up
section with the same counts and the R1 table, so the review file records what
was later done.

Before and after PCB renders (front copper + silk, and silk alone) are in
[review_fixes/](./review_fixes/). "Before" is the board at `d4e0942`; "after" is
the cleaned board.

## Open items for Robert

These were deliberately not closed:

1. **F1 footprint.** Confirm that an MF-R090 will sit on the present staggered
   pads and small courtyard, or straighten the footprint (in-line 5.1 mm pads and
   an 11.7 mm courtyard, with a short pad-2 re-route) before a large board order.
2. **RV1 and J1 part lock.** Confirm stock and the vendor drawings, then lock or
   change the candidate MPNs.
3. **LP1 / LS1 turns and wire.** Still not documented. Do not guess. A pre-wound
   transformer would also remove the hardest beginner step.
4. **Firmware merge.** Merge `grokbot` (`2de68de`) into firmware `main` only after
   a hardware test. The UF2 above was compile-checked, not flashed, and not tested
   on a board.
5. **Do not order from the old fab folders.** [pcbway_production/](../pcbway_production/)
   (2026-09-10) and [dkred-export/](../dkred-export/) (2026-10-13) are **rev 1.1**.
   Use [docs/fab_rev1.2/](./fab_rev1.2/) for this board.

Other kit gaps already listed in the manual (GPS module not named, some stock
lines marked "stock?", GPIO 21 not broken out on the RP2350-Zero, all performance
figures still SPICE-only) are unchanged.

## Commits for this work

On `rev-1.2-power` (this repo, local only, not pushed):

| Commit | What |
|---|---|
| `96dfdf9` | Manual tech note, Section 13: filter kept as 5th-order Chebyshev |
| `d4e0942` | ClaudeReport.md (the review). Left alone as a checkpoint |
| `528db03` | Schematic and PCB cleanup: items 1-5, 7, 11-15, silk, winding dots |
| `18000bd` | Beginner manual and PDF, including the new board photo |
| `a2ee26a` | REV1.2_POWER.md, ClaudeReport Status, R1 log, before/after renders |
| `ee691bd` | `docs/fab_rev1.2/` drills, BOM, positions, README |
| `e407a42` | Gerbers and the fab zip, force-added over the gitignore |

On `pico-WSPR-tx-enhanced` branch `grokbot` (local only, not pushed):

| Commit | What |
|---|---|
| `bcfe5fc` | Merge of PA_EN (GP15) and hop-on default, already on `grokbot` |
| `2de68de` | Park GP6 low in `PioDCOStop` |

## What was not verified

- Any of this on a built board (bias, power, harmonics, the F1 mechanical fit, the
  winding, the new UF2).
- Vendor FET models; the R1 sweep used the same generic U6 / U3 models as the
  review.
- Stock and current prices for the F1 / RV1 / J1 candidates.
- The real coupling between L2 and L3, and the real effect of the drain-feed
  running under L2.
