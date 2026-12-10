# WSPRAmp rev 1.2 - Beginner Build Guide

**A 10 m WSPR transmitter kit: a small Pico-based board that sends weak-signal beacons in the 10 m WSPR window (WSPR dial frequency 28.1246 MHz).**

*Board revision 1.2 (branch `rev-1.2-power`).  Firmware: `pico-WSPR-tx-enhanced`, branch `grokbot` at commit `ea6115b` (PA_EN, RF-first key-up, GP6 park-low, hop ON, 10 m every-slot defaults), see Section 9.*

*The board's silkscreen says **"10 m WSPR  rev 1.2"**, with no single transmit frequency (the firmware hops inside the WSPR window by default). 28.1246 MHz is simply the standard WSPR dial frequency of the 10 m band.*


> **Read this first - what is proven and what is not.**
> Nothing in this guide has been measured on a built board yet. Every power, current, voltage and harmonic number below comes from **SPICE circuit simulation (calculated, with generic part models)**, not from a bench. Treat them as "what you should roughly expect", and trust your meter over this page. Marked **(SPICE)** where it matters. Part-stock notes were checked on the web in late 2026 and can change.

---

## 1. What you are building

WSPR ("whisper") is a mode where a station sends a very slow, very weak signal that is decoded by receivers all over the world. A transmission lasts about 110 seconds and needs only a fraction of a watt.

This board has three main blocks:

| Block | What it is | Why you care |
|---|---|---|
| **Brain** | A Waveshare **RP2350-Zero** module (the silkscreen calls it "Pico 2 Zero 2350"). The chip *makes* the radio signal directly on one pin, using its overclocked (288 MHz) PIO hardware. | No separate oscillator or synthesizer chip. |
| **Amplifier** | One logic-level power MOSFET (**U6**) that boosts the Pico's signal, a small transformer (LP1/LS1) and a 5-part low-pass filter (L2, L3, C4, C5, C6) that cleans up the output. | This is the part that makes about 0.1 W (SPICE). |
| **GPS** | A small GPS module on the 5-pin header **J2** (VCC, GND, TX, RX, PPS). | WSPR needs the clock to be right within about a second, and the Pico's crystal is corrected from the GPS pulse. |

Output goes to a 50-ohm antenna (or a **dummy load** while testing) through the SMA connector **J1**.

The board also has an optional **external power chain** (J3, F1, D1, D3, C8, U5 ...). You do **not** need it for the recommended build below - the board runs from the USB cable. You can fit it later.

![Rev 1.2 board, front copper and silkscreen](silk_title/pcb_final_front.png)

*The board, front side. Part names such as C12 or JP1 are printed next to each part.*

**Important:** to put a signal on the air you need your own amateur radio licence and callsign. Testing into a dummy load (Section 8) does not radiate.

---

## 2. The recommended build (one choice for every option)

The board has several alternatives built in. To keep it simple, build exactly this:

| Choice | Pick | In plain words |
|---|---|---|
| Power amplifier FET | **U6 = IRL510PBF** (TO-220 package, the one with a metal tab) | Leave **U3** (the small black TO-92 footprint) **empty**. Never fit both. |
| Feedback capacitor **C1** | **1 nF** (the "U6 value") | The rule: **220 pF with U3, 1 nF with U6.** You are using U6, so 1 nF. |
| Output filter inductors **L2, L3** | **Bourns 8230-10-RC, 0.39 uH** (ready-made, no winding) | Just solder them in. |
| Filter capacitors | C4 = C6 = **120 pF C0G**, C5 = **180 pF C0G**, C7 = **100 nF X7R** (DC block), C2 = 10 nF X7R | Filter capacitors are C0G; C7 and C2 are X7R (same C317 5.08 mm family). Values are in the BOM. |
| Power | **USB only ("mode a")** | JP1 on pins 2-3, JP2 open, J3 empty. No external supply. |
| Transformer LP1/LS1 | Wind it from **Robert's winding guide** (coming separately) | One FT37-43 ring; the turn count and wire are in that guide, not here. |
| Amp supply | 5 V from the USB cable | No heatsink needed on U6 at 5 V (SPICE: about 0.5-0.6 W in the FET). |

Everything else (U3, the other FETs, 9 V external power, other inductors) is in the **Advanced options** box at the end.

---

## 3. Tools and supplies

- ☐ Temperature-controlled soldering iron (about 330 C) with a fine conical or small chisel tip
- ☐ Solder, 0.7-0.8 mm, with flux core (leaded or lead-free - leaded is easier for beginners)
- ☐ Flush cutters, long-nose pliers or tweezers, a magnifier (or phone camera zoom)
- ☐ Multimeter (voltage, resistance, continuity)
- ☐ USB data cable (USB-C) and a USB **inline power meter** (shows volts and milliamps) - strongly recommended
- ☐ **50-ohm dummy load** with SMA connector (a 1-2 W rated one) and an SMA cable or adapter. *Never power the transmitter with no load or antenna connected.*
- ☐ A small screwdriver for the trimmer RV1
- ☐ Isopropyl alcohol and a toothbrush to clean flux
- ☐ A serial terminal program (PuTTY, Tera Term or the Arduino/Thonny serial monitor)
- ☐ Optional, nice to have: RF power meter, an SDR or receiver to hear the signal, a clip-on TO-220 heatsink (only needed for the advanced 9 V option)

