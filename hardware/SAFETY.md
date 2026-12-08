# SAFETY

Read this before connecting anything to an amplifier, an electrode, or a
person. The Tier 1 generator on its own is a benign bench instrument. Almost
every hazard in this project comes from what you attach downstream.

## 1. This is not a medical device

It is a laboratory signal source. It is not approved, tested, or intended for
diagnosis or treatment of anything. `vajra/frequencies.py` tags historical
therapeutic claims with their actual evidentiary status, and
`assert_not_medical()` raises on entries tagged `DISPROVEN`.

**The specific harm that matters:** people have died of treatable cancers
after choosing frequency devices over oncology. The 1604 kHz "BX cancer virus"
frequency rests on a premise that is false — there is no transmissible cancer
virus of the kind Rife described, and cancer is a disease of somatic mutation.
If you or anyone near you has a diagnosis, this device is not part of the
answer. Go to an oncologist.

## 2. Electrical current through the body

If you ever consider an electrode path, know the numbers (IEC 60479):

| Current (50/60 Hz, hand-to-hand) | Effect |
|---|---|
| ~1 mA | Perception threshold |
| 5–10 mA | Pain; **let-go threshold** — above this you may not be able to release |
| 30–50 mA | Respiratory muscle tetanus |
| 50–100 mA | **Ventricular fibrillation risk** |
| >1 A | Cardiac arrest, burns |

The project's design envelope is **≤ 1000 µA = 1 mA**, enforced as a hard
`ValueError` in `Channel.__post_init__`. That ceiling exists so a coding
mistake cannot silently command a dangerous current.

**Absolute limits — no exceptions:**

- **Never** place electrodes so current can cross the chest (hand-to-hand,
  hand-to-foot, or across the torso). This is the path that fibrillates hearts.
- **Never** near anyone with a pacemaker, ICD, deep-brain stimulator, cochlear
  implant, or insulin pump.
- **Never** during pregnancy.
- **Never** anything transcranial. Transcranial stimulation research runs
  under ethics-board approval with medical supervision for good reasons.
- **Never** on anyone with a seizure history.
- **Never** on broken skin or near the eyes.
- **Always** series-limit with a resistor *and* a fast-blow fuse. Software
  limits fail; a 1 kΩ resistor does not.
- **Always** run from an isolated supply (battery, or an isolated DC-DC).
  Mains-referenced ground plus an electrode is how a fault current finds a
  person.

DC and low-frequency current also causes electrochemical burns under
electrodes over time, independent of the shock hazard.

## 3. High voltage (Tier 3)

- 10–30 kV flyback and Tesla-coil supplies are **lethal**. The danger is not
  only while powered: HV capacitors retain a killing charge for minutes to
  hours. **Short every capacitor through a bleeder resistor and verify with a
  meter before touching anything.**
- Work one-handed with the other hand in a pocket, so a fault cannot cross
  your chest. Never work alone.
- Gas tubes above roughly 10 kV **produce X-rays**. This is the mechanism
  behind the "Crookes tube" hazard and it is not hypothetical. Lead shielding
  or do not run it.
- Plasma generates **ozone and nitrogen oxides**. Ventilate.
- Plasma emits **UV-C**. Eye and skin protection, or keep it enclosed.
- RF at high power causes **deep tissue burns** with no surface pain warning,
  because thermal nociceptors are in the skin and RF heats below it.

## 4. RF emissions and the law

Driving a plasma tube or an antenna at 3.1 MHz makes you a radio transmitter.

- US: unlicensed intentional radiation in this band contravenes **47 CFR Part
  15**. MF/HF spectrum is allocated to maritime, aeronautical, broadcast and
  amateur services.
- A spark-gap or hard-switched plasma source is **broadband** and will
  interfere far beyond its nominal frequency, including with aviation and
  emergency communications.
- Operate into a **dummy load**, inside a **shielded enclosure**, or hold an
  amateur licence and stay in your allocation.

## 5. Hearing

The audio paths can emit full-scale tones instantly. Sustained exposure above
85 dBA risks permanent hearing loss, and a DSP bug can produce a full-scale
step with no warning.

- Set volume with the output disconnected, then connect.
- Never wear headphones while developing or debugging the synthesis code.
- Note that `DDS.multi_carrier(normalise=False)` can return values well above
  1.0; clamp before any DAC.

## 6. Pre-flight checklist

```
[ ] Isolated supply, or battery
[ ] Series current-limit resistor fitted
[ ] Fast-blow fuse fitted on any electrode path
[ ] Scope confirms the output matches the commanded frequency and amplitude
[ ] All HV capacitors bled and meter-verified at 0 V
[ ] Enclosure closed; no exposed conductor above 30 V
[ ] Headphones NOT on your head
[ ] Someone else present for any HV work
[ ] You are not about to connect this to a person
```
