# VAJRA-QUANTUM — verified results

Reference for what is measured and what is not. Every figure here came from a
run of `python -m vajra.demo` or `python -m pytest tests/ -q` (210 tests).

**Use this file to know what has already been established — not as a substitute
for measuring. A number quoted from this file is a number from a previous
session. If a claim is going out, re-derive it.**

## Mathematics — theorems, verified rather than asserted

| Object | Check | Result |
|---|---|---|
| Golay G24 | full weight enumerator, all 4096 codewords | `{0:1, 8:759, 12:2576, 16:759, 24:1}` — the unique G24 spectrum |
| G24 3-error correction | **exhaustive**: all 2325 patterns of weight ≤3, two codewords | 4650/4650 decodes correct |
| G24 4-error detection | **exhaustive**: all 10,626 weight-4 patterns | 0 silently miscorrected |
| G24 octads | every 5-subset of 24 in exactly one octad | 759 octads, Steiner S(5,8,24) |
| E8 roots | explicit construction | 240 roots, all norm 2 |
| E8 unimodularity | Gram determinant | 1.000000 |
| E8 theta series | shell counts to norm 8 | 240, 2160, 6720, 17520 = 240·σ₃(n), exact |
| E8 quantiser | total MSE vs published second moment 8·929/12960 | 0.5722 vs 0.5735 predicted (0.22%) |
| E8 granular gain | vs 10·log₁₀((1/12)/G) | 0.657 dB measured, 0.654 dB theory |
| Leech kissing number | enumerate minimal vectors by shape | 196,560 in {1104, 97152, 98304} |
| Leech membership | independently derived predicate on every vector | 196,560/196,560 |
| Octonions | norm multiplicativity, both alternative laws, Moufang | all hold; associator max 51.2 → **non-associative** |

The E8 second moment is the sharpest test in the package. E8 as built is
unimodular, so the Voronoi cell has volume 1 and the dimensionless second
moment **929/12960 = 0.0716821** *is* the per-dimension MSE. Only a quantiser
that finds the true nearest point lands on it.

**State the size of a win honestly.** 0.654 dB is a factor of 1.163 in
mean-square error. Real, worth having, not an order of magnitude.

## Synthesis — commanded vs measured

| Commanded | FFT | Zero-crossing | THD |
|---|---|---|---|
| 50 Hz | 50.000 | 50.000 | 8.9e-10 |
| 440 Hz | 440.000 | 440.000 | 1.1e-11 |
| 1234.5 Hz | 1234.500 | 1234.500 | 8.0e-11 |
| 10000 Hz | 10000.000 | 10000.000 | 2.1e-14 |

Two independent methods, because they fail differently. Band-limited synthesis
drops alias energy fraction from 0.171 to 7.7e-18.

AD9833 resolution at 25 MHz: **0.0931323 Hz**. 3.1 MHz is achievable as
3100000.042468 Hz, error +0.042468 Hz. Report achievable and error, never echo
the request back.

## Golay-MFSK — the one scheme with a real engineering win

24 orthogonal tone slots, each an exact integer multiple of 1/symbol_duration.
500 symbols/point = 6000 payload bits. **Counts shown because a ratio of two
small counts is not a measurement.**

| SNR | coded BER (errors) | uncoded BER (errors) | verdict |
|---|---|---|---|
| −12 dB | 0.34650 (2079) | 0.33883 (2033) | below threshold — code HURTS |
| −9 dB | 0.09583 (575) | 0.12467 (748) | 1.3× ± 0.1 fewer |
| −6 dB | 0.00433 (26) | 0.03150 (189) | 7.3× ± 1.5 fewer |
| −3 dB | 0.00000 (0) | 0.00233 (14) | code fixes every error |

At a larger sample (36,000 payload bits) the −6 dB figure is **10.6× ± 1.0**
(114 vs 1203 errors). The ratio read 7.5×, 13.8× and 21.7× across runs
differing only in sample size — that is why counts are mandatory.

### Where it reverses, and why

At −12 dB, coded is **worse** at 3.9σ (0.336 vs 0.328, three seeds × 36,000
bits, same direction every seed). Mechanism:

