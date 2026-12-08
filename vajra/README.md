# VAJRA-QUANTUM

A research instrument for frequency synthesis, lattice coding, and the physics
around them. Pure Python + NumPy, 210 tests, no required dependencies beyond
NumPy.

**The governing rule of this codebase: build the apparatus, don't assert the
outcome.** Everything here either verifies against a closed form, an
independent method, or a published constant — or it is explicitly tagged as
unverified and told you so at the point of use. Several modules exist
specifically to *falsify* claims that motivated them.

```bash
python -m vajra.demo          # live verification run, every number computed fresh
python -m pytest tests/ -q    # 210 tests
```

## What is actually verified

These are measurements from the test suite, not design goals.

| Claim | Check | Result |
|---|---|---|
| Golay G24 is the [24,12,8] code | full weight enumerator over all 4096 codewords | `{0:1, 8:759, 12:2576, 16:759, 24:1}` — the unique G24 spectrum |
| G24 corrects any 3 errors | **exhaustive**: all 2325 patterns of weight ≤3, on 2 codewords | 4650/4650 decodes correct |
| G24 detects any 4 errors | **exhaustive**: all 10,626 weight-4 patterns | 0 silently miscorrected |
| G24 octads form a Steiner system | every 5-subset of 24 in exactly one octad | 759 octads, S(5,8,24) confirmed |
| E8 has 240 roots, unimodular | explicit construction, Gram determinant | 240 roots all of norm 2, det = 1.000000 |
| E8 theta series is 240·σ₃(n) | shell counts to norm 8 | 240, 2160, 6720, 17520 — exact |
| E8 quantiser is correct | total MSE vs published second moment 8·929/12960 | 0.5737 measured vs 0.5735 predicted (**0.05%**) |
| E8 granular gain | Monte Carlo vs 10·log₁₀((1/12)/G) | 0.657 dB measured, 0.654 dB theory |
| Leech kissing number | enumerate all minimal vectors by shape | 196,560 in classes {1104, 97152, 98304} |
| Leech membership | cross-check every vector against an independently derived predicate | 196,560/196,560 pass |
| Octonions are a normed alternative algebra | norm multiplicativity, both alternative laws, Moufang | all hold; associator max 51.2 (**non-associative**) |
| DDS frequency accuracy | FFT and zero-crossing, independently | exact to 3 decimals at 50 / 440 / 1234.5 / 10000 Hz |
| Band-limited synthesis kills aliasing | alias energy fraction | naive 0.171 → band-limited 7.7e-18 |
| Golay-MFSK coding gain | BER over 36,000 payload bits, coded vs uncoded, same noise seed | **10.6× ± 1.0 fewer errors at −6 dB** (114 vs 1203 errors); all errors fixed at −3 dB |
| ...and its failure mode | same, at −12 dB, 3 seeds × 36,000 bits | coded 0.336 vs uncoded 0.328 — **the code is worse, +0.008 at 3.9σ** |
| ...and *why* it fails | raw slot errors per symbol vs the code's capacity of 3 | 7.62 errors/symbol; only **15.5%** of symbols within correcting radius |
| MFSK detector handles every codeword | **exhaustive**: all 4096 codewords, clean channel | 0 failures (the previous Otsu rule failed 1: the all-ones word) |
| Grover finds a marked item in O(√N) | N=1024 statevector | found in 24 oracle calls vs ~512 classical, P=0.998457 |
| Grover matches closed form | simulation vs analytic sin² expression | 0.998457 vs 0.998457 |
| Grover is not monotone | run at 2× optimal iterations | P collapses 0.998 → 0.012 (**overshoot is real**) |
| BB84 detects intercept-resend | 8192 pulses × 8 trials | QBER 0.2445 vs 0.25 theory, 100% detection |
| BB84 key rate collapses under attack | Shor–Preskill 1−2h(q) | 1.0000 clean → 0.0000 attacked |
| Chladni solver is correct | vs exact discrete Laplacian eigenvalues | max relative error **5.6e-14** |
| ...and converges to the continuum | error ratio per grid halving | 3.81, 3.90 → O(h²) as required |
| Aharonov–Bohm period is h/e | phase at one flux quantum | exactly 2π |
| CHSH reaches the Tsirelson bound | optimal angles | S = 2.828427 = 2√2 |

