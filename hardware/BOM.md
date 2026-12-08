# VAJRA-QUANTUM — Bill of Materials

Two build tiers. Tier 1 is a complete, working bench function generator and is
the only tier I recommend building first — it is safe, cheap, and everything
in the software stack can be exercised against it. Tier 2 adds signal
conditioning. Tier 3 is listed for completeness with its hazards stated; see
`SAFETY.md` before ordering any of it.

Prices are indicative (USD, late 2026, single-unit) and will drift. Part
numbers are real and orderable.

---

## Tier 1 — Core DDS generator (~$55)

| Qty | Part | Example P/N | Supplier | Unit | Notes |
|----:|------|-------------|----------|-----:|-------|
| 1 | Arduino UNO R4 WiFi | ABX00087 | DigiKey / Arduino | $27.50 | 48 MHz RA4M1, native USB-CDC, WiFi for the remote UI |
| 1 | AD9833 DDS breakout (25 MHz xtal) | generic "AD9833 module" | AliExpress / Amazon | $7.00 | Confirm it has the 25 MHz can, not 16 MHz — the firmware constant must match |
| 1 | KY-040 rotary encoder w/ switch | KY-040 | Amazon / AliExpress | $2.00 | Quadrature + push; firmware debounces in the ISR |
| 1 | 2004 LCD + I²C backpack (PCF8574) | 2004A + PCF8574T | AliExpress | $6.00 | 20×4; I²C so it costs 2 pins |
| 1 | BNC panel jack, 50 Ω | Amphenol 031-6575 | DigiKey | $5.20 | Output |
| 1 | Enclosure, ABS 120×80×40 mm | Hammond 1591CBK | DigiKey | $6.50 | |
| 1 | Passives kit (R/C, 1% metal film) | — | — | $4.00 | 50 Ω series, decoupling |
| 1 | Hookup wire / headers | — | — | $2.00 | |

**Wiring (UNO R4 / UNO R3):**

```
AD9833 module        Arduino
  VCC ............... 5V        (module has a 3V3 LDO; check yours)
  GND ............... GND
  SDATA ............. D11  (MOSI)
  SCLK .............. D13  (SCK)
  FSYNC ............. D10  (chip select, set by PIN_FSYNC)
  OUT ............... 50 Ω series resistor -> BNC centre

KY-040               Arduino
  CLK ............... D2   (interrupt)
  DT ................ D3   (interrupt)
  SW ................ D4
  + ................. 5V
  GND ............... GND

LCD I2C              Arduino
  SDA ............... A4 (UNO R3) / SDA pin (R4)
  SCL ............... A5 (UNO R3) / SCL pin (R4)
```

**What Tier 1 gives you:** 0.093 Hz – 12.5 MHz, sine / triangle / square /
square÷2, 0.0931 Hz resolution, linear and log sweeps, low-frequency gating,
serial control from `vajra.hardware`. Output ≈ 0.6 Vpp into high impedance.
This is a genuine instrument; it will do everything the Python DSP layer
models.

---

## Tier 2 — Signal conditioning (+ ~$25)

| Qty | Part | Example P/N | Supplier | Unit | Notes |
|----:|------|-------------|----------|-----:|-------|
| 1 | Dual low-noise op-amp | NE5532P | DigiKey | $1.10 | Buffer + gain; 10 MHz GBW, fine to a few MHz |
| 1 | Digital potentiometer, 10 kΩ SPI | MCP41010-I/P | DigiKey | $1.70 | Programmable amplitude |
| 1 | Rail-to-rail op-amp (high speed) | OPA2134PA | DigiKey | $4.80 | Better choice above 1 MHz |
| 1 | ±12 V supply module | TRACO TMR 2-1222 | DigiKey | $14.00 | Isolated, so the output can float |
| 1 | Precision 1% resistor set | — | — | $3.00 | Gain-setting network |

Add a **1 kΩ series resistor and a 1 mA fast-blow fuse** on any electrode
path. This is the current-limiting element referenced throughout `SAFETY.md`
and the `amplitude_ua` ceiling enforced in `vajra/dsp/synth.py`.

---

## Tier 3 — High-voltage / plasma (NOT recommended as a first build)

Listed because the project specification calls for it. **Every item here can
kill you or get you fined.** Read `SAFETY.md` in full first.

| Qty | Part | Notes | Hazard |
|----:|------|-------|--------|
| 1 | Flyback transformer + ZVS driver | Tesla-coil-style plasma excitation | **10–30 kV.** Lethal. Capacitors hold charge after power-off |
| 1 | Argon/neon gas tube | Plasma display element | UV emission; **X-ray production above ~10 kV**; glass implosion |
| 1 | IRFP250N MOSFET + gate driver | Primary switching | kV transients, thermal runaway |
| 1 | RF current probe | Measurement, not drive | — |

**Regulatory:** radiating appreciable power at 3.1 MHz is inside allocated MF/HF
spectrum. In the US, unlicensed intentional radiation there violates **47 CFR
Part 15**; the band is shared with maritime, aeronautical and amateur
services. A plasma tube driven hard is a broadband spark-gap transmitter and
will be heard for miles. Keep Tier 3 work inside a shielded enclosure, into a
dummy load, or get a licence.

---

## Instrumentation you will actually need

| Item | Why | Budget |
|------|-----|-------:|
| Oscilloscope ≥ 50 MHz | Verify the output is what the software says | $150 (Rigol DS1054Z used) |
| Frequency counter or scope with counter | Confirm the 0.0931 Hz resolution claim | included above |
| True-RMS DMM | Amplitude, continuity | $40 |
| Isolation transformer | If anything touches mains | $60 |

Without a scope you cannot verify any claim this project makes, which defeats
the point. Buy the scope before Tier 3 parts.

---

## Deliberately NOT in this BOM

- **SQUID magnetometer.** Needs liquid helium or a pulse-tube cryocooler, a
  shielded room, and roughly $100k–500k. The sensitivity figures in the
  project spec (sub-fT/√Hz) are real for commercial SQUIDs but are not
  achievable with hobby hardware at any price.
- **NV-centre diamond magnetometer.** More tractable (~$5–20k DIY: green
  laser, confocal optics, microwave source, lock-in) and genuinely room
  temperature. Realistic DIY sensitivity is nT/√Hz, roughly 10³–10⁴ worse
  than the 91 pT/√Hz figure quoted in the literature for optimised setups.
  A real project, but its own project.
- **FPGA board.** A Red Pitaya STEMlab 125-14 (~$500) is the sane choice if
  you outgrow the AD9833, giving 125 MS/s and 14-bit. Not needed to run any
  software in this repo.