| SNR | raw slot errors/symbol | within capacity of 3 |
|---|---|---|
| −12 dB | 7.62 | **15.5%** |
| −9 dB | 3.05 | 66.5% |
| −6 dB | 0.68 | 98.0% |
| −3 dB | 0.06 | 100% |

G24 corrects 3 errors. At −12 dB the channel delivers 7.6, so 84.5% of symbols
are outside the correcting radius — and a bounded-distance decoder past its
radius finds the *nearest* codeword, which is the wrong one, then writes 12
confident payload bits worse than the raw bits. Every code has this threshold.

### A bug worth remembering

`hard_decide` originally inferred its threshold from the *spread* of the 24 slot
energies (an Otsu split). G24 contains the all-ones vector — when every slot is
on, every slot carries identical energy, so there is no spread, and the split
fell through flat noise returning a scrambled symbol. Exactly 1 message in
4096; a 100-symbol sample finds it ~2% of the time.

On-off keying has **no self-referencing amplitude scale** when all-on and
all-off are both legal codewords. The reference must come from outside the
data. Fix: the unused integer bins carry zero signal (exact orthogonality), so
they give a free noise probe; threshold at `sqrt(noise_floor × peak)`. Result:
0 failures over all 4096 codewords, −6 dB BER 0.01146 → 0.00317.

## Quantum

- Grover, N=1024: found in **24 oracle calls** vs ~512 classical. P(success)
  0.998457 simulated, 0.998457 closed form.
- **Not monotone**: at 2× optimal iterations P collapses to 0.012. Overshoot is
  real.
- BB84 intercept-resend: QBER **0.2445** vs 0.25 theory, 100% of sessions
  detected. Shor–Preskill key rate 1.0000 clean → 0.0000 attacked.

## Physics

- Chladni vs **exact discrete** Laplacian spectrum: max relative error
  **5.6e-14**. Then vs continuum: 3.3e-3, with error ratio 3.81, 3.90 per grid
  halving → O(h²). Check the discrete case first; it is the sharp one.
- Aharonov–Bohm period: exactly 2π at one flux quantum (h/e = 4.1357e-15 Wb).
- Electric scalar AB, 1 µV × 1 ms: 241,799 full fringes, observable residue
  0.4753 rad. Only the residue mod 2π is measurable — report both.

### The central null result

```
CHSH S                           : 2.828427   (= 2√2, Tsirelson bound)
Bell inequality violated         : True
Bob's marginal across 64 settings: deviation 1.67e-16
usable as a channel              : False
```

Both true at once. The correlation is maximally nonlocal — quantum mechanics
genuinely beats every classical model — **and** Bob's marginal is invariant to
everything Alice does, to floating-point zero. Nonlocality is real; a channel
is not. Any superluminal-signalling device must get past 1.67e-16 first.

## Frequency database

31 entries, 14 carrying a mandatory warning.

| Status | Count | Means |
|---|---|---|
| MEASURED_PHYSICAL | 5 | measured, cited, reproducible |
| PHYSIOLOGICAL_BAND | 4 | a real band definition |
| INSTRUMENT_CONVENTION | 3 | true by agreement, not by nature |
| PATENTED | 2 | a patent exists — **patents are not evidence** |
| DERIVED_MATHEMATICAL | 2 | computed here, physically inert |
| UNDER_INVESTIGATION | 1 | real papers, genuinely unsettled |
| HISTORICAL_CLAIM | 3 | claimed, never independently reproduced |
| FOLKLORE | 10 | modern invention, origin date known |
| DISPROVEN | 1 | tested and failed |

A healthy database has a large FOLKLORE column — it means tagging is honest
rather than promotional.

## Image → frequency

Light sits ~35 octaves above audio:

| Colour | Wavelength | Frequency | After octave reduction |
|---|---|---|---|
| red | 650 nm | 4.612e14 Hz | 13423.2 Hz (35 halvings) |
| green | 530 nm | 5.656e14 Hz | 16462.5 Hz (35 halvings) |
| violet | 410 nm | 7.312e14 Hz | 10640.4 Hz (36 halvings) |

`octave_reduce` halts as soon as the value is in band, so it does not return to
the seed — what holds is `f · 2**n == original`. Deterministic, reproducible,
and asserting nothing physical or biological.