---

## 4. Bill of materials (BOM)

All capacitors on this board are **through-hole** (hand-solderable; C9-C15, which used to be chip parts, are now the radial KEMET parts C315C104K5R5TA for 100 nF and C322C106K3R5TA for 10 uF listed below). DigiKey (DK) and Mouser (M) numbers are given where I found them. **"stock?"** means I could not confirm the number or the stock - check before ordering. "(seen)" means a web listing in late 2026 showed it in stock. A kit supplier should re-check every line.

### 4a. Parts for the recommended USB-powered build

| Ref | Qty | Part | MPN | DigiKey / Mouser | Notes |
|---|---|---|---|---|---|
| RZ1 | 1 | Waveshare RP2350-Zero, **"-M" version with the pin headers already soldered on** | Waveshare SKU 29361 (also sold as WAVE-29361) | waveshare.com and resellers (not at DK/M) | Not stocked by DigiKey/Mouser as far as I could find - **stock?** |
| GPS | 1 | Small GPS module breakout, 3.3 V, 5 pins: VCC GND TX RX PPS (NEO-6M/7M/8M class) | - not named in the project | - | Must have the **PPS** (pulse per second) pin. Exact module **not chosen yet**. |
| U6 | 1 | MOSFET, N-channel logic-level, TO-220 | Vishay IRL510PBF | DK IRL510PBF-ND (seen, ~3,700) | Gate-Drain-Source = pins 1-2-3. Tab is **drain**. |
| L2, L3 | 2 | Inductor 0.39 uH, axial, phenolic core | Bourns 8230-10-RC | DK M8164-ND (seen, ~800-900) | Not at Mouser stock (**M stock?**) |
| L1 | 1 | Inductor 1 uH, 1.8 A, axial (RF choke on the amp supply) | Fastron MECC-1R0M-01 | M listing only - **stock?** | No DigiKey listing found. |
| LP1, LS1 | 1 set | Transformer: **one** FT37-43 ferrite ring + enamelled wire (see 4c) | Fair-Rite 5943000201 (FT37-43) | M 623-5943000201 - **stock?** | **Wind it from Robert's winding guide (coming separately); read 4c.** |
| C1 | 1 | 1 nF (1000 pF) C0G, 100 V, radial | KEMET C317C102J1G5TA | DK 399-4201-ND (seen) | |
| C2 | 1 | 10 nF X7R, 50 V, radial, **5.08 mm** lead pitch | KEMET C317C103K5R5TA | DigiKey (seen, about 10,000) | The 2.54 mm C315 part listed before does not fit the 5 mm pads; use the C317. |
| C3 | 1 | 33 pF C0G, 100 V, radial (schematic says 32 pF; 33 pF is the standard value) | KEMET C317C330J1G5TA | M (seen, ~2,100); DK **stock?** | |
| C4, C6 | 2 | 120 pF C0G, 100 V, radial | KEMET C317C121J1G5TA | M 80-C317C121J1G5TA (seen, ~240); DK **stock?** | |
| C5 | 1 | 180 pF C0G, 100 V, radial | KEMET C317C181J1G5TA | DK 399-9761-ND (seen, ~430) | |
| C7 | 1 | 100 nF 50 V X7R, radial, 5.08 mm pitch | KEMET C317C104K5R5TA | DK 399-9759-ND (seen, ~13,000) | **DC block:** series capacitor between the transformer (LS1) and the filter. **Always fit it** - without it a dummy load or a DC-shorted antenna would load the supply (see Section 10). |
| C12, C14 | 2 | 10 uF 25 V X7R, radial, 5.08 mm pitch | KEMET C322C106K3R5TA | DK 399-13968-ND (seen, ~6,700) | **Through-hole** (rev 1.2 uses no chip caps). |
| C13, C15 | 2 | 100 nF 50 V X7R, radial, 2.54 mm pitch | KEMET C315C104K5R5TA | DK 399-C315C104K5R5TA-ND (seen, ~1,000); M 80-C315C104K5R5TA showed 0 stock | |
| R1 | 1 | 100 k, 1/4 W axial resistor | Yageo CFR-25JB-52-100K | DK 100KQBK-ND - **stock?** | |
| R3 | 1 | 100 ohm, 1/4 W axial | Yageo CFR-25JB-52-100R | DK 100QBK-ND - **stock?** | |
| R4 | 1 | 2.2 k, 1/4 W axial (stands upright) | Yageo CFR-25JB-52-2K2 | DK 2.2KQBK-ND - **stock?** | |
| RV1 | 1 | 10k (103) 6 mm open-frame horizontal carbon trimmer, RM065 type, 5x5 mm pin triangle, 0.8 mm pins | **SR Passives RKT6V-10K**; the same type is LCSC C5205021 (BOCHEN RM065-103). Alt. Same Sky PTN10-C10HB20 (10.3 mm body) | TME (RKT6V-10K, seen ~9,000, about $0.09); LCSC C5205021 (seen ~6,700, about $0.08). **Not at Digi-Key, Mouser or Newark.** | Robert measured this type in a Bojack kit: 0.8 mm pins in the board's 1.0 mm holes, 6-6.5 mm body inside the 7.4 mm courtyard. **Do NOT buy Piher PT10LH01, PT10LH02 or PT6KH**, or Bourns 3306, Copal CT-6, Vishay T7 or Same Sky PTN06: their pins are 5 x 2.5 mm (or 2.5 mm) and **do not fit**. |
| J1 | 1 | SMA connector, edge-mount, for a 1.6 mm (0.062") board | **TE/Linx CONSMA003.062** (TE L9000266-01) | DK / Mouser **stock?** | Matches the board pads exactly. **Alternate: SparkFun PRT-14084** (Changhong SMA-02-101-TGG), also confirmed to fit. Adafruit 1865 is not confirmed. |
| J2 | 1 | 1x5 pin header, 2.54 mm | Sullins PRPC040SAAN-RC (40-pin break-away strip) | DK S1011EC-40-ND - **stock?** | One strip makes all headers. |
| JP1 | 1 | 1x3 pin header | (same strip) | | |
| - | 1 | Jumper shunt (jumper cap), 2.54 mm | Sullins SPC02SYAN | DK S9001-ND - **stock?** | One shunt for JP1. |
| U3 | 0 | **Leave empty** | | | |

### 4b. Optional "external power" add-on (skip for the first build)

Only needed for modes b and c (Section 6). All of it sits in the top-right of the board.

| Ref | Qty | Part | MPN | DigiKey / Mouser | Notes |
|---|---|---|---|---|---|
| J3 | 1 | 1x2 pin header | (break-away strip) | | **Square pad = plus (+).** |
| F1 | 1 | Resettable fuse, 0.9 A hold / 1.8 A trip, 60 V, radial, 5.1 mm lead pitch | Bourns MF-R090 | Digi-Key MF-R090-ND | The footprint now matches the part: two pads in line, 5.1 mm apart, with an outline for the 11.7 mm body. |
| D1, D2 | 2 | Diode 1N5819 (Schottky, 1 A) | onsemi 1N5819G | DK 1N5819GOS-ND (seen) | |
| D3 | 1 | TVS diode P6KE12A (protects against voltage spikes) | Littelfuse P6KE12A | stock **not checked** | Stands upright; band (cathode) up, toward the "K" mark. |
| C8 | 1 | 100 uF 25 V electrolytic, radial, 6.3 mm | Panasonic EEU-FR1E101 | DK P14413-ND (seen) | **Polarity matters.** |
| C9, C11 | 2 | 100 nF 50 V X7R (as C13) | KEMET C315C104K5R5TA | (as above) | |
| C10 | 1 | 10 uF 25 V X7R (as C12) | KEMET C322C106K3R5TA | (as above) | |
| U5 | 1 | 5 V switching regulator (7805-style pin-out) | Murata OKI-78SR-5/1.5-W36-C | DK 811-2196-5-ND (about $6) | Used only in mode c. |
| JP2 | 1 | 1x2 pin header + shunt | | | **Never close JP2 with USB plugged in.** |

### 4c. About the transformer (LP1 / LS1) - needs a decision before this is a true "kit"

LP1 and LS1 are two windings (about 2.5 uH each, closely coupled) on a single FT37-43 ring. **Robert is writing a separate winding guide** with the turn count, wire size and method; it is coming. This guide deliberately gives no turn count - **wait for the winding guide** (or use a ready-made transformer) rather than guessing.

**Polarity (this matters).** The board now has a small **dot** on the silkscreen next to **pad 1** of both LP1 and LS1 (the end nearer C2). Both wires must **start at the dotted pad-1 end and finish at pad 2** (the end nearer U3):

```
   C2 side                         U3 side
   pad 1 (dot)  ●======== LP1 ======== pad 2
   pad 1 (dot)  ●======== LS1 ======== pad 2
```

A straight bifilar winding (two wires laid together, each kept on its own row of pads) does this. **If one winding is reversed, the two halves cancel and you will get almost no output.**

---

## 5. Board map: what is where

| Label | What it is | You use it for |
|---|---|---|
| **J1** | SMA connector, board edge | RF output: dummy load or antenna (50 ohm). |
| **J2** | 5-pin header **VCC, GND, TX, RX, PPS** | GPS module. Pin 1 (VCC) is 3.3 V from the Pico. |
| **J3** | 2-pin header **EXT PWR 5-9V**, **+ on top** (square pad) | Optional external supply: a **regulated** 5-9 V supply only. |
| **JP1** | 3-pin jumper **EXT / AMP / USB** (pins 1, 2, 3) | Chooses where the amplifier gets its power. |
| **JP2** | 2-pin jumper **REG / 5V** | Lets the on-board regulator feed the Pico. |
| **RV1** | Trimmer (small adjustable resistor) | **Bias**: sets how hard the FET is switched on. |
| **U6** | TO-220 MOSFET | The power amplifier. |
| **U3** | TO-92 footprint | **Unused in this build.** |
| **C1** | Feedback capacitor next to U3/U6 | 220 pF (U3) or 1 nF (U6). Silkscreen reminds you. |
| **RZ1** | The RP2350-Zero module | The brain. |
| **L2, L3, C4, C5, C6** | Output filter | Removes harmonics. |

---

## 6. Which power mode do I want?

You choose a mode with **two jumpers and a cable**. The beginner choice is **mode a**.

| Mode | I want ... | JP1 | JP2 | J3 | USB | Notes |
|---|---|---|---|---|---|---|
| **a** (**recommended**) | Everything from USB. Simplest. | **2-3** (toward "USB") | **open** (no shunt) | nothing | plugged | Amp is limited to USB's 5 V. |
| **b** | Pico + GPS on USB, amp from a separate **regulated** 5-9 V supply | 1-2 (toward "EXT") | open | 5-9 V, **+ on the square pad** | plugged | Needs the external-power add-on (4b). Handy when you want to program with the amp powered. |
| **c** | Everything from the external supply, **no USB** | 1-2 | **closed** | **8-9 V** (the regulator needs at least ~7.6 V in) | **UNPLUGGED** | Needs the add-on, incl. U5 and D2. |

> **External supply: use a REGULATED 5-9 V supply. Before you connect it, measure it with nothing connected: it must read under 10 V.** Cheap unregulated "9 V" wall adapters often read 11-13 V with no load, which turns on the protection diode D3 and trips F1. **Never use 12 V or more.**
>
> **WARNING: never close JP2 while USB is plugged in.** Closing JP2 connects the regulator's output to the USB 5 V line. Close JP2 only in mode c with the USB cable unplugged.
>
> SPICE note: in mode b/c a U6 at 9 V dissipates about 1.0-1.7 W and wants a small clip-on heatsink; the extra voltage does not give much more output power (it is limited by the FET and the drive, not the rail). This is why 5 V USB is the recommended start.

---

## 7. Assembly, step by step

General rules: solder from the **lowest** parts to the **tallest**; check polarity before soldering; push each part flat against the board, solder, then cut the leads. Make each joint a small shiny cone - about 2 seconds of heat, then solder, then remove.

**Polarity quick list (these can be fitted the wrong way round): diodes D1, D2, D3 (band end), electrolytic C8 (stripe = minus), the FET U6 (tab / pin order), the regulator U5, the RP2350-Zero (USB end), and J3 (square pad = plus).** Resistors and ceramic capacitors have no polarity.

Follow the white outlines (silkscreen) on the board.

**Step 1 - Resistors (R1, R3, R4)**
- ☐ R1 (100 k) and R3 (100 ohm): lay flat across their pads.
- ☐ R4 (2.2 k): stands **upright** (one lead bent along the body).

**Step 2 - Ceramic capacitors (small, no polarity)**
- ☐ C1 (1 nF), C2 (10 nF), C3 (33 pF), C7 (100 nF)
- ☐ C4 (120 pF), C5 (180 pF), C6 (120 pF)
- ☐ C12, C14 (10 uF - the bigger ones) and C13, C15 (100 nF)
- ☐ Double-check with the BOM: C4 and C6 are the same value; C5 is different.

**Step 3 - Trimmer RV1**
- ☐ Fit RV1, push it flat and solder all three pins.
- ☐ **Before soldering the other parts nearby**, turn RV1 fully toward the ground end: measure resistance between the middle pin (the wiper) and the ground pin (pin 3, the one on the GND net) while you turn the screw until it reads near **0 ohm**. This is the safe "no bias" start position.

**Step 4 - Headers**
- ☐ J2 (5 pins), JP1 (3 pins). Hold them straight with a bit of tape while you solder one pin, check, then do the rest.
- ☐ (Optional add-on later: J3, JP2.)

**Step 5 - Inductors**
- ☐ L1 (Fastron 1 uH): lay flat.
- ☐ L2, L3 (Bourns 0.39 uH): bend the leads away from the body to meet the wide spacing, keep the leads short and tidy. They are not polarised.
- ☐ LP1/LS1 transformer (see 4c). Start **both** wires at the **dotted pad 1** (C2 side) and finish at pad 2. Reversed winding = almost no output.

**Step 6 - The power FET, U6**
- ☐ Pin order is **1 = Gate, 2 = Drain (tab), 3 = Source**. Match the silkscreen. The tab is the **drain** - keep the tab away from other metal.
- ☐ Do not fit anything in U3's place.

**Step 7 - J1 (SMA)**
- ☐ Slide it on the board edge (the board sits between its legs), tack one pin, check it is straight and tight against the edge, then solder the centre pin and all the ground legs, top and bottom.

**Step 8 - The Pico module RZ1 (last big part)**
- ☐ Use the **"-M"** module that has pins already soldered. Match the module outline and its USB-C end to the silkscreen.
- ☐ Solder one corner pin, check it sits flat, then the rest.

**Step 9 - Clean and inspect**
- ☐ Brush off flux with isopropyl alcohol.
- ☐ Look at every joint with a magnifier: no bridges, no dull "blobs".
- ☐ **Resistance check with nothing plugged in:** between the **+5V pad** (e.g. JP1 pin 3) and ground, and between **VAMP** (JP1 pin 2) and ground, the meter must **not** read 0 ohm (a short). Between J1's centre pin and ground the reading should not be 0 either.

**Optional add-on (external power)** - do this later, in this order: D1, D2, D3 (stripe toward the "K" mark on the silk), F1, C9, C10, C11, J3, JP2, then C8 (the long lead is plus), then U5.

---

## 8. First power-up (no antenna!)

**Always use the dummy load. Never transmit with J1 open.**

The dummy load is only safe because **C7** (the DC block) is fitted: C7 is the one capacitor that stops DC reaching J1. Without it, a dummy load or a DC-shorted antenna loads the supply.

### 8a. Program the Pico first
See Section 9. You can program with nothing else on the board; keep JP1 2-3 and JP2 open.

### 8b. Set up for the test
1. ☐ Dummy load (50 ohm) on **J1**.
2. ☐ JP1 on **2-3**, JP2 **open**, J3 **empty**.
3. ☐ GPS module can be left off for this test.
4. ☐ RV1 fully toward the ground end (about 0 ohm wiper-to-ground, see Step 3).
5. ☐ USB inline power meter between the cable and the board.

### 8c. Check the quiet current
1. ☐ Plug in USB. The meter should show about 5 V and roughly **60-120 mA** (my estimate: the Pico plus the GPS module if fitted; not measured). Write it down: this is your **baseline**.
2. ☐ If it is **far higher** (above about 250 mA) or anything smells or gets warm, **unplug at once** and look for a solder bridge.

### 8d. Set the bias (how the amplifier is "idled")
The amplifier's gate gets its bias voltage **only while the firmware is transmitting** (the firmware drives pin GP15 high, "PA_EN"). The bias divider (R4 and RV1) is fed from the Pico's **3.3 V output pin GP15, not from the amplifier supply**, so the amplifier is **completely off until the firmware switches GP15 on** (also while the Pico is resetting or being programmed). That is a safety feature: between transmissions the bias drops to zero and the amp draws no idle current. So you set the bias *during* a transmission.

The easiest way is the firmware's **CW test mode**, which sends a short message, waits about 30 seconds, and repeats, and does not need GPS (details in Section 9). Each message lasts several seconds, which is enough time to read the meters.

1. ☐ Start the CW test mode. While a message is being sent (a few seconds), the USB current jumps a little.
2. ☐ Put the multimeter (red probe) on RV1's **middle pin** and the black probe on ground. During a message it should show the bias voltage **Vb**, which starts at about **0 V**.
3. ☐ During each message turn the trimmer **a very small amount** (about a quarter turn), and watch **both** the voltage and the USB current.
4. ☐ **Target (SPICE): Vb about 1.9 V for the IRL510.** At that point the amplifier's own idle current is about **90 mA above your baseline (SPICE)**. Real parts differ - the FET threshold varies - so go by the current as well as the voltage.
5. ☐ **Stop at about 150 mA above baseline.** Do not go higher: the FET gets hot for no benefit (SPICE: Vb 2.2 V gives about 275 mA idle and over a watt in the FET - "not recommended").
6. ☐ If U6 becomes too hot to touch within 10-20 seconds, unplug and recheck the wiring and bias.
7. ☐ The most the trimmer can ever give is about 2.6 V.

### 8e. Look at the output
- ☐ With a power meter or SDR you should see a signal in the 10 m WSPR window, a little above the 28.1246 MHz dial frequency (the bottom of the window is 28.126 MHz). In normal WSPR mode with hopping the exact spot changes between transmissions; the CW test sits at the `TXFREQ` you set.
- ☐ **What to expect (SPICE, ideal 5 V, Vb 1.9 V):** around **0.1 W (about +20 dBm)** with a realistic pin drive, up to ~0.5 W with an ideal strong drive. Harmonics: about -47 dBc at 2nd harmonic. For comparison, the usual amateur limit is -43 dBc, so it should pass, but only just - **this is a calculation, so measure the harmonics before going on the air.** Filter loss about 0.7 dB.

---

## 9. Programming the Pico and the GP15 "PA_EN" behaviour

### The firmware
Use the **`grokbot`** branch of `pico-WSPR-tx-enhanced`, commit **`ea6115b`** (also on GitHub, branch `grokbot`). It contains the amplifier-enable change (PA_EN on GP15), **RF started before PA_EN** so there is no key-up current burst, the GP6 park-low fix, the **frequency-hop-ON default**, the **10 m every-slot defaults** and an RP2350 watchdog-reset fix. It builds for the RP2350-Zero at 288 MHz with the fine DCO engine. Robert will merge `grokbot` into `main` later, once everything has been tested on hardware.

A ready UF2 built from `grokbot` (`ea6115b`) is at
`D:\repos\pico-WSPR-tx-enhanced\build-grokbot\pico-wspr-tx-enhanced.uf2`
(an untracked build folder - rebuild with the Pico SDK if it is gone). **It was only compile-checked (no warnings, SHA-256 starts `14904F81…`); it has not been tested on hardware.** It also works on the old +5 V-bias board, because GP15 is not connected to anything there, and parking GP6 low does not change that board's bias.

**Without the PA_EN change the amplifier has no bias** on this board, because older firmware never drives GP15. If you see no RF output, the firmware is the first thing to check.

**Factory defaults (a board with no saved settings, or after `RESET`):** band **10 m**, mode **WSPR**, **frequency hop ON**, **transmit every slot** (`SLOTSKIP 0`), GPS on, TX frequency 28126100 Hz (used by CW mode).

**Frequency hopping is ON by default.** Each WSPR transmission goes out on a different spot inside the 200 Hz WSPR window, which spreads your signal and avoids sitting on top of another station. The first transmission after power-up goes out at the centre frequency plus your `OFFSET` setting; hopping starts with the next one.

- **To turn hopping off:** in the settings terminal type `FREQHOP OFF`, then `EXIT`. (Anything other than `ON` turns it off.) `FREQHOP ON` turns it back on.
- A board that already has saved settings keeps its stored FREQHOP value until you change it.

**Every slot by default.** WSPR slots are 2 minutes long and each transmission lasts about 110 seconds, so "every slot" means the transmitter is on **almost all the time**. That is fine for the recommended U6 build at 5 V (SPICE: about 0.5-0.6 W in the FET). To transmit less often, type `SLOTSKIP 1` (every other slot), `SLOTSKIP 4` (one slot in five) and so on, then `EXIT`. **If you built the U3 (BS170) option, use `SLOTSKIP 1` to `4`**, so the small TO-92 FET can cool between transmissions.

- Note: when the new firmware first starts on a board that saved settings with the previous firmware version, it keeps your callsign, band and other settings but **sets SLOTSKIP back to 0**. Set it again if you want a different value.

### How to load it (about two minutes)
1. ☐ Make sure **JP2 is open** and JP1 is on 2-3 (mode a).
2. ☐ On the RP2350-Zero, **hold the BOOT button**, plug in USB, then release. A drive called **RP2350** appears on the computer.
3. ☐ Drag the `.uf2` file onto that drive. It reboots by itself.
4. ☐ Open a serial terminal on the new **USB serial** port.

### Setting your callsign and options (serial terminal)
- ☐ On the **first boot** the firmware has no saved settings, so it asks you for them automatically. Type each setting and press Enter:
  `CALLSIGN YOURCALL`, `LOCATOR AB12`, then `EXIT`. Band 10 m, hop ON and every slot are already the defaults; change them only if you want to (`BAND`, `FREQHOP OFF`, `SLOTSKIP n`).
- ☐ For the test mode of Section 8: `MODE CW`, then `TXFREQ 28126000` (in Hz - check what the terminal echoes back), then `EXIT`. CW test mode sends your callsign and locator, then waits 30 seconds, and repeats. It does not wait for GPS. To go back to normal: `MODE WSPR`.
- ☐ If your GPS module is not fitted yet, `GPS OFF` stops it waiting. (Normal WSPR mode needs a GPS lock; see Troubleshooting.)
- ☐ Other useful words: `RESET` (clear all settings), `REBOOT`.
- *Uncertain:* the firmware's usual "hold the button at boot to re-enter settings" uses GPIO 21, which the RP2350-Zero does not break out. Re-entering the settings later on this board may need `RESET` from a fresh flash. This needs checking on real hardware.

### What GP15 "PA_EN" does
GP15 is the **amplifier enable** pin. The firmware now:
- drives it **low from the very first moment** after boot (it is never left floating - the RP2350 has a known chip quirk, erratum E9, where a floating input can read as "high");
- starts the RF first, waits about 1.5 ms, then turns PA_EN **high**, so C1 and the gate have settled and there is no key-up current burst;
- turns it **low right after RF stops**, also if a transmission ends early, in CW mode between dots and dashes, and it is also forced low just before a watchdog reset.

At the same moment the RF pin **GP6 is parked low** (commit `2de68de`). That stops the supply current spike that would otherwise appear when the drive pin was left high. The amplifier is enabled **only while transmitting**.

The order is: **RF on first**, wait about 1.5 ms for C1 and the gate to settle, then PA_EN high; at the end RF off (GP6 low), then PA_EN low. Starting the RF first (SPICE) removes the ~1.4 A key-up supply burst that appeared when the amplifier was switched on before the RF (1.37 A, rail dip to 4.56 V). With RF first the peak current stays about 0.13 A and the rail stays near 4.96 V. CW mode uses the same order on each dot and dash (RF first, then PA_EN; RF off, then PA_EN off).

---

## 10. Safety notes

- **Always transmit into a 50-ohm load or a proper antenna.** An open or shorted output can damage the FET.
- **Never leave out C7 (the DC block, 100 nF X7R).** L2 and L3 are DC shorts to the SMA centre pin, so without C7 the supply sees the dummy load or a DC-shorted antenna through L1, LP1, LS1, L2 and L3. SPICE, 5 V supply, 50 ohm load, bias on: **0.099 A of DC into the load without C7 (0.18 A at 9 V); 0 A with C7.** C7 costs about 0.01 dB of output.
- U6 gets warm at 5 V and **hot at 9 V**: fit a clip-on TO-220 heatsink if you ever run the advanced 9 V option. Its metal tab is the drain - **do not touch the tab or let it touch other metal** while powered.
- **Never close JP2 with USB plugged in.**
- Observe the polarity of D1-D3, C8, U5, U6 and J3.
- Keep all jumper changes with **everything unplugged**.
- Use a **fuse-protected** external supply if you add one; the board's F1 and TVS diode D3 are a second line of protection. External supply: **a regulated 5-9 V supply only; measure it with nothing connected and it must read under 10 V. Never use 12 V or more** — D3 starts to conduct around 11.4 V and will sit on until the fuse trips.
- Wash your hands after handling leaded solder.
- Check your own country's rules for power, harmonics and licence before transmitting on the air.
- The **filter parts matter**: C4, C5, C6, L2, L3 are what keep the harmonics down. The ready-made 0.39 uH inductors (Bourns 8230-10-RC) and the three C0G capacitor values (120 pF, 180 pF, 120 pF) are the tested-in-SPICE set. Do not swap them for "close enough" values.

---

## 11. Troubleshooting

| What you see | Likely cause | What to do |
|---|---|---|
| Nothing happens when USB is plugged in | Charge-only USB cable, a short, or a wrong jumper | Try a data cable; check JP1 is on 2-3, JP2 open; recheck the resistance test (Step 9). |
| Computer does not see the **RP2350** drive | BOOT button not held while plugging in | Unplug, hold **BOOT**, plug in, release. Try another port. |
| Current at power-up is very high | Solder bridge or a part in backwards | Unplug at once. Check C12-C15, U6's pins, and for a bridge near J1. |
| **No output power** | Wrong firmware (PA_EN never goes high), bias at 0 V, or RV1 turned to the wrong end | Flash the **grokbot** build; set Vb about 1.9 V **during** a transmission (Section 8d). |
| Output very weak | Bias too low, C1 wrong (must be 1 nF for U6), L2/L3 or filter C values wrong | Re-check part values against the BOM. |
| U6 gets too hot | Bias too high | Turn RV1 back until the idle current drops. |
| Frequency is off | Pico crystal error (no GPS correction) | Use GPS (lock gives automatic correction), or adjust the `CALPPM` setting. |
| WSPR mode never transmits | No GPS time, and the firmware's manual start button (GPIO 21) is not on this board (not tested - I have not run it on hardware) | Fit the GPS module and use `GPS ON`; use CW mode for bench testing. |
| GPS never locks | No sky view, wrong wiring, no PPS | Take the board near a window; check TX/RX/PPS wiring on J2 (module TX goes to the Pico RX); allow up to several minutes on the first fix. |
| Pico resets during transmit | Weak USB port or cable drops voltage | Use a better cable or a powered hub; try mode b. |
| GPS lock is lost while transmitting | The 56th harmonic of 28.126 MHz lands near the GPS frequency and can desense the GPS | A note in the firmware says it keeps running on its own timer if the GPS pulse disappears. Keep the GPS module and its antenna a little away from the RF output and the filter. |

---

## 12. Advanced options (for later, not for the first build)

| Option | What changes | Watch out for |
|---|---|---|
| **U3 instead of U6** (small TO-92 FET: **BS170** or **2N7000**; orient it so each lead goes into the pad marked with the same letter, **S**, **G** or **D**, next to it; the TO-92 outline with the flat side was removed from the silkscreen) | Fit U3, leave U6 empty. **C1 = 220 pF** (KEMET C317C221J1G5TA). Set `SLOTSKIP 1` to `4`. | Weaker (about 70-80 mW at 5 V, SPICE; 2nd harmonic about -41 to -43 dBc, which is marginal) and it overheats above 5 V. A **2N7000 has a different pin order** (S-G-D) from a BS170 (D-G-S), so match the S / G / D labels printed beside the U3 pads rather than the shape of the part. Trim RV1 per part (about 2.2-2.5 V). |
| **External 5-9 V (mode b or c)** | Fit the 4b parts. | **Heatsink on U6** at 9 V (SPICE: 1.0-1.7 W in the FET). Mode c: USB **unplugged**. |
| **0.33 uH inductors** (Bourns 78FR33K-RC) with 120/220/120 pF | Slightly lower loss, similar harmonics (SPICE). | Check the stock and the fit. |
| **Other power FETs** (IRLZ44N, IRLB8721) | Same TO-220 footprint. | Different bias; re-trim and re-measure. |
| **Self-wound L2/L3** | 11 turns on a T37-6 (red) toroid, about 0.36 uH | Hand-tuned; not recommended for beginners. |

---

## 13. Tech note: why the filter is a 5th-order Chebyshev (optional reading)

**You do not need this section to build or use the kit.** The recommended parts in Section 4 already include the chosen filter (L2, L3 and C4, C5, C6). Robert has decided to **keep that filter as it is**: no seventh-order stage, and no second-harmonic notch on the board. This note only explains why, and what a later option would involve.

The output filter is a **5th-order 0.1 dB Chebyshev** low-pass: five parts in a ladder (inductor, capacitor, inductor, capacitor, capacitor-and-inductor values 120 pF / 0.39 uH / 180 pF / 0.39 uH / 120 pF). "Chebyshev" just means the design allows a tiny ripple in the passband in return for a sharper roll-off above it, so the second and third harmonics are weaker. "5th-order" means five reactive parts. "0.1 dB" is how much ripple is allowed.

**What the simulation says (SPICE, not measured on a built board; generic part models):**

| What | Number (SPICE) |
|---|---|
| Loss at the 10 m WSPR frequency (28.1246 MHz) | **-0.68 dB** (nominal; about 0.74 dB in the worst case of part tolerances) |
| Second harmonic (H2, about 56 MHz) from the **filter alone** | **-31.3 dB** (about -27 dB worst case) |
| Third harmonic (H3) from the filter alone | **-50.9 dB** |
| Frequency where the filter is 3 dB down | **34.0 MHz** |
| Overall second harmonic **at the SMA connector**, with an IRL510 (U6) or a 2N7000 biased at about 2.2 V or more | about **-44 to -47 dBc** |

"dBc" means decibels below the wanted signal. The usual amateur / WSPR target is **-43 dBc**, so the calculated figure **only just clears it**. That is why the filter parts must not be swapped for "close enough" values, and why the harmonics should be measured on a real board before going on the air.

**Why it is kept as is.** The five-part filter already meets the target in the simulation, with only a small margin. Adding more parts would make the kit harder to build and would take board space, for a gain that has not been proven on the bench.

**An optional second-harmonic notch (not on the board, not needed for the kit).** A small capacitor of about **22 pF, C0G type**, soldered **across each of L2 and L3** would form a notch (a deep dip) near **54 MHz**, close to the second harmonic. In plain words: the capacitor and the 0.39 uH inductor would "ring" together at that frequency and swallow more of the unwanted harmonic. Please note:

- The extra rejection is an **unsimulated estimate of roughly 10 dB or more**. It has not been run through SPICE, and it has not been measured.
- The notch is only as sharp as the inductor's Q, which is about **30** for the Bourns parts, so it is not a needle-sharp dip.
- Part tolerances can shift the notch **several MHz**, and it would then miss the harmonic.
- The passband (the wanted 28 MHz signal) would likely need **retuning** after the capacitors were added.
- **The board has no pads for these capacitors.** They would have to be soldered by hand across the inductor leads, or the board layout would have to change.

**A seventh-order stage (also not being added).** Adding one more inductor and two more capacitors, and the board space for them, would turn the filter into a 7th-order design. The extra rejection at the second harmonic is an **estimate of roughly 10-15 dB**. Robert has decided against this too.

If a later revision ever adds either option, it should be simulated and then measured on a built board first.

---

## 14. Ways to make this even easier for beginners (proposals - nothing here has been changed)

These are ideas for Robert to approve:

1. **Pre-wound transformer.** Order or wind a finished LP1/LS1 so builders never wind a ring.
2. **Pre-wound filter inductors.** Already done for L2/L3 (Bourns); keep them as the only choice.
3. **Fewer options on the board.** Drop the unused U3 TO-92 footprint (or U6) so there is exactly one FET and no C1 rule.
4. **A fixed bias.** Replace the trimmer RV1 with a fixed resistor pair (or a pre-set value) that gives Vb about 1.9 V, so no adjusting is needed; or add a simple **bias test point and a "key" jumper** so bias can be set without running firmware.
5. **Socketed Pico.** Fit sockets (2x pin headers) so the module can be swapped or replaced without desoldering.
6. **A real, named GPS module with a cable.** One part number and one connector.
7. **A pre-assembled external-power daughter board** (or a plain USB-only version without the external power group), cutting the parts count by about a third.
8. **Marked polarity:** bigger, bolder **+/K/stripe** marks on diodes, C8 and U5.
9. **A ready-flashed Pico**, or a one-click UF2 download page with a short settings card.
10. **A first-test card:** one printed page with the expected readings (USB baseline, Vb, idle current) once they have been measured on real hardware.
11. ~~Pick RV1 and J1 part numbers~~ - done: J1 = TE/Linx CONSMA003.062; RV1 = a 6 mm RM065-type 5 x 5 mm triangle trimmer (SR Passives RKT6V-10K, or the Same Sky PTN10-C10HB20 as a 10 mm alternate); every part now has an MPN in the board's BOM.

---

## 15. Open items to confirm before this is a finished kit

These are the things still to confirm (as of 2026-12-04). Details are in `docs/GrokFinal.md`.

- **LP1 / LS1:** turn count, wire size and method will come in **Robert's winding guide** (Section 4c).
- **RV1:** the recommended 6 mm RM065 type is confirmed: 0.8 mm pins in the 1.0 mm holes, and the 6.4 mm body fits the 7.4 mm courtyard (no hole or R4-clearance worry). If you use the 10 mm Same Sky PTN10-C10HB20 alternate, that part's maker hole is 1.3 mm and its body is 10.3 mm, so check the fit to the 1.0 mm holes and the clearance to R4.
- **J1:** CONSMA003.062 is the chosen part (SparkFun PRT-14084 as the alternate); confirm the stock when ordering.
- **F1:** the footprint has been straightened to the real MF-R090 (5.1 mm in-line leads, 11.7 mm body). Check the fit on the first board.
- **GPS module:** not named in the project; its VCC range and PPS pin were not checked.
- **L1 (Fastron MECC-1R0M-01), L2/L3 stock, and the C0G capacitors:** stock lines marked "stock?" need a re-check.
- **Everything performance-related is SPICE only** (bias, current, power, harmonics). The 2N7000 and IRL510 models are generic, not vendor models.
- **The "hold button at boot" settings entry** uses GPIO 21, which the RP2350-Zero does not expose.
- **Through-hole capacitors (C10, C12, C14):** the C322 10 uF body can be up to 4.07 mm thick against a 3.2 mm footprint outline; the gap to the 100 nF neighbour is only about 0.2-0.4 mm. Check the fit on the first board (tilt slightly if needed).
- The firmware branch `grokbot` (commit `ea6115b`: RF-first then PA_EN, GP6 park-low, hop ON, every-slot 10 m defaults) has been compile-checked only, not tested on hardware, and has not yet been merged into `main`.
- **Bench test:** measure the output power, the supply current and the harmonics on a real board before going on the air.
- `docs/REV1.2_POWER.md` is a design log: its main parts rows were corrected (R4 2.2 k, F1 MF-R090, C2 10 nF, C7 100 nF), but older history paragraphs still mention earlier values. The values in this guide follow the **schematic**.
- No ham callsign appears anywhere in this guide on purpose - use your own.
