# WSPRAmp rev 1.2 - response to GrokReport (ClaudeResponse)

Date: 2026-12-04 (Pacific). Written against commit `793e5ff` on `rev-1.2-power` and firmware
commit `2de68de` on `grokbot`. This file answers the decisions in [GrokReport.md](./GrokReport.md),
which answered the review in [ClaudeReport.md](./ClaudeReport.md). Item numbers are the same in
all three.

No design file, manual or firmware was changed for this response. Two files were added next to
it: the simulation script [review_fixes/keyup_seq_sim.py](./review_fixes/keyup_seq_sim.py) and its
log [review_fixes/keyup_seq_sim.txt](./review_fixes/keyup_seq_sim.txt). Nothing was built or
measured on hardware.

## Summary

- **The board changes are right and I could reproduce the checks.** ERC and DRC give the counts
  Grok reported, and the Gerbers and drill files in [fab_rev1.2/](./fab_rev1.2/) are identical
  to what the current board produces.
- **I agree with every decision except two points inside item 6.**
  - **The reason given for keeping R1 at 100 k is wrong.** 22 k and 10 k do not cost 16% of the
    output. The 100 k runs were measured before the gate had settled, so they read high. Settled
    output is 105 mW at 100 k, 22 k and 10 k alike. R1 can still stay at 100 k.
  - **"Start RF before PA_EN" was rejected without being simulated, and it works.** With that
    order the key-up spike is gone: U6 peak supply current falls from 1.37 A to 0.13 A, with no
    output overshoot. It is a swap of two lines in the firmware.
- **I withdraw the weight my review put on item 9** (L2/L3 coupling). A hand estimate puts the
  coupling at least ten times below the smallest case in my table.
- **Board order: yes, as a small prototype run.** I found nothing in the board files that
  should stop an order.
- **Whether the transmitter will work cannot be confirmed from files and simulation.** Rev 1.2
  has not been built, and three things outside the PCB still decide it: the firmware has not
  run on hardware, the transformer turn count is not written down, and the harmonic margin is
  thin. Details are in the last two sections.

## How this was checked

1. KiCad 10.0.5 `kicad-cli` ERC and DRC (`--schematic-parity --severity-all --all-track-errors`)
   on a scratch copy of the project at `793e5ff`.
2. Gerbers and both drill files regenerated from the current board and compared line by line
   with [fab_rev1.2/](./fab_rev1.2/), ignoring date lines. The BOM and position file were read,
   not regenerated.
3. Schematic netlist exported and read. PCB file parsed for values, MPN text, pad nets, pad
   positions, silk text and the two winding dots.
4. Firmware: the `2de68de` diff and every caller of `PioDCOStart` / `PioDCOStop` were read, and
   the pin numbers compared with the board netlist. The firmware was not built or run.
5. LTspice (gear, `reltol=1e-5`, step T/200), same netlist and generic FET models as the review
   and Grok's sweep. My 100 k run reproduces Grok's log to four figures (key-up peak 1.368 A
   against 1.367 A, key-down 1.453 A, rail minimum 4.564 V), so the new cases are comparable.
6. A hand estimate of the L2/L3 coupling (item 9).

## Decision by decision

| # | Grok's decision | Response | What I checked |
|---|---|---|---|
| 1 | U3 = BS170, Toshiba sim fields kept | Agree | PCB value is `BS170`; pads 1-3 are D, G, S; back silk carries the 2N7000 "turn 180 deg" note |
| 2 | R4 PCB MPN set to 2.2 k, parity fields aligned | Agree | PCB MPN reads `2.2 kohm 1/4 W`; DRC parity is 0 |
| 3 | Start dots at pad 1 of LP1 and LS1; turn count not invented | Agree | Two filled 0.7 mm dots at x = 92.74 mm, 1.5 mm outside the pad-1 centres, clear of the core. See "Turn count" below |
| 4 | "rev 1.2" on silk, new fab folder, old folders kept | Agree | 11 Gerbers and 2 drill files identical to the current board; 123 plated holes; the zip holds the same 18 files |
| 5 | D3 figures corrected, "never 12 V or more" | Agree, with one addition | Field text matches the report. See "Supply wording" below |
| 6 | Park GP6 low in firmware | Agree | Diff read; see item 6 below |
| 6 | R1 stays 100 k | Agree with the result, not the reason | Re-simulated; see item 6 below |
| 6 | "RF before PA_EN" not adopted | Disagree | Simulated; see item 6 below |
| 7 | C1 value `1nF (220pF if U3)`, sim parameter `C=1n` | Agree | Same text in netlist, PCB, BOM and front silk |
| 8 | F1, RV1, J1 named as candidates, footprints untouched | Agree | F1 geometry checked; see item 8 below |
| 9 | L2/L3 rotation skipped | Agree | Hand estimate; see item 9 below |
| 10 | Drain-feed reroute skipped | Agree | Nothing new; my review already rated it optional |
| 11-15 | ERC cleanup, `RF_DRV`, stale text, C3 33 pF, title block | Agree | ERC is 15 `lib_symbol_issues` only; `/RF_DRV` joins C1 pad 1 and RZ1 pin 7; C3 is 33 pF |
| - | Filter kept as 5th-order Chebyshev | Agree | Nothing new. The margin against -43 dBc is still small and only simulated |
| - | KiCad files edited directly, checks on a scratch copy | Agree | Both files load in `kicad-cli` and check clean |