## The null result this project is built around

The scalar-wave and consciousness-field literature that motivated this work
claims entanglement carries information. It does not, and that is testable
rather than arguable. `vajra/physics/aharonov_bohm.py` runs both halves:

```
CHSH S                     : 2.828427   (classical max 2, Tsirelson 2.8284)
Bell inequality violated   : True       <- the correlation is genuinely nonlocal
Bob's marginal across 64 settings: deviation 1.67e-16
usable as a channel        : False      <- NO signalling
```

Both are true at once. The correlations violate Bell's inequality at the
maximum quantum mechanics permits, *and* Bob's marginal distribution is
invariant to every choice Alice makes, to one part in 10¹⁶ — floating-point
zero. Nonlocality is real; a communication channel is not. Any device claiming
superluminal signalling has to get past this number first.

`no_signalling_test()` is the single most useful function here, because it is
the one that says no.

## Where the coding gain reverses, and why

The Golay-MFSK row above is the honest version of a result that is usually
quoted one-sided. The code gives 10.6× fewer errors at −6 dB. At −12 dB it
makes things **measurably worse** — 0.336 against 0.328 uncoded, a 3.9σ
difference in the same direction across three independent seeds.

That is not a bug, and the mechanism is measurable:

| SNR | raw slot errors per symbol | symbols within the capacity of 3 |
|---|---|---|
| −12 dB | 7.62 | **15.5%** |
| −9 dB | 3.05 | 66.5% |
| −6 dB | 0.68 | 98.0% |
| −3 dB | 0.06 | 100% |

G24 corrects any 3 errors. At −12 dB the channel delivers 7.6, so 84.5% of
symbols land outside the correcting radius — and a bounded-distance decoder
handed an input beyond its radius does not fail politely. It finds the nearest
codeword, which is the wrong one, and writes 12 confident payload bits that are
worse than the raw bits it started from.

Every error-correcting code has this threshold. Publishing the −6 dB number
without the −12 dB number would be selecting the regime that flatters the code.

## Modules

```
vajra/
  lattice/      golay.py    G24 encode/decode, octads, syndrome tables
                e8.py       roots, theta series, Conway-Sloane quantiser
                leech.py    Lambda24 membership, 196,560 minimal vectors
  algebra/      quaternion.py  SLERP, SO(3), modulation paths
                octonion.py    Fano-plane multiplication, 8-channel modulation
  dsp/          synth.py       DDS with 28-bit accumulator, AM/FM/PM, sweeps
                analysis.py    spectra, THD, SNR, spectrograms, sweep tracking
                modulation.py  Golay-MFSK, E8/Leech constellations, prime combs
  quantum/      grover.py      statevector search, optional Qiskit export
                bb84.py        QKD with eavesdropper, Shor-Preskill bound
  physics/      chladni.py     membrane and plate eigenmodes
                aharonov_bohm.py  AB phase, no-signalling, CHSH
  imaging/      image_freq.py  image statistics -> frequency signatures
  frequencies.py   provenance-tagged frequency database
  hardware.py      AD9833 control, mock and serial backends
  demo.py          end-to-end verification run
```

## The frequency database

Every entry carries a `source` and a `validation_status`. This is enforced at
construction time, not by convention:

```python
>>> FrequencyEntry(528.0, "miracle tone", "...", ValidationStatus.FOLKLORE,
...                source="a blog", therapeutic_claim="cures things")
ValueError: a therapeutic_claim requires peer_reviewed_refs
```

You cannot build an unsourced therapeutic claim. The dataclass refuses.

