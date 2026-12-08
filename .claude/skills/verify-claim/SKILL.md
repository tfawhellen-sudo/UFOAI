---
name: verify-claim
description: Use before writing any claim into a README, commit message, docstring, or reply to the user — and before saying work is done, fixed, or passing. Converts a claim into a measurement with a number attached, or sends it to PHYSICS_AUDIT.md section 9. Use whenever you are about to state a result you have not measured in this session.
---

# Verify a claim

A claim without a number measured in **this session** does not go out. Not from
memory, not from a previous session, not from what the code should produce.

## 1. Classify it

| Category | Condition | Action |
|---|---|---|
| **Verified** | has a closed form, independent method, or published constant | measure it, quote the number |
| **Tagged** | real but unverified | mark it in code, where a caller sees it |
| **Declined** | no defined observable | `docs/PHYSICS_AUDIT.md` §9, with the reason |

There is no fourth category. "Plausible" is not one.

## 2. Find the sharpest available check

Ranked. Use the highest one the object admits:

1. **A published absolute constant.** Best. E8's quantiser is checked against
   the Voronoi second moment 929/12960 — measured 0.5737 against 0.5735
   predicted. Only a decoder that finds the true nearest point lands there.
2. **Exhaustion.** Compute the size of the space first. Under ~10⁶ cheap
   operations, enumerate it: all 2325 Golay patterns of weight ≤3 is a proof,
   and it runs in 0.3 s.
3. **An exact discrete solution.** Chladni matches the exact discrete Laplacian
   spectrum to 5.6e-14 *before* any continuum comparison.
4. **Two independent methods.** FFT and zero-crossing fail differently, so
   their agreement is informative.
5. **Convergence order.** Error ratio 3.81, 3.90 per grid halving confirms O(h²).
6. **A direction only** (`gain > 0`). Weakest. A subtly wrong implementation
   passes these. Use only when nothing above is available, and say so.

## 3. Red flags in your own test

- Asserts a range wide enough that a wrong implementation passes → find the absolute constant.
- Samples a space you could have enumerated → enumerate it.
- Generation and validation share a code path → the function agrees with itself, which proves nothing.
- A tolerance you loosened without a comment → indistinguishable from a covered-up bug. Explain it or fix it.
- Compares two things that are both zero → the `0.0 < 0.0` trap. Probe where the effect actually lives.
- A threshold you guessed → measure first, then write the bound.

## 4. State the size of the win

Quote the ratio alongside the headline figure. E8's 0.654 dB is a factor of
1.163 in MSE — real, worth having, and not an order of magnitude.

## 5. Find where it reverses

Every gain has a regime where it stops working. Find it and publish it.
Golay-MFSK gives 4.4× fewer errors at −6 dB and is **worse than uncoded** at
−12 dB. That row stays in the table.

## 6. Before you report

- [ ] Number attached, measured this session
- [ ] Sharpest available check used, per the ranking above
- [ ] `python -m pytest tests/ -q` run, count known
- [ ] Failure regime stated
- [ ] Nothing asserts a therapeutic effect
- [ ] If declined: §9 updated with what observable is missing and what would change the ruling

If you cannot tick these, say what you measured and what you did not. Reporting
an unverified claim as verified is the only unrecoverable failure here.
