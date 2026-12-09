# UFOAI / VAJRA-QUANTUM

Two systems in one repo:

- **`scraper/ pipeline/ rag/ ui/`** — UFO/UAP document collection and local RAG.
- **`vajra/`** — frequency synthesis, lattice coding, and the physics around them.
  210 tests. See `vajra/README.md`.

## The governing rule

**Build the apparatus, don't assert the outcome.**

Every claim this repo makes must be one of:

1. **Verified** — against a closed form, an independent method, or a published
   constant. State the measured number.
2. **Tagged** — explicitly marked unverified at the point of use, in code, where
   a caller will see it.
3. **Declined** — listed in `docs/PHYSICS_AUDIT.md` §9 with the reason.

There is no fourth option. "Plausible" is not a category. If a thing has no
defined observable, it goes in §9 and we say so.

## The verification gate

No claim reaches a README, a commit message, a docstring, or the user until it
has a number attached and that number came from a run you actually did in this
session. Not from memory, not from the last session, not from what the code
"should" produce.

Two specific failure modes this project has already hit, both caught:

- **A loose test passing for the wrong reason.** `test_quantiser_beats_scalar_rounding`
  asserted `0.55 < gain < 0.75` dB — which a subtly wrong decoder passes. The fix
  was to check absolute MSE against the published Voronoi second moment
  929/12960. Prefer a test that pins an absolute constant over one that
  checks a direction.
- **Sampling where exhaustion is affordable.** Golay error correction was 300
  random trials. The code is linear, so the syndrome depends only on the error:
  all 2325 patterns of weight ≤3 is a *complete proof* and runs in 0.3 s. If the
  space is enumerable, enumerate it.

Corollary: **report the failures too.** The Golay-MFSK table in `vajra/README.md`
records that at −12 dB the code makes things *worse*. A claims table with no
losses in it is marketing, not measurement.

## Safety invariants (non-negotiable)

- `vajra/frequencies.py` — a `FrequencyEntry` with a `therapeutic_claim` and no
  `peer_reviewed_refs` **raises at construction**. Never weaken this to a
  warning.
- `vajra/dsp/synth.py` — `Channel` raises above 1000 µA. Never raise the ceiling.
- Nothing in this repo is a medical device. No therapeutic claims, anywhere,
  including in docstrings and commit messages.
- `hardware/SAFETY.md` governs anything touching an amplifier or an electrode.

## Working rules

- Run `python -m pytest tests/ -q` before claiming anything works.
- `python -m vajra.demo` recomputes every headline number live. If the README and
  the demo disagree, the demo is right and the README is stale.
- Pure NumPy. `qiskit` and `pyserial` are optional and must never be imported at
  module load.
- No PRs unless explicitly asked.
- Development branch: `claude/vajra-quantum-master-2p5wth`.

## Routing

`.claude/agents/vajra-coordinator.md` is the dispatcher. For any non-trivial
task, read it first — it owns the decision of which specialist runs and in what
order, and it enforces the verification gate above.

Specialists: `lattice-mathematician`, `dsp-engineer`, `physics-auditor`,
`provenance-archivist`, `hardware-engineer`, `primary-source-researcher`.

`physics-auditor` has **veto**. Any claim headed outward passes through it.