31 entries, 14 of which carry a mandatory warning:

```
MEASURED_PHYSICAL       5     real, measured, cited
PHYSIOLOGICAL_BAND      4     real band definitions
INSTRUMENT_CONVENTION   3     true by agreement (A440 etc.)
PATENTED                2     a patent exists; patents are not evidence
DERIVED_MATHEMATICAL    2     computed by this package, physically inert
UNDER_INVESTIGATION     1     40 Hz gamma — real papers, unsettled
HISTORICAL_CLAIM        3     claimed, never independently reproduced
FOLKLORE               10     modern invention with a known origin date
DISPROVEN               1     Rife 1604 kHz "BX virus"
```

Three specific corrections the database makes:

- **Rife 1604 kHz** is tagged `DISPROVEN`. No cancer virus of the described
  kind exists, and at 1604 kHz the wavelength in tissue is ~100 m — four
  orders of magnitude off anything that could resonate a 1 µm object.
- **Solfeggio frequencies** are tagged `FOLKLORE` with their actual origin:
  Joseph Puleo, 1999. They are not ancient. The Gregorian chant repertoire
  has no fixed pitch standard at all.
- **A440 vs A432**: the "Rockefeller conspiracy" claim is refuted by dates in
  the entry itself. 440 Hz was standardised in 1939 and published as ISO 16 in
  1955, by committees whose minutes are public.

`assert_not_medical()` raises on any entry whose status warrants it, so a
therapeutic pipeline cannot silently consume a historical claim.

## Hardware

`firmware/ad9833_vajra/` — AD9833 DDS driver, 0.093 Hz resolution at a 25 MHz
master clock, quadrature encoder, serial protocol. **SPI mode 2**: the AD9833
latches on the falling edge, and mode 0 silently produces garbage.

`hardware/BOM.md` — three tiers. Tier 1 is ~$55 and does the real work. Tier 3
(HV/plasma) is listed and **not recommended**, with the reasons. The BOM also
says what it deliberately excludes: a SQUID magnetometer needs liquid helium
and costs more than a car, and an NV-diamond magnetometer is ~$50k — neither
belongs in a parts list pretending to be buildable.

**`hardware/SAFETY.md` is not optional reading.** IEC 60479 thresholds, the
1 mA microcurrent ceiling (enforced in code — `Channel` raises above 1000 µA),
HV capacitor bleed-down, X-ray production above 10 kV, and FCC Part 15.

## Honest limitations

`docs/PHYSICS_AUDIT.md` section 9 lists what this project does **not**
implement and why. Short version:

- **No superluminal communication.** Forbidden by the no-communication
  theorem; the falsifying test is in this package and it passes.
- **No scalar-wave propagation claim.** The Aharonov–Bohm effect is real and
  implemented; "scalar waves" as a distinct longitudinal EM mode in vacuum is
  not the same thing and has no reproduced measurement. Quaternionic AB
  holonomy is implemented and tagged `THEORETICAL`.
- **No therapeutic claims.** Not one. This is not a medical device.
- **No frequency "resonantly destroys pathogens" mechanism.** The 1604 kHz
  wavelength argument above applies generally.
- **Sacred-geometry and Monster-group frequency maps are conventions**, clearly
  labelled as such. They are deterministic, reproducible, and physically
  arbitrary — a choice of parameterisation, not a discovery. `twin_prime_couplings`
  documents that carriers at p·f and (p+2)·f beat at exactly 2f for *every*
  twin pair, because the primes differ by 2. That is subtraction. It is not
  resonance, and it carries no information about the primes themselves.
- **Tesla 3-6-9** is a property of base-10 positional notation, documented as
  such in `tesla_369_sequence`.

## NOT A MEDICAL DEVICE

Nothing here diagnoses, treats, cures, or prevents any disease. Read
`hardware/SAFETY.md` before connecting anything to an amplifier, an electrode,
or a person.