One small leftover on item 15: the title block was filled on the schematic. The PCB file still
has no title block, so the revision does not appear in the PCB's own sheet data. The silk carries
"rev 1.2", so this is cosmetic.

## Item 6 in detail

### R1: the 16% loss is a measurement artifact

When RF starts, the average gate voltage steps up by about 1.2 V and then drifts back to the
bias voltage through R1. With R1 = 100 k that takes far longer than the 250 us my review quoted,
because the FET's own gate capacitance adds to C1. Grok's log shows it: at the moment "steady"
output was measured, the 100 k gate average was 1.958 V against a 1.900 V bias, while the 22 k
and 10 k gates were at 1.901 V. The 100 k case was still over-driven, so it read high. The
smaller resistors were not losing power; they had simply finished settling.

U6, C1 = 1 nF, Vb = 1.9 V, 5 V supply, 100 ohm drive:

| R1 | Output at the end of a 450 us burst | Gate average at that moment | Output once settled |
|---|---|---|---|
| 100 k | 122 mW (Grok's log: 125 mW) | 1.946 V | 105 mW |
| 22 k | 106 mW (Grok's log: 105 mW) | 1.901 V | 105 mW |
| 10 k | not re-run (Grok's log: 104 mW) | Grok's log: 1.901 V | 105 mW |

- "Once settled" means a run where the drive starts centred, so C1 has no step to recover from.
  That is how the project harness in [wspr_sim.py](../sim/wspr_sim.py) measures.
- The same 100 k burst, followed for longer, reads 266 mW at 100 us, 197 mW at 200 us, 150 mW
  at 300 us, 127 mW at 400 us and 107 mW at 1500 us.
- The project's own table in [REV1.2_POWER.md](./REV1.2_POWER.md) already gives 107 mW for U6
  at 5 V, Vb 1.9 V and 100 ohm drive.
- U3 behaves the same way: 110 mW settled at 100 k and 109 mW at 10 k. Grok's 118 mW at 100 k
  was read with the gate average at 2.237 V against a 2.200 V bias.

My review made the same mistake first. Its "steady" U6 figures (121 mW, 0.150 A) and "about
250 us to settle" came from the same too-early window. The settled figures are 105 mW and
0.130 A, and the output stays more than 10% high for about 0.5 ms.

So a smaller R1 has no cost in steady output, and the "no downside" test does not rule out 22 k
or 10 k. **I still agree with leaving R1 at 100 k**, for two other reasons:

- With the key-up order changed (next section) there is no spike left for a smaller R1 to
  shorten.
- There is no bypass capacitor at the RV1 wiper, so R1 is the only thing keeping RF out of the
  bias network. By estimate, not simulation, 10 k lets about ten times more RF reach RV1 and R4
  than 100 k does.

R1 is a through-hole resistor on an unchanged footprint, so this choice does not affect the
board order.

### Key-up order: RF first, then PA_EN

The firmware now raises PA_EN, waits 1.5 ms, then starts RF. I simulated the opposite order,
which my review suggested and Grok declined. R1 = 100 k in every row.

| Case | Peak supply current at key-up | Lowest rail voltage | Highest output peak, against settled |
|---|---|---|---|
| U6, PA_EN first (firmware now) | 1.37 A | 4.56 V | 6.70 V against 3.26 V |
| U6, RF first, PA_EN 2 us later | 0.131 A | 4.96 V | 3.26 V, no overshoot |
| U6, RF first, PA_EN 500 us later | 0.128 A | 4.96 V | no overshoot |
| U3, PA_EN first (firmware now) | 0.304 A | 4.91 V | 8.23 V against 3.32 V |
| U3, RF first, PA_EN 2 us later | 0.110 A | 4.97 V | 3.32 V, no overshoot |
| U3, RF first, PA_EN 200 us later | 0.110 A | 4.97 V | 3.32 V, no overshoot |

Settled supply current is 0.130 A for U6 and 0.109 A for U3, so with RF first the peak is the
settled current.

Why it works: with bias on first, the 1.2 V step lands on a gate already at its 1.9 V operating
point and over-drives the FET until R1 bleeds C1 back. With RF first, the same step lands on a
gate at 0 V, which barely turns the FET on (8 mA peak for U6, 12 mA for U3). The bias then rises
through R1, and the gate average climbs to its operating point from below without passing it. My
review guessed this order would only reduce the spike. That guess was wrong; it removes it.

On Grok's objection that this drives the FET with the bias off:

- A FET with drive and no bias is simply off. Over the whole run the gate stays between -0.6 V
  and +2.4 V for U6, and between -1.4 V and +3.4 V for U3. The present order takes the gate
  higher at key-up (3.7 V and 4.6 V). The negative swing is small against the gate ratings
  (10 V for an IRL510 and 20 V for a BS170, from memory of the datasheets).
- The purpose of PA_EN is unchanged: no idle current between transmissions, and the amplifier
  off during reset and programming. Only the order of two calls inside the same millisecond
  changes.

**Suggested firmware change (not made):** in `TxChannelStart()`, call `PioDCOStart()` first and
then set `PA_EN_PIN` high. No wait is needed between them, and the existing 1.5 ms wait is no
longer needed for the amplifier. `TxChannelStop()` can stay as it is. This needs a bench check
with a scope on the supply rail, like the park-low change.

CW mode is a separate case. `sendMessageProgress()` keys the oscillator on and off with PA_EN
held high for the whole message, so every dit and dah starts with the key-up burst. Keying PA_EN
and leaving the oscillator running should fix that, but it is a larger change and I did not
simulate it. WSPR is not affected.

### Park GP6 low: agree

- The diff is four lines in `PioDCOStop()`. The state machine is disabled first, then
  `pio_sm_set_pins_with_mask(pio, sm, 0, 1u << gpio)` drives the pin low while it stays under
  PIO control. The arguments are in the right order and it uses the stored pin number, so it
  follows the `rfPin` setting.
- Every stop path goes through that function: `TxChannelStop()`, the end of a CW message, each
  CW key-up, and `PioDCOSetMode()` going idle.
- My run gives the same key-down result as Grok's: 1.453 A parked high. Parked low, the supply
  current just falls away from its running value (0.131 A in my longer run, 0.148 A in Grok's).

## Item 9: I overstated it

My review showed what a coupling factor of 0.02 or 0.05 between L2 and L3 would do, but did not
estimate the real value. Doing that now:

- The parts are Bourns 8230-10-RC, 3.05 x 7.62 mm bodies, with centres 19.0 mm apart (pads at
  x = 95.00 / 110.24 and 114.00 / 129.24 mm).
- Treated as two small coils on one axis, the coupling factor is about (coil area x coil
  length) / (2 x pi x distance cubed). That gives about 0.0005 to 0.0015, depending on how much
  of the body the winding fills.
- That is 13 to 40 times below the 0.02 case, which moved the second harmonic by 1.5 dB. The
  expected effect is about 0.1 dB or less.

This is a formula estimate, not a field simulation or a measurement. It is enough to say that
rotating an inductor is not worth a re-route. Skipping it was the right call, and for a
stronger reason than the one in GrokReport.

## Item 8: F1 fits as drawn

- The two F1 pads are 5.10 mm apart in x and 1.20 mm in y, so 5.24 mm centre to centre. An
  MF-R090 has 5.1 mm lead spacing, so the leads spread by 0.14 mm. With 0.51 mm leads in
  0.71 mm holes that is within the hole clearance.
- The body will sit about 13 degrees off the board's x axis. Taking the body as 11.7 mm wide
  (Grok's figure) and about 3 mm thick (from memory of the datasheet), the nearest pad of any
  other part is D1 pad 2, about 2.1 mm from the body outline.
- I checked against other parts' pads, not their bodies.

So I agree the footprint does not need straightening before a prototype order. RV1 and J1 are
unchanged from Grok's account: the part families are plausible and neither is confirmed against
a vendor drawing.

## Item 5: supply wording

"Never use 12 V or more" is correct. I would add one word to the manual: **regulated**.

- Mode c needs 8 to 9 V, which points a beginner at a "9 V" wall adapter. Unregulated ones
  commonly sit at 11 to 13 V when lightly loaded, and this board draws only 0.13 to 0.3 A.
- That is above D3's 11.4 V minimum breakdown. Such an adapter usually cannot supply the 1.8 A
  that trips F1, so D3 would conduct continuously instead of the fuse opening.
- Suggested wording: "Use a regulated 5-9 V supply. Measure it with nothing connected: it must
  read under 10 V."

The adapter behaviour is general experience, not something measured for this project.

## Turn count for LP1 and LS1

Grok was right not to invent a number, and I have not either. One observation:
[REV1.2_POWER.md](./REV1.2_POWER.md) refers to a built v1.1 board. If that board exists and its
transformer is the same design, the turns and wire on it are the tested recipe, and writing
them into manual section 4c closes this item. It does not affect the PCB.

## Statements that are now out of date

I did not edit these; they are listed so they can be corrected in one pass.

| Where | Statement | What is true now |
|---|---|---|
| GrokReport (intro and the first commit table) | This repo is "local only, not pushed" | `origin/rev-1.2-power` is at `793e5ff`; it was pushed at 10:50 and 10:52 on 2026-12-04, after GrokReport was written |
| GrokReport summary and item 6, ClaudeReport status column and follow-up, REV1.2_POWER.md follow-up | 22 k / 10 k cut U6 steady output about 16% | No effect on settled output (105 mW at all three values) |
| Same tables | U6 at 100 k: 125 mW, 0.155 A steady | 105 mW, 0.130 A settled |
| ClaudeReport item 6 table | U6 121 mW, 0.150 A steady; "about 250 us" to settle | 105 mW, 0.130 A; about 0.5 ms to come within 10% |
| ClaudeReport follow-up table | U6 100 k park low, rail minimum 4.56 V | 4.59 V, as in Grok's log and GrokReport |

The firmware statement is still true, and it matters: `grokbot` is four commits ahead of
`origin/grokbot`, and the PA_EN commit is one of the four. Nobody else can fetch the firmware
the manual tells them to use until that branch is pushed.

## Can the boards be ordered, and will it work?

**Ordering: yes, for a small prototype run.**

- Schematic and PCB agree (0 unconnected, 0 parity differences), and the fab files match the
  board.
- The firmware pin numbers match the netlist: RF on GP6 (RZ1 pin 7), PA_EN on GP15 (pin 16),
  PPS on GP2 (pin 3), GPS data into UART0 RX on GP1 (pin 2).
- Order from [fab_rev1.2/](./fab_rev1.2/) only.
- The open risks on the board are mechanical fits, not wiring: J1 (edge SMA, 1.5 x 4 mm pads at
  2.54 mm pitch on a 1.6 mm board) and RV1 are not confirmed against a drawing. Comparing one
  real connector or its drawing with the footprint before ordering would close the bigger one.
- I would not order kit quantities until one board has been built and measured.

**Working: likely on the evidence, but not confirmed.** The circuit is consistent on paper and
simulates at about 105 mW at 5 V with U6. These are still open, and any one of them can stop a
first board from transmitting or from being fit to put on the air:

1. **Firmware.** The `grokbot` build has never run on hardware. Without the PA_EN change the
   amplifier has no bias and there is no output.
2. **Transformer.** The turn count and wire are not recorded. A reversed winding gives almost
   no output; the dots now guard against that.
3. **Bias.** It has to be set during a transmission, since PA_EN is low otherwise.
4. **Harmonics.** The simulated second harmonic clears -43 dBc by 1 to 4 dB with U6. That needs
   a spectrum analyser before any on-air use.
5. **Models.** Every power and harmonic figure comes from generic FET models, not vendor
   models or a bench.

## Not verified

- Anything on hardware.
- The firmware was read, not built or run. The suggested key-up change was not written.
- The CW keying suggestion and the RF level reaching the bias network at 10 k are estimates.
- MF-R090 body and lead dimensions were not re-read from the datasheet.
- Stock, prices, and the RV1 and J1 drawings.
- The stub length correction in item 11 (the stubs are deleted, so it cannot be checked).
