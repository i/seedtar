---
permalink: /
---

# Seed3 Guitar — Build Plan

Goal: a Daisy Seed3 under the Strat's pickguard that runs NAM (A2-Lite) and plugs straight into a PA.

This plan covers the first two stages, both on the breadboard. The guitar stays untouched: it plugs in with a normal cable.

1. [Hello world on breadboard](#stage-1--hello-world-on-breadboard): make the Seed blink, pass music through it, then pass your guitar through it.
2. [NAM on breadboard](#stage-2--nam-on-breadboard): put amp models on the Seed and play through them.

Later stages (guitar knobs, power, moving to perfboard, installing) come after these two work.

Every wiring step has a picture and a table, and they show the same holes. Click a picture to open it full size. Both come from `diagrams/make_diagrams.py`. If you change the layout, edit that file and run `python3 diagrams/make_diagrams.py`. Don't edit the pictures by hand.

**Tracking your progress.** On the website, every part list, wiring table and **Check** has boxes to tick as you go. Your ticks are saved in your browser, on this device only. The **Clear my ticks** button at the top removes them.

**How long it takes.** These are rough guesses for a first build, going slowly and checking every hole. They aren't measured, and waiting for parts isn't included.

| Stage | Hands-on time | Good places to stop |
|---|---|---|
| 1. Hello world | 2½–4½ h, plus 45–60 min if you have to solder the Seed's headers | After step 5 |
| 2. NAM | 2–4 h, plus a 3–4 h battery test that runs on its own | After step 7 |

- **Order the parts first.** Steps 1–5 of stage 1 only need the Seed, the breadboard, wires, C4, R5 and R6, so you can do them while the rest ships.
- **Most of the time goes into fixing mistakes, not building.** If every number in stage 1, step 7 matches the first time, expect the low end. One wire in the wrong row can add an hour.
- **Pre-cut jumper wires** save about an hour across both stages, compared with cutting and stripping your own.

---

## Before you start: the basics

### The breadboard

**Holding it.** Turn the breadboard so the long side runs **up and down**:
- **row 1** is at the **top**
- the letters **a b c d e** are on the **left** of the middle gap, **f g h i j** on the right

If the letters printed on your board run the other way, ignore them and count from the left instead: the first column of holes after the two rails is **a**.

**Hole names.** Every hole is a letter plus a row number. **b18** means column **b**, row **18**.

**Hidden connections:**
- The 5 holes **a–e** in the same row are connected to each other.
- The 5 holes **f–j** in the same row are connected to each other.
- Left and right of the middle gap are **not** connected.
- Two holes in different rows are only connected if you put a wire or a part between them.

**Rails.** There are two long strips down each edge. From left to right they go **red, blue, red, blue**:

| In the pictures | Name in this plan | Used for |
|---|---|---|
| L+ (far left, red line) | red rail (left) | +9V |
| L− (left, next to column a, blue line) | blue rail (left) | ground |
| R+ (right, next to column j, red line) | red rail (right) | +9V |
| R− (far right, blue line) | blue rail (right) | ground |

If the red and blue lines on your board are in different spots, follow the **color**, not the position.

**On the right side, ground is the outer strip.** Every wire or leg going to the blue rail (right) reaches over the red strip. Make sure it doesn't touch the red strip or go into it.

**Ground** is the shared "zero" that every part measures from. Everything marked "ground" goes to a blue rail.

**Wires and parts in the pictures:**
- A thick colored line is a jumper wire. A dot at each end marks the hole it plugs into.
- A wire ending in a red clip is a **loose wire**: one end in the breadboard, and you clip an alligator clip onto the other end.
- Bright parts are new in that step. Faded parts were added in an earlier step.
- Long wires can pass over other parts and over the Seed. That's fine: only the two ends plug in.

### Parts that have a direction
- **Electrolytic capacitor** (the can-shaped kind, 10µF and up): the **long leg is +**. The stripe printed on the side marks the **−** leg.
- **LED:** the **long leg is +**.
- **Op amp chip:** it has a notch or dot at one end. On the breadboard the notch points **up, toward the Seed**. Pin 1 is top-left. The pins count **down** the left side to 4, then **up** the right side to 8.

```
          notch
        ┌───U───┐
 OUT A  │1     8│ +9V
 −IN A  │2     7│ OUT B
 +IN A  │3     6│ −IN B
 GND    │4     5│ +IN B
        └───────┘
```

### Finding Seed3 pins

On the breadboard, the Seed's **USB-C plug points up**, off the top edge. Its pins go in **column d** and **column h**, rows 1–20:
- **column d, row N** is **Seed pin N** (pins 1–20). Example: d16 is pin 16.
- **column h, row N** is **Seed pin 41 − N** (pins 21–40). Example: h1 is pin 40, h20 is pin 21.

The pictures print each pin number next to the pin. You can also check the official pinout (shown there with the USB pointing down): <https://docs.daisy.audio/hardware/Seed3/>

<img src="https://daisy.nyc3.cdn.digitaloceanspaces.com/products/seed3/seed3-pinout-light.png" alt="Seed3 pinout" width="500">

Every Seed pin used in this plan:

| Pin | Name | Its hole | Free holes in that row you can use |
|---|---|---|---|
| 2, 3, 4, 5 | Preset select (stage 2) | d2–d5 | a, b, c |
| 16 | Audio In 1 | d16 | a16, b16, c16 |
| 18 | Audio Out 1 | d18 | a18, b18, c18 |
| 20 | AGND (ground) | d20 | a20, b20, c20 |
| 21 | 3V3 Analog | h20 | i20, j20 |
| 22–26 | Knob inputs (stage 2) | h19–h15 | i, j |
| 27 | Gate knob input (stage 2) | h14 | i14, j14 |
| 30 | Footswitch (stage 2) | h11 | i11, j11 |
| 35 | Status LED (stage 2) | h6 | i6, j6 |
| 39 | VIN (power in) | h2 | i2, j2 |
| 40 | DGND (ground) | h1 | i1, j1 |

### Safety rules
- **Never** connect the 9V battery or a red rail to any Seed pin except **pin 39 (VIN)**, and only in stage 2, step 8. Pins 38 and 40 sit right next to it. 9V on pin 38 or on any numbered GPIO pin destroys the Seed.
- Unplug the USB and the battery before moving wires.
- Start every speaker and amp at **low volume**, then turn it up.
- Unplug the battery when you finish for the day.
- Only plug a **passive** guitar into the buffer, like a stock Strat. Active pickups, a boost pedal or anything line-level can push the Seed's audio input past its **±1.8V** limit.

---

## Stage 1 — Hello world on breadboard

**Done when:** your guitar plays through the Seed and sounds exactly like it does plugged straight into the amp.

**Time:** about 2½–4½ hours.

### Bill of materials

| Part | Qty | Notes | Have it? |
|---|---|---|---|
| Daisy Seed3 | 1 | It needs pins (headers) sticking out underneath. If it doesn't have them, solder the two 20-pin headers on first. | |
| USB-C cable | 1 | Must carry **data**. Some cables only charge. If the Seed never shows up on the computer, try another cable. | |
| Mac with Chrome or Edge | 1 | Safari can't flash the Seed. | |
| Breadboard | 1 | Full size (830 holes, 63 rows). The plan uses rows 1–50. | |
| Jumper wires | ~25 | Mostly short. A pre-cut kit with 1-, 2- and 3-row lengths makes the short hops much easier. | |
| Alligator clip leads | 4 | | |
| Multimeter | 1 | Must have DC volts, a continuity "beep", and a **10A** socket. Cheap ones are fine. | |
| 9V battery + snap clip | 1 | | |
| Op amp chip | 1 | **OPA2134PA** is the best choice. See the op-amp table below. | |
| 1MΩ resistor | 1 | R1 | |
| 10kΩ resistor | 2 | R2, R3 | |
| 1kΩ resistor | 1 | R4 | |
| 100Ω resistor | 1 | R5 | |
| 100kΩ resistor | 1 | R6 | |
| 47nF capacitor | 1 | C1. Small, no direction. Marked "473". Anything from 22nF ("223") to 100nF ("104") works. | |
| 100nF capacitor | 1 | C5. Small, no direction. Marked "104". | |
| 47µF electrolytic capacitor | 1 | C2. Anything from 22µF to 100µF works. | |
| 10µF electrolytic capacitor | 2 | C3, C4 | |
| Phone or laptop with a headphone jack | 1 | A USB-C-to-headphone dongle is fine. | |
| 3.5mm aux cable | 1 | Carries music into the Seed. | |
| Guitar cable (1/4") | 2 | One from the guitar, one to the amp/speaker. | |
| Something to listen on | 1 | Guitar amp on a clean sound, a powered speaker with an aux input, or an audio interface. | |

**Which op amp?** Read the tiny print on top of the chip.

| Printed on the chip | Use it on 9V? |
|---|---|
| OPA2134PA | **Yes. Best choice.** Rated for 9V, with plenty of room for a loud guitar. |
| TL072CP, TL082CP | **Works for testing.** They're only rated from 10V up. On 9V a very hard strum can make the sound suddenly break up. |
| NE5532 | **Works**, but it's made for low-impedance sources. With the 1MΩ input it's noisier and sits off-center. |
| LM358 | **Works**, but sounds a bit rough. OK for testing. |
| MCP6002, MCP6004 | **No.** 9V destroys it. It's limited to 6V. |

Every chip in this table has the same pin layout, so the instructions don't change. The plan calls it the **op amp**.

**Resistor colors** (4-band). If your resistors have 5 bands or you can't read them, measure them with the multimeter on Ω (ohms).

| Value | Colors |
|---|---|
| 100Ω | brown, black, brown |
| 1kΩ | brown, black, red |
| 10kΩ | brown, black, orange |
| 100kΩ | brown, black, yellow |
| 1MΩ | brown, black, green |

### Steps

#### 1. Make the light blink

*About 15–30 min. If your Seed has no headers, solder them on first: add 45–60 min.*

1. Open **Chrome** and go to <https://flash.daisy.audio>.
2. Plug the Seed into the Mac with the USB-C cable. Leave it off the breadboard for now.
3. Put the Seed in "listening mode" (the bootloader):
   1. Hold down the **BOOT** button.
   2. While still holding it, press and let go of **RESET**.
   3. Let go of **BOOT**.
4. On the web page, click the button to flash **Blink**. When the pop-up asks, pick **"DFU in FS Mode"**.

- [ ] **Check:** the small **USER** light next to the USB plug blinks on and off.

**If it doesn't:** do step 3 again, try another USB cable, or try another USB port.

#### 2. Load the "pass the sound through" program

*About 5–10 min.*

1. Do the BOOT/RESET trick from step 1.3 again.
2. On the web page, open the **Select an Example** tab and pick **bypass** (from the Seed examples). Flash it.

This program copies whatever comes into the Seed's audio input straight out of its audio output.

- [ ] **Check:** the web page says the flash finished, and the USER light stops blinking.

#### 3. Put the Seed on the breadboard + ground wires

*About 20–30 min.*

[![Stage 1, step 3](diagrams/s1-3.svg)](diagrams/s1-3.svg)

1. Unplug the USB.
2. Hold the Seed with its **USB plug pointing up**, off the top edge of the breadboard.
3. Line up its pins with **column d** and **column h**, **rows 1–20**:
   - pin 1 (square pad) goes in **d1**
   - pin 40 goes in **h1**
   - pin 20 goes in **d20**
4. Press down gently and evenly until all 40 pins are in. You should see 3 free holes (a, b, c) to the left of the Seed and 2 (i, j) to the right.
5. Add these wires:

| Part | One end goes in | Other end goes in |
|---|---|---|
| Ground wire (Seed pin 20) | a20 | blue rail (left), row 20 |
| Ground wire (Seed pin 40) | j1 | blue rail (right), row 1 |
| Red bridge: red rail ↔ red rail | red rail (left), row 48 | red rail (right), row 48 |
| Black bridge: blue rail ↔ blue rail | blue rail (left), row 49 | blue rail (right), row 49 |

**Check that the rails don't have a break.** Some boards split each rail in the middle.
1. Set the multimeter to **continuity** (the beep symbol).
2. Touch one probe to the blue rail (left) at **row 1** and the other at **row 50**. It should beep. Do the same for the other three rails.
3. If a rail doesn't beep, find the break, usually around row 30. Bridge it with a short wire in the **same** rail.
4. Touch the blue rail (left) and the blue rail (right). It should beep, because of the black bridge.
5. Touch the red rail (right) and the blue rail (right) in the same row. It should **not** beep. Do the same on the left side.

- [ ] **Check:** all four rails beep from row 1 to row 50, the two blue rails beep to each other, and no red rail beeps to a blue one.

#### 4. Build the output parts

*About 10–15 min.*

These parts sit between the Seed and your amp. You keep them for every later stage.

[![Stage 1, step 4](diagrams/s1-4.svg)](diagrams/s1-4.svg)

| Part | One end goes in | Other end goes in |
|---|---|---|
| C4 10µF | b18 **(+ / long leg)** | b22 (− / stripe / short leg) |
| R6 100k | a22 | blue rail (left), row 22 |
| R5 100Ω | d22 | d25 |

#### 5. Play music through the Seed

*About 15–30 min.*

[![Stage 1, step 5](diagrams/s1-5.svg)](diagrams/s1-5.svg)

Add four **loose wires**. Each one has one end in the board and the other end free, for an alligator clip:

| Part | One end goes in | Other end goes in |
|---|---|---|
| Phone tip clip | a16 | loose end |
| Phone sleeve clip | blue rail (left), row 14 | loose end |
| Amp tip clip (OUT) | b25 | loose end |
| Amp sleeve clip | blue rail (left), row 27 | loose end |

1. Plug the aux cable into the phone. Look at the free plug on the other end:
   - the very tip is the **tip** (left channel)
   - the long metal part next to the plastic handle is the **sleeve** (ground)
2. Alligator-clip the plug's **tip** to the **phone tip** wire, and its **sleeve** to the **phone sleeve** wire.
3. Make sure the two clips **don't touch each other**.
4. Plug a guitar cable into the amp or speaker. On its free plug, clip the **tip** to the **amp tip** wire and the **sleeve** to the **amp sleeve** wire.
5. Plug the Seed into the Mac. USB powers it.
6. Turn the amp to low volume. Start the music on the phone at about **10%** volume, then turn it up until it's comfortable.

- [ ] **Check:** you hear the music from the amp.

**If you hear a hum:** unplug the laptop's charger. If you hear nothing, redo the rail beep test from step 3.

When it works:
1. Unplug the USB.
2. **Pull out the two phone wires** (a16 and blue rail row 14).
3. Leave the amp wires where they are.

#### 6. Build the guitar buffer

**Why you need it:** a guitar pickup is weak. If you connect it straight to the Seed, the Seed "pulls" on it too hard and the treble disappears. The buffer has a 1MΩ input, which barely pulls at all. It hands the same signal to the Seed with plenty of strength.

**Why VREF:** the chip runs on one 9V battery, but sound swings both above and below zero. VREF is a "middle" at 4.5V for the sound to swing around.

Keep the battery **off its clip** until the end of 6b.

##### 6a. The chip, its power, and VREF

*About 30–45 min.*

[![Stage 1, step 6a](diagrams/s1-6a.svg)](diagrams/s1-6a.svg)

1. Push the **op amp** across the middle gap with its **notch pointing up**, toward the Seed:
   - pin 1 in **e32**
   - pin 4 in **e35**
   - pin 8 in **f32**
   - pin 5 in **f35**
2. Add these parts:

| Part | One end goes in | Other end goes in |
|---|---|---|
| Chip power (pin 8 → +9V) | j32 | red rail (right), row 32 |
| C5 100nF (pin 8 → ground) | i32 | blue rail (right), row 33 |
| Chip ground (pin 4) | a35 | blue rail (left), row 35 |
| Chip pin 1 ↔ pin 2 | d32 | d33 |
| Chip pin 7 ↔ pin 6 | g33 | g34 |
| R2 10k | d39 | d42 |
| R2 → +9V | a42 | red rail (left), row 42 |
| R3 10k | a39 | blue rail (left), row 39 |
| C2 47µF | b39 **(+ / long leg)** | blue rail (left), row 41 (− / stripe / short leg) |
| Chip pin 5 → VREF | g35 | e39 |

Row 39 on the left (a39–e39) is **VREF**: R2 and R3 split the 9V in half there. **C5** sits right next to pin 8 and smooths the chip's power. Keep its legs short.

##### 6b. Signal parts + battery

*About 20–30 min.*

[![Stage 1, step 6b](diagrams/s1-6b.svg)](diagrams/s1-6b.svg)

| Part | One end goes in | Other end goes in |
|---|---|---|
| R1 1M | c34 | c39 |
| C1 47nF | b34 | b37 |
| C3 10µF | c32 **(+ / long leg)** | c29 (− / stripe / short leg) |
| R4 1k | d26 | d29 |
| Seed pin 16 → R4 | c16 | c26 |
| Battery red wire | the battery clip | red rail (right), row 46 |
| Battery black wire | the battery clip | blue rail (right), row 47 |

Row 37 on the left (a37–e37) is the **guitar input**. You clip the guitar on in step 8.

**R4** limits the current into the Seed's input if the signal ever gets too big. It isn't a complete guard, which is why the safety rules say passive guitar only.

This is the circuit you just built:

```
GUITAR (row 37) ──C1──┬──────── op amp pin 3 (+)
                      │                         op amp pin 1 ──┬──C3(+)──R4──wire── Seed pin 16
                     R1 1MΩ                     op amp pin 2 ──┘
                      │
               VREF (row 39) ──R2── +9V
                             ──R3── ground
                             ──C2(+)── ground

op amp pin 8 ── +9V
             ──C5── ground (right next to the chip)

Seed pin 18 ──C4(+)──┬──R5── OUT (b25)
                     R6
                     │
                   ground
```

#### 7. Measure before you plug in the guitar

*About 15–45 min. Fast if every number matches. If one doesn't, this is where you'll find the mistake.*

1. Snap the battery onto the clip. **No USB yet.**
2. Set the multimeter to **DC volts** (V with a straight line, 20V range if it asks).
3. Touch the **black** probe to any blue rail. Touch the **red** probe to each point below:

| Touch the red probe to | What that is | You should see |
|---|---|---|
| h32 | Op amp pin 8 | about 9V (8–9.6) |
| the top leg of R2 (d39) | VREF | about half of the first number (≈ 4.5V) |
| a34 | Op amp pin 3 | same as VREF |
| a32 | Op amp pin 1 | same as VREF |

**If a32 reads close to 9V or close to 0V:** the d32–d33 wire is missing, or R1 isn't reaching row 39.
**If VREF isn't about half:** check R2 and R3 with the ohm setting (both should be 10k), and check the R2 → +9V wire in a42.
**If h32 reads 0V:** the battery is flat, or the red bridge or the chip power wire is missing.

- [ ] **Check:** all four numbers match. Do not continue until they do.

#### 8. Play the guitar through the Seed

*About 10–20 min.*

[![Stage 1, step 8](diagrams/s1-8.svg)](diagrams/s1-8.svg)

Add two more loose wires:

| Part | One end goes in | Other end goes in |
|---|---|---|
| Guitar tip clip | a37 | loose end |
| Guitar sleeve clip | blue rail (left), row 31 | loose end |

1. Plug a guitar cable into the guitar. Clip its free plug's **tip** to the **guitar tip** wire and its **sleeve** to the **guitar sleeve** wire.
2. Keep the amp clipped on as in step 5.
3. Plug the Seed into the Mac (USB power). The battery stays on, because it powers the chip.
4. Amp at low volume. Play.

**Check (the stage 1 finish line):**

- [ ] The guitar sounds the same as when it's plugged straight into the amp: just as bright, just as loud.
- [ ] Turning the guitar's volume knob works normally.

| Problem | Likely cause |
|---|---|
| No sound | Battery off, a ground wire missing, or the c16 → c26 wire missing |
| Dull or quiet sound | The guitar isn't going through the buffer: check C1 (b34–b37) and the guitar wire in a37 |
| Crackly distortion | Low battery (h32 below 7V), or an LM358 or TL072 chip (see the op-amp table) |
| Loud hum | Laptop charger plugged in, or a loose sleeve clip |

Unplug the battery when you're done.

---

## Stage 2 — NAM on breadboard

**Done when:** you play through four amp sounds, switch between them, and know how long a 9V battery will last.

**Time:** about 2–4 hours hands-on, plus a 3–4 hour battery test that runs on its own.

We use the free, open-source firmware from the TONE3000 × Daisy DIY pedal (<https://github.com/tone-3000/t3k-diy-pedal>). It installs from a web page, so you don't need any programming tools yet. It was made for a pedal with 6 knobs, a 4-way switch, a footswitch and LEDs. On the breadboard we fake those with wires:

| Pedal part | What the firmware reads | What we do on the breadboard |
|---|---|---|
| 6 knobs: input, output, bass, mid, treble, gate | pins 22–27 | Pins 22–26 set to the "noon" position. Pin 27 (gate) set to "off". |
| 4-way preset switch | pins 2–5: whichever one is touching ground | One jumper wire to ground picks the preset |
| Footswitch (effect on/off) | pin 30 touching ground | Tap a loose wire to ground |
| Status light | pin 35 | One LED |

**Why the fake knobs matter:** a knob pin with nothing connected "floats". It reads random numbers, which means random volume. Wiring the pins to fixed voltages keeps the sound steady.

The firmware also expects the input to be exactly the unity buffer you built in stage 1. Because of that, the amp models react to your guitar the way the real amps did.

### Bill of materials

Everything from stage 1 stays on the board. Add:

| Part | Qty | Notes | Have it? |
|---|---|---|---|
| 10kΩ resistor | 2 | R7, R8: the "noon" knob voltage | |
| 1kΩ resistor | 1 | R9: for the LED | |
| LED (any color) | 1 | Status light | |
| Jumper wires | ~12 | Including one **long** wire (about 10 cm) for the LED | |
| TONE3000 account | 1 | Free, at <https://www.tone3000.com>. This is where the amp models come from. | |
| Chrome or Edge | | Same as stage 1 | |

### Steps

#### 1. Wire the fake knobs

*About 20–30 min.*

USB and battery **unplugged**.

[![Stage 2, step 1](diagrams/s2-1.svg)](diagrams/s2-1.svg)

| Part | One end goes in | Other end goes in |
|---|---|---|
| Pin 27 (gate) → ground | j14 | blue rail (right), row 14 |
| Pins 26 ↔ 25 | i15 | i16 |
| Pins 25 ↔ 24 | j16 | j17 |
| Pins 24 ↔ 23 | i17 | i18 |
| Pins 23 ↔ 22 | j18 | j19 |
| R8 10k | j15 | blue rail (right), row 15 |
| Knobs → R7 | i19 | i23 |
| Pin 21 (3.3V) → R7 | j20 | j26 |
| R7 10k | g23 | g26 |

The four short yellow wires join pins 22–26 together. R7 and R8 then set all five to half of 3.3V, which is "noon". Pin 27 goes to ground, which turns the noise gate off.

#### 2. Wire the status light and the footswitch wire

*About 15–20 min.*

[![Stage 2, step 2](diagrams/s2-2.svg)](diagrams/s2-2.svg)

| Part | One end goes in | Other end goes in |
|---|---|---|
| Pin 35 → R9 (long wire, goes over the Seed) | i6 | f28 |
| R9 1k | g28 | g31 |
| LED (long leg in i31) | i31 **(+ / long leg)** | blue rail (right), row 31 (− / short leg) |
| Footswitch wire (loose end) | j11 | loose end |

The long wire runs from i6 **over the top of the Seed** and down to f28. Only its two ends plug in.

#### 3. Install the NAM firmware

*About 15–30 min.*

1. Go to <https://www.tone3000.com/diy-pedal/app> in **Chrome** and sign in with your TONE3000 account.
2. Plug the Seed into the Mac. Do the **BOOT/RESET** trick (hold BOOT, press and release RESET, let go of BOOT).
3. Click **Install firmware**. When the pop-up asks, pick **"DFU in FS Mode"**. This first installs the "Daisy bootloader".
4. The Seed restarts and its light starts "breathing" (fading in and out). The app asks you to connect again. Pick **"Daisy Bootloader"**. Now it installs the real firmware.

- [ ] **Check:** the **LED** you added turns on.

There are no amp models on the Seed yet, so it passes the guitar straight through. Plug in the battery and the guitar as in stage 1, step 8.

- [ ] **Check:** the guitar comes through, a little quieter than before, because the output "knob" sits at noon.

#### 4. Pick your amp sounds

*About 30–90 min. Browsing tones is easy to get lost in.*

1. In the app, pick **preset 1** with the on-screen knob.
2. Click **block 1** and choose an amp tone. The app only shows tones that will fit.
3. **Important for the PA:** a PA has no guitar speaker cabinet, and an amp model without a cabinet sounds fizzy and harsh. Do one of these:
   - choose a tone described as **"full rig"**, which already includes the cabinet, **or**
   - put a **cab IR** (a cabinet sound) in **block 2**.
4. Press the **play** button under the chain to preview it in the browser.
5. Fill presets 2, 3 and 4 the same way. Try a clean amp, a crunchy amp, and a high-gain amp.

- [ ] **Check:** all four presets have an amp tone, and each one either is a "full rig" or has a cab IR in block 2.

#### 5. Send the sounds to the Seed

*About 10–20 min.*

1. With the Seed plugged in and running, click **Flash to pedal**.
2. Click **Send DFU trigger** and pick the Seed's serial port from the pop-up. The LED blinks twice.
3. Click **Connect and flash** and pick the DFU device. Wait until it finishes and the Seed restarts.

- [ ] **Check:** the app says the flash finished, and the LED comes back on after the restart.

#### 6. Play

*About 10–15 min.*

1. Guitar and amp hooked up as in stage 1, step 8. Battery on, USB plugged in.
2. Start the amp at **low volume**. Use the clean channel, because the Seed is now the amp.

- [ ] **Check:** the guitar sounds like preset 1's amp. Roll the guitar's volume knob down: the amp should clean up, just like a real amp.

#### 7. Switch presets and bypass

*About 10–20 min.*

[![Stage 2, step 7](diagrams/s2-7.svg)](diagrams/s2-7.svg)

**Change preset:** add **one** wire from the hole below to the **blue rail (left), same row**:

| Preset | Seed pin | Wire from | to |
|---|---|---|---|
| 1 | 2 | c2 | blue rail (left), row 2 |
| 2 | 3 | c3 | blue rail (left), row 3 |
| 3 | 4 | c4 | blue rail (left), row 4 |
| 4 | 5 | c5 | blue rail (left), row 5 |

- Only **one** preset wire at a time.
- Pull the wire out and the Seed stays on that preset.
- The picture shows preset 2.

**Effect on/off:** touch the loose footswitch wire (j11) to the **blue rail (right)**, then let go. The LED turns **off** and you hear your plain guitar. Tap again to turn it back on.

**LED blinking fast** means the signal is too loud and clipping. Turn the guitar's volume down a little.

- [ ] **Check:** all four presets sound different, and bypass works.

#### 8. Run on battery alone and measure how long it will last

*About 20–30 min, plus 3–4 h for the runtime test at the end. That part runs on its own; you only check it every half hour.*

This tells us which battery the guitar will need.

[![Stage 2, step 8](diagrams/s2-8.svg)](diagrams/s2-8.svg)

1. **Unplug the USB.**
2. Take the battery off its clip.
3. Set up the multimeter to measure current:
   - move the **red** probe to the socket marked **10A**
   - set the dial to **A DC** (amps, straight line)
4. Take the battery clip's **red** wire **out** of the red rail (right), row 46. Clip it to the multimeter's **red** probe. Put the **black** probe (COM) into the red rail (right), row 46, where the battery wire was. All the current now flows through the meter.
5. **Triple-check this one** before adding it:

   | Part | One end goes in | Other end goes in |
   |---|---|---|
   | Seed pin 39 (VIN) → +9V | j2 | red rail (right), row 2 |

   **j2** is row **2**, next to Seed pin **39**. Not row 1 (pin 40), not row 3 (pin 38).
6. Snap the battery on. Play the guitar.
7. Read the meter. Write the number down. Example: 0.130 A = 130 mA.
8. Rough estimate: battery hours ≈ **500 ÷ your mA number**. Treat it as an upper limit. A 9V alkaline only holds about 500 mAh when the current is small, and much less at the 100+ mA the Seed draws.
9. Put things back:
   1. Battery off.
   2. Put the meter's red probe back in its normal socket.
   3. Put the battery's red wire straight back into the red rail (right), row 46.
10. **Real runtime test:** snap on a **fresh** battery and write down the time. Leave the Seed running; you don't need to play. Check it every half hour. When the LED goes out or the sound cuts out, write down the time again.

**Check (the stage 2 finish line):**

- [ ] The guitar plays through the amp models with no USB cable attached.
- [ ] You wrote down the mA number.
- [ ] You timed how long a fresh battery really lasts.

| Problem | Likely cause |
|---|---|
| LED never turns on | The firmware didn't install: redo step 3. Or the LED is backwards (long leg goes in i31). |
| Volume jumps around or is random | A fake-knob wire is missing (step 1 table), or j14 isn't going to the blue rail |
| Sound cuts out or stays "bypass" | No presets on the Seed: redo step 5. Or the selected preset slot is empty. |
| Harsh, fizzy sound | The tone has no cabinet: pick a "full rig" tone or add a cab IR |
| Works on USB, dead on battery | The j2 wire is missing, or the battery is flat (check h32 with the meter) |
| Preset won't change | Two preset wires are grounded at once. Use only one. |
