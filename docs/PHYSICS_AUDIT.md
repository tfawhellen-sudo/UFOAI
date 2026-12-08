# Physics Audit

Every substantive claim in the VAJRA-QUANTUM specification, sorted by what the
evidence actually supports. The point of this document is that the project's
code can be trusted: if something is tagged BUILT AND VERIFIED below, there is
a test that measures it.

Legend:

- **VERIFIED** — implemented here and checked against a closed-form result or
  an independent method. The test is named.
- **REAL, NOT IMPLEMENTED** — established physics, but out of reach of this
  hardware. Reason given.
- **OPEN** — genuine active research, no settled answer. Implemented as a
  simulation where possible, tagged THEORETICAL in code.
- **CONVENTION** — a reproducible design choice with no empirical content.
  Useful; asserts nothing.
- **FALSE** — contradicted by evidence or by a theorem. Stated plainly with
  the reason.

---

## 1. Mathematics — all VERIFIED

Mathematics is the one area where the specification is on completely solid
ground, because these are theorems, not hypotheses.

| Claim | Status | Verification |
|---|---|---|
| E8 has 240 roots, all of norm 2 | **VERIFIED** | `e8.roots()`; shape and norms asserted |
| E8 is unimodular (det Gram = 1) | **VERIFIED** | `e8.gram_matrix()` → det = 1.0 |
| E8 shell counts = 240·σ₃(n) | **VERIFIED** | `e8.verify_theta_series(8)` → 240, 2160, 6720, 17520 exact |
| E8 is the optimal 8-D packing | **VERIFIED (literature)** | Viazovska, *Ann. Math.* 185 (2017) 991 |
| E8 quantiser beats scalar rounding | **VERIFIED** | measured **0.659 dB** gain vs Z⁸, matching the ~0.65 dB granular-gain figure |
| Golay G24 is [24,12,8] | **VERIFIED** | `golay.verify_weight_distribution()` → {0:1, 8:759, 12:2576, 16:759, 24:1}, the unique G24 enumerator |
| G24 corrects 3 errors, detects 4 | **VERIFIED** | 2000/2000 three-error patterns corrected; 2000/2000 four-error patterns flagged |
| Leech kissing number = 196,560 | **VERIFIED** | `leech.verify_minimal_vectors()`; built from octads as 1104 + 97152 + 98304 |
| All Leech minimal vectors have norm 32 | **VERIFIED** | all 196,560 checked, plus an independent membership predicate derived from a different definition |
| Octonions are non-associative, alternative, norm-multiplicative | **VERIFIED** | `octonion.verify_algebra()`; max associator 48.4 ≠ 0, Moufang holds, \|ab\|=\|a\|\|b\| |
| Monster group order, j-function coefficients | **VERIFIED (literature)** | Conway & Norton (1979); Borcherds, *Invent. Math.* 109 (1992) 405 |
| Grover is O(√N) | **VERIFIED** | simulated success 0.9985 vs closed form 0.998457 at N=1024 |

**What this does and does not mean.** E8 being optimal makes it the best
available *code* — it genuinely minimises quantisation error and maximises
minimum distance. That is a real, measured engineering benefit, demonstrated
above. It does not mean E8 is "the geometry of the universe" or that its roots
correspond to frequencies in nature. The frequency mapping in
`roots_to_frequencies()` is labelled CONVENTION for that reason.

---

## 2. Signal processing and coding — VERIFIED

| Claim | Status | Verification |
|---|---|---|
| DDS gives phase-continuous sweeps | **VERIFIED** | splice discontinuity below one sample step |
| AD9833 resolution = 25 MHz/2²⁸ = 0.0931 Hz | **VERIFIED** | firmware word arithmetic matches Python model to 1e-12; all quantisation within ½ LSB |
| Golay-coded MFSK beats uncoded | **VERIFIED** | **3.9× fewer bit errors at −6 dB SNR; zero errors at −3 dB where uncoded still fails** |
| Coded schemes can be *worse* below threshold | **VERIFIED** | at −12 dB, coded BER 0.240 vs uncoded 0.228 — miscorrection. Recorded because it is the honest result |
| Quaternion SLERP gives smooth 4-parameter paths | **VERIFIED** | all path quaternions unit norm; rotation matrices orthogonal, det = +1 |
| Prime combs avoid low-order intermod collisions | **VERIFIED** | arithmetic consequence of no small-integer ratios |
| "Twin primes act as topological glue / coupling" | **CONVENTION, trivially** | carriers at p·f and (p+2)·f beat at exactly 2f for **every** twin pair — the same note every time. That is arithmetic, not resonance |
| Tesla "369" pattern | **CONVENTION** | doubling digit-roots gives 1,2,4,8,7,5 and never 3,6,9. A property of base 10 — i.e. of notation. Verified in `tesla_369_sequence()`; carries no physics |

---

## 3. Acoustics — VERIFIED

