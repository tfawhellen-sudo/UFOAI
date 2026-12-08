"""BB84 quantum key distribution, simulated at the measurement-statistics level.

Bennett & Brassard (1984). Alice encodes random bits in randomly chosen
conjugate bases (rectilinear + / diagonal x); Bob measures in his own random
bases; they publicly compare basis choices and keep only the positions where
they agree (sifting, which discards about half). A fraction of the sifted key
is sacrificed to estimate the quantum bit error rate.

The security property is specific and worth stating exactly: BB84 does not
make eavesdropping impossible, it makes eavesdropping *detectable*. An
intercept-resend eavesdropper must guess a basis, and guesses wrong half the
time; when wrong, the resent qubit is uncorrelated with Alice's bit, so Bob
disagrees half of those times. Expected QBER contribution is therefore
0.5 * 0.5 = 25%. That is the number this simulation reproduces, and the
reason the standard abort threshold sits around 11% -- above that, no provably
secure key can be distilled.

This module simulates the protocol's classical statistics exactly. It does not
simulate decoherence in a physical channel, and it is not a cryptographic
implementation -- do not use the output as a real key.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

RECTILINEAR = 0
DIAGONAL = 1

#: Above this sifted-key error rate, abort: an eavesdropper may hold enough
#: information that privacy amplification cannot remove it. The 11% figure is
#: the one-way-postprocessing bound for BB84 (Shor-Preskill, 2000).
ABORT_QBER = 0.11

#: Expected QBER introduced by a full intercept-resend attack.
INTERCEPT_RESEND_QBER = 0.25


@dataclass
class BB84Result:
    """Everything the two parties learn, plus ground truth for analysis."""

    n_pulses: int
    sifted_length: int
    qber: float
    final_key: np.ndarray
    eavesdropper_present: bool
    eve_information_bits: int
    aborted: bool
    channel_error_rate: float
    detail: dict[str, object] = field(default_factory=dict)

    @property
    def sifting_ratio(self) -> float:
        return self.sifted_length / self.n_pulses if self.n_pulses else 0.0

    def __repr__(self) -> str:  # pragma: no cover - display only
        return (
            f"BB84Result(n_pulses={self.n_pulses}, sifted={self.sifted_length}, "
            f"qber={self.qber:.4f}, aborted={self.aborted}, "
            f"eve={self.eavesdropper_present})"
        )


def _measure(bit: np.ndarray, prep_basis: np.ndarray, meas_basis: np.ndarray,
             rng: np.random.Generator) -> np.ndarray:
    """Outcome of measuring a BB84 qubit.

    Matching bases give the prepared bit deterministically. Mismatched bases
    give a uniformly random outcome -- this is the whole physical content of
    the protocol, and it is where the security comes from.
    """
    match = prep_basis == meas_basis
    random_bits = rng.integers(0, 2, bit.shape[0])
    return np.where(match, bit, random_bits)


def run(
    n_pulses: int = 4096,
    *,
    eavesdropper: bool = False,
    channel_error_rate: float = 0.0,
    disclose_fraction: float = 0.5,
    seed: int | None = 0,
) -> BB84Result:
    """Simulate one BB84 session.

    Parameters
    ----------
    n_pulses
        Number of qubits Alice sends.
    eavesdropper
        Insert a full intercept-resend Eve.
    channel_error_rate
        Probability that an otherwise-correct sifted bit flips, modelling
        detector noise and channel imperfection. Real links have a few percent
        even with no attacker, which is why the abort threshold is not zero.
    disclose_fraction
        Fraction of the sifted key publicly compared to estimate QBER. These
        bits are then discarded -- they are burned, not reused.
    """
    rng = np.random.default_rng(seed)

    alice_bits = rng.integers(0, 2, n_pulses)
    alice_bases = rng.integers(0, 2, n_pulses)
    bob_bases = rng.integers(0, 2, n_pulses)

    eve_info = 0
    if eavesdropper:
        eve_bases = rng.integers(0, 2, n_pulses)
        eve_results = _measure(alice_bits, alice_bases, eve_bases, rng)
        # Eve resends in her own basis; Bob now effectively receives Eve's state.
        bob_results = _measure(eve_results, eve_bases, bob_bases, rng)
        # Eve learns a bit reliably only where her basis matched Alice's.
        eve_info = int((eve_bases == alice_bases).sum())
    else:
        bob_results = _measure(alice_bits, alice_bases, bob_bases, rng)

    # --- sifting: keep positions where Alice and Bob chose the same basis ---
    keep = alice_bases == bob_bases
    a_sift = alice_bits[keep]
    b_sift = bob_results[keep]

    # --- channel noise on the sifted key ---
    if channel_error_rate > 0:
        flips = rng.random(b_sift.shape[0]) < channel_error_rate
        b_sift = np.where(flips, 1 - b_sift, b_sift)

    sifted_len = a_sift.shape[0]
    if sifted_len == 0:
        return BB84Result(n_pulses, 0, float("nan"), np.array([], dtype=int),
                          eavesdropper, eve_info, True, channel_error_rate)

    # --- parameter estimation on a disclosed subset ---
    n_disclose = max(1, int(sifted_len * disclose_fraction))
    idx = rng.permutation(sifted_len)
    check, keepidx = idx[:n_disclose], idx[n_disclose:]
    qber = float((a_sift[check] != b_sift[check]).mean())

    aborted = qber > ABORT_QBER
    final = np.array([], dtype=int) if aborted else a_sift[keepidx]

    return BB84Result(
        n_pulses=n_pulses,
        sifted_length=sifted_len,
        qber=qber,
        final_key=final,
        eavesdropper_present=eavesdropper,
        eve_information_bits=eve_info,
        aborted=aborted,
        channel_error_rate=channel_error_rate,
        detail={
            "disclosed_bits": n_disclose,
            "retained_bits": int(final.shape[0]),
            "residual_mismatch": float((a_sift[keepidx] != b_sift[keepidx]).mean())
            if keepidx.size else float("nan"),
        },
    )


def binary_entropy(p: float) -> float:
    """h(p) = -p log2 p - (1-p) log2(1-p)."""
    if p <= 0.0 or p >= 1.0:
        return 0.0
    return float(-p * np.log2(p) - (1 - p) * np.log2(1 - p))


def secure_key_rate(qber: float) -> float:
    """Asymptotic secret-key fraction per sifted bit: 1 - 2h(QBER).

    The Shor-Preskill bound. It hits zero at QBER = 11%, which is exactly why
    ABORT_QBER is set there -- beyond it the formula is negative and no secret
    key can be extracted no matter how much postprocessing you do.
    """
    r = 1.0 - 2.0 * binary_entropy(qber)
    return max(0.0, r)


def detection_study(
    n_pulses: int = 8192, trials: int = 8, *, seed: int = 0
) -> dict[str, object]:
    """Measure whether BB84 actually catches the eavesdropper it claims to.

    Returns mean QBER with and without Eve, and the detection rate at the
    standard threshold. This is the module's own falsification test: if the
    simulated QBER under attack were not near 25%, the implementation is wrong.
    """
    clean_q, eve_q, caught = [], [], 0
    for t in range(trials):
        c = run(n_pulses, eavesdropper=False, seed=seed + t)
        e = run(n_pulses, eavesdropper=True, seed=seed + 1000 + t)
        clean_q.append(c.qber)
        eve_q.append(e.qber)
        caught += int(e.aborted)
    return {
        "mean_qber_clean": float(np.mean(clean_q)),
        "mean_qber_with_eve": float(np.mean(eve_q)),
        "expected_qber_with_eve": INTERCEPT_RESEND_QBER,
        "detection_rate": caught / trials,
        "abort_threshold": ABORT_QBER,
        "secure_key_rate_clean": secure_key_rate(float(np.mean(clean_q))),
        "secure_key_rate_with_eve": secure_key_rate(float(np.mean(eve_q))),
    }