| Claim | Status | Verification |
|---|---|---|
| Cymatics/Chladni patterns come from wave eigenmodes | **VERIFIED** | `chladni.verify_membrane()`: matches **exact discrete spectrum to 2×10⁻¹³**, continuum to 0.33%, O(h²) convergence confirmed (error ratio 3.90 ≈ 4) |
| Plate modes follow (m²+n²)² | **VERIFIED** | measured ratios 1, 6.235, 6.235, 15.953, 24.824 vs theory 1, 6.25, 6.25, 16, 25 |
| Binaural beats are perceptible | **REAL** | Oster, *Sci. Am.* 229 (1973) 94. The percept is real; claimed downstream effects on cognition are weak and inconsistently replicated |
| Nodal geometry encodes information beyond boundary + wave speed | **FALSE** | the mode set is fully determined by domain shape, boundary condition and wave speed. Beautiful, completely understood |

---

## 4. Quantum — VERIFIED and OPEN

| Claim | Status | Verification |
|---|---|---|
| BB84 detects eavesdropping | **VERIFIED** | intercept-resend QBER **24.5%** measured vs 25% theory; 100% detection at the 11% threshold |
| Secure key rate → 0 at QBER 11% | **VERIFIED** | Shor–Preskill bound reproduced; `secure_key_rate(0.11)` ≈ 0.0002 |
| Bell inequality violation is real | **VERIFIED** | CHSH **S = 2.8284** = 2√2 at optimal angles, exceeding the classical bound of 2 |
| Entanglement enables communication | **FALSE** | `no_signalling_test()`: Bob's marginal is invariant across 64 of Alice's basis choices to **1.7×10⁻¹⁶**. ρ_B = Tr_A(ρ) is unchanged by any local operation — a two-line theorem, not an engineering limit |
| Aharonov–Bohm effect is real | **VERIFIED** | Tonomura et al., *PRL* 56 (1986) 792 — toroidal magnet with superconducting shielding closed the field-leakage loophole. Phase implemented; one fringe per h/e = 4.136×10⁻¹⁵ Wb |
| Electric scalar AB with time-dependent V | **REAL / OPEN** | implemented. Note the practical catch the code surfaces: 1 µV for 1 ms accumulates 2.4×10⁵ fringes, and only phase mod 2π is observable — which is exactly why these experiments are hard |
| Scalar potentials carry superluminal information | **FALSE** | the AB phase is a holonomy around a loop the particle *actually traverses*; the potential configuration must pre-exist in its past light cone. Separately barred by no-communication |
| Quaternionic QM / non-Abelian AB | **OPEN** | Finkelstein (1962), Adler (1995), arXiv:1606.08486. Implemented and tagged THEORETICAL. No experiment has yet shown any deviation from complex QM, and bounds are tight |
| Orch-OR (microtubule quantum computation) | **OPEN, heavily contested** | Penrose & Hameroff (1996). The core difficulty is decoherence: Tegmark (*PRE* 61 (2000) 4194) estimated microtubule coherence times ~10⁻¹³ s against the ~10⁻² s the theory needs — eleven orders of magnitude. Hameroff disputes the model. Unresolved, but the burden sits with Orch-OR |
| 40 Hz gamma stimulation has effects | **OPEN, real research** | Iaccarino et al., *Nature* 540 (2016) 230 (mouse); Chan et al., *PLoS ONE* 17 (2022) e0278412 (human, modest/mixed). Genuine literature. Note: *sensory* stimulation, not an EM field claim, and unrelated to Orch-OR |

---

## 5. Geophysics and tuning

| Claim | Status | Notes |
|---|---|---|
| Schumann resonance ≈ 7.83 Hz | **VERIFIED, REAL** | Schumann (1952); Balser & Wagner, *Nature* 188 (1960) 638. A genuine Earth–ionosphere cavity mode, continuously monitored |
| Schumann resonance affects human physiology | **UNSUPPORTED** | surface amplitude is ~picotesla. No demonstrated coupling mechanism at that field strength. The resonance is real; the biology is not established |
| "Earth frequency is 8 Hz" | **FALSE** | it is 7.83 Hz. Use the real figure |
| A440 imposed by Rockefeller in 1953 to harm listeners | **FALSE** | A440 was agreed at an international conference in **1939** and standardised as **ISO 16 in 1955**. The dates alone refute it. European pitch standards ranged ~400–460 Hz for centuries prior |
| 432 Hz is measurably superior | **UNSUPPORTED** | a fine tuning convention, ~32 cents flat of A440. No controlled listening test shows an advantage |
| "Ancient Solfeggio" frequencies | **FALSE as history** | derived by Joseph Puleo via numerology on Genesis 7; popularised in Horowitz & Puleo (1999). No medieval or Gregorian source exists |
| 528 Hz repairs DNA | **FALSE** | no mechanism, no evidence. DNA's vibrational modes are in the **terahertz** range — twelve orders of magnitude away |
| 136.1 Hz is "Earth's orbital frequency" | **CONVENTION** | Earth's orbit is 3.17×10⁻⁸ Hz; 136.1 Hz is that times 2³². The exponent is chosen to land in the audible band, so *any* target is reachable. Arbitrary by construction |

---

## 6. Rife

| Claim | Status | Notes |
|---|---|---|
| Specific RF frequencies destroy named microorganisms | **FALSE** | never independently reproduced. RF absorption at these frequencies is bulk-dielectric and non-specific — there is no mechanism for selectivity between cell types |
| 1604 kHz targets a "BX cancer virus" | **FALSE** | no such virus exists. Cancer is somatic mutation and clonal selection. A few viruses raise risk (HPV, HBV, EBV, HTLV-1); none is BX |
| Rife's microscope resolved live viruses | **FALSE** | the claimed resolution exceeded the **diffraction limit** for visible light. Physically impossible with the stated optics |
| Rife frequencies are worth recording historically | **TRUE** | they are in `frequencies.py` tagged `HISTORICAL_CLAIM` / `DISPROVEN`, with `assert_not_medical()` raising on the latter |

**The harm is not hypothetical.** Delaying oncology for frequency therapy has
killed people. That is why the database refuses to attach a therapeutic claim
without peer-reviewed references, as a `ValueError` at construction time.

---

## 7. Vajra, ancient technology

| Claim | Status | Notes |
|---|---|---|
| Multi-pronged electrodes concentrate field at tips | **TRUE, ordinary** | field enhancement goes as roughly 1/r at a tip. This is why lightning rods and corona points work. Real, well-understood, unremarkable |
| Vajra geometry stabilises a plasma pinch | **UNSUPPORTED** | real pinches (theta, Z) need megaampere currents and precise field shaping. Geometric resemblance is not mechanism |
| The vajra was an ancient plasma device | **UNSUPPORTED** | no archaeological or metallurgical evidence. Surviving vajras are ritual bronzes. No power source, no conductor routing, no wear pattern consistent with electrical use |
| Traditional vajra alloys are piezoelectric | **FALSE** | bronze, brass, copper, silver, gold and iron are all **centrosymmetric metals**. Piezoelectricity requires a non-centrosymmetric crystal structure. Metals cannot be piezoelectric — quartz can |
| Quartz is piezoelectric | **TRUE** | and genuinely useful; it is why your crystal oscillator works |

---

## 8. Tesla

| Claim | Status | Notes |
|---|---|---|
| Tesla's AC, induction motor, resonant transformer work | **TRUE, foundational** | they run the world's power grid |
| Tesla held ~278–300 patents | **TRUE** | documented |
| Tesla detected repeating signals at Colorado Springs, 1899 | **TRUE as a report** | he reported it; *Collier's*, Feb 1901. Most likely terrestrial or solar in origin. Jupiter's decametric emission (discovered 1955) is a plausible candidate and is genuinely detectable with simple receivers |
| Tesla had an 18-million-volt interplanetary communicator | **UNSUPPORTED** | announced 1937; no surviving device, schematic, patent or witnessed demonstration |
| Margaret Storm's "Tesla set" received interplanetary transcripts | **FALSE** | *Return of the Dove* (1959) is a channelled-material book. No device, no engineering content |
| Heaviside "stripped out" hidden scalar physics from Maxwell | **FALSE** | the quaternion and vector formulations are **mathematically equivalent** and predict identical fields. A change of notation cannot delete physical content. Maxwell's own *Treatise* used both |
| Tesla's real work was absorbed into black programs | **UNFALSIFIABLE** | no evidence either way; not a scientific claim as stated |
| X17 boson is a confirmed fifth force | **DISPUTED** | the Krasznahorkay/ATOMKI anomaly is real data, but independent confirmation is lacking; several searches (e.g. NA64) have not reproduced it. **OPEN**, trending unfavourable. Nothing to do with Tesla |

---

## 9. Claims this project does not implement, and why

| Claim | Reason |
|---|---|
| Superluminal / undetectable scalar communication | barred by no-communication; `no_signalling_test()` is the falsification |
| Consciousness transmission, "quantum mirror", NHI contact protocol | no measurable observable is defined, so no apparatus can be specified. An untestable protocol is not an engineering target. If a concrete observable is proposed, it can be built and tested |
| "Abduction memory generation", "missing time recreation" | these describe inducing dissociative states in people. Out of scope regardless of mechanism |
| Manifestation engine | no proposed observable |
| Dimensional migration, C-bits, Kardashev V | no operational definition to implement against |
| SQUID / NV magnetometer hardware | real instruments, outside hobby reach — see `hardware/BOM.md` for actual costs and achievable DIY sensitivity |

The distinction throughout is **measurability**, not plausibility. Anything
with a defined observable gets built, however strange. Anything without one
cannot be built, however appealing.
