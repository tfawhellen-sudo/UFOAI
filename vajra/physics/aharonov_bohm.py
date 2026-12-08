"""Aharonov-Bohm phases, quaternionic extension, and explicit no-signalling tests.

This module exists because "scalar wave communication" needs to be separated
into the part that is real and the part that is not, with the separation
*computable* rather than asserted.

WHAT IS REAL AND MEASURED
-------------------------
The Aharonov-Bohm effect. A charged particle traversing a region with zero E
and zero B still acquires an observable phase determined by the potentials:

    magnetic:  delta_phi = (q / hbar) * closed-loop integral of A . dl
                         = q * Phi_enclosed / hbar
    electric:  delta_phi = -(q / hbar) * integral of V dt   (path difference)

Both are gauge-invariant *holonomies* -- the loop integral is invariant even
though A and V are not. The magnetic effect was confirmed definitively by
Tonomura et al. (1986) using toroidal magnets with superconducting shielding,
closing the field-leakage loophole. The electric scalar version with
time-dependent potentials is the subject of the user-cited arXiv:2212.03437
and related work. The phase shift is real, measurable, and implemented here.

WHAT IS NOT
-----------
Information transfer outside the light cone. Two distinct theorems block it:

  1. The AB phase is a holonomy around a loop the particle *actually
     traverses*. The potential configuration must already exist in the
     particle's past light cone. Changing the flux now cannot affect a
     particle that has already passed.

  2. The no-communication theorem. For *any* quantum state, entangled or not,
     a local operation by Alice leaves Bob's reduced density matrix exactly
     unchanged: rho_B = Tr_A(rho) is invariant under any unitary or
     measurement on A alone. This is not an empirical limitation that better
     engineering might overcome; it follows from the trace structure of
     quantum mechanics in two lines of algebra.

`no_signalling_test()` verifies (2) numerically to machine precision on a Bell
state, sweeping Alice's measurement basis and confirming Bob's marginal does
not budge. That is the falsification test for the superluminal claim, and it
is included so the claim can be checked rather than argued about.

QUATERNIONIC EXTENSION
----------------------
Quaternionic quantum mechanics (Finkelstein 1962; Adler 1995; the AB variant
in arXiv:1606.08486) replaces the complex phase with a unit quaternion, making
the holonomy non-Abelian so that ordered products no longer commute.
Implemented here and tagged THEORETICAL: no experiment has shown a deviation
from complex quantum mechanics, and existing bounds are tight. Worth
simulating; not worth believing yet.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ..algebra import quaternion as quat

# SI constants (CODATA 2018)
HBAR = 1.054_571_817e-34       # J s
ELECTRON_CHARGE = 1.602_176_634e-19  # C
#: Magnetic flux quantum h/2e, the superconducting flux quantum.
FLUX_QUANTUM_SC = 2.067_833_848e-15  # Wb
#: Single-electron flux period h/e -- the AB period for charge e.
FLUX_PERIOD_E = 4.135_667_696e-15    # Wb

PROVENANCE = {
    "magnetic_ab": "EXPERIMENTALLY_VERIFIED (Tonomura et al. 1986, PRL 56:792)",
    "electric_scalar_ab": "EXPERIMENTALLY_SUPPORTED (see arXiv:2212.03437 and refs)",
    "quaternionic_ab": "THEORETICAL -- no experimental confirmation; complex QM untested against it",
    "superluminal_signalling": "EXCLUDED by the no-communication theorem; see no_signalling_test()",
}


# ---------------------------------------------------------------------
# Real, measurable phases
# ---------------------------------------------------------------------


def magnetic_ab_phase(flux_weber: float, charge: float = ELECTRON_CHARGE) -> float:
    """AB phase in radians for enclosed magnetic flux. delta_phi = q*Phi/hbar.

    One full 2*pi fringe shift per h/q of flux -- 4.136e-15 Wb for an electron.
    """
    return float(charge * flux_weber / HBAR)


def flux_for_phase(phase_rad: float, charge: float = ELECTRON_CHARGE) -> float:
    """Inverse: flux needed for a target phase shift."""
    return float(phase_rad * HBAR / charge)


def electric_ab_phase(
    voltage: np.ndarray, dt: float, charge: float = ELECTRON_CHARGE
) -> float:
    """Scalar-potential AB phase from a time-dependent potential difference.

    delta_phi = -(q/hbar) * integral V(t) dt, trapezoidally integrated over the
    sampled waveform. This is the quantity the electric scalar AB experiments
    measure: a phase shift accumulated in a region with no electric field,
    because the potential is spatially uniform where the particle travels.
    """
    v = np.asarray(voltage, dtype=np.float64)
    integral = float(np.trapezoid(v, dx=dt)) if hasattr(np, "trapezoid") else float(np.trapz(v, dx=dt))
    return float(-charge * integral / HBAR)


def observable_phase(phase_rad: float) -> dict[str, float]:
    """Split a raw accumulated phase into what is actually measurable.

    Interferometry measures phase only modulo 2*pi. A 1 microvolt potential
    held for 1 millisecond accumulates ~1.5e6 rad -- about 242,000 full
    fringes -- so the raw number is not the observable; the residue is. This
    is precisely why electric scalar AB experiments are hard: you need either
    very small V*t products or interferometric stability across an enormous
    fringe count.
    """
    return {
        "raw_phase_rad": float(phase_rad),
        "observable_phase_rad": float(phase_rad % (2.0 * np.pi)),
        "full_fringes": float(abs(phase_rad) / (2.0 * np.pi)),
        "fringe_fraction": fringe_shift_fraction(phase_rad),
    }


def two_slit_pattern(
    screen_positions: np.ndarray,
    *,
    wavelength: float = 5e-12,
    slit_separation: float = 1e-6,
    screen_distance: float = 1.0,
    ab_phase: float = 0.0,
) -> np.ndarray:
    """Two-path interference intensity with an added AB phase.

    I(x) = 2*(1 + cos(k*d*x/L + delta_phi)). The AB phase translates the whole
    fringe pattern laterally without changing its visibility -- the signature
    that distinguishes it from a classical force, which would blur or deflect
    the envelope instead.
    """
    x = np.asarray(screen_positions, dtype=np.float64)
    k = 2.0 * np.pi / wavelength
    delta = k * slit_separation * x / screen_distance + ab_phase
    return 2.0 * (1.0 + np.cos(delta))


def fringe_shift_fraction(ab_phase: float) -> float:
    """AB phase expressed as a fraction of one fringe period."""
    return float((ab_phase / (2.0 * np.pi)) % 1.0)


# ---------------------------------------------------------------------
# Quaternionic (non-Abelian) extension -- THEORETICAL
# ---------------------------------------------------------------------


def quaternionic_ab_holonomy(
    generators: np.ndarray, couplings: np.ndarray
) -> np.ndarray:
    """Ordered product of quaternionic phase factors along a path.

    Each segment contributes exp(theta_i * n_i) with n_i a pure unit
    quaternion. Because quaternion multiplication is non-commutative, the
    holonomy depends on segment *order* -- the non-Abelian feature that
    distinguishes this from the complex AB phase, where only the total flux
    matters.

    THEORETICAL. Returns a unit quaternion.
    """
    gens = np.asarray(generators, dtype=np.float64).reshape(-1, 3)
    cs = np.asarray(couplings, dtype=np.float64).reshape(-1)
    if gens.shape[0] != cs.shape[0]:
        raise ValueError("one coupling per generator required")
    h = quat.IDENTITY.copy()
    for g, c in zip(gens, cs):
        axis = g / np.linalg.norm(g)
        h = quat.multiply(h, quat.from_axis_angle(axis, 2.0 * c))
    return quat.normalize(h)


def quaternionic_path_order_matters(seed: int = 0) -> dict[str, object]:
    """Demonstrate order dependence of the quaternionic holonomy.

    In complex QM the AB phase is a sum, so order is irrelevant. Here,
    reversing the segment order gives a different holonomy -- which is the
    whole (speculative) content of the quaternionic extension.
    """
    rng = np.random.default_rng(seed)
    gens = rng.normal(size=(4, 3))
    cs = rng.uniform(0.2, 1.2, 4)
    fwd = quaternionic_ab_holonomy(gens, cs)
    rev = quaternionic_ab_holonomy(gens[::-1], cs[::-1])
    return {
        "forward": fwd.tolist(),
        "reversed": rev.tolist(),
        "differ": bool(not np.allclose(fwd, rev, atol=1e-9)),
        "angular_difference_rad": float(
            2.0 * np.arccos(np.clip(abs(float(np.dot(fwd, rev))), -1.0, 1.0))
        ),
        "provenance": PROVENANCE["quaternionic_ab"],
    }


# ---------------------------------------------------------------------
# The null test: no superluminal signalling
# ---------------------------------------------------------------------


def _bell_state() -> np.ndarray:
    """|Phi+> = (|00> + |11>)/sqrt(2), as a 4-vector in the computational basis."""
    psi = np.zeros(4, dtype=np.complex128)
    psi[0] = psi[3] = 1.0 / np.sqrt(2.0)
    return psi


def _measurement_projectors(theta: float) -> tuple[np.ndarray, np.ndarray]:
    """Rank-1 projectors for a qubit measured along an axis at angle theta."""
    v0 = np.array([np.cos(theta / 2), np.sin(theta / 2)], dtype=np.complex128)
    v1 = np.array([-np.sin(theta / 2), np.cos(theta / 2)], dtype=np.complex128)
    return np.outer(v0, v0.conj()), np.outer(v1, v1.conj())


def bob_marginal(alice_theta: float) -> np.ndarray:
    """Bob's outcome probabilities when Alice measures at angle `alice_theta`.

    Computed by explicitly applying Alice's measurement, summing over her
    (unknown-to-Bob) outcomes, and reducing. Must be (0.5, 0.5) for every
    `alice_theta` -- that invariance *is* the no-communication theorem.
    """
    psi = _bell_state().reshape(2, 2)
    p0, p1 = _measurement_projectors(alice_theta)
    rho_b = np.zeros((2, 2), dtype=np.complex128)
    for proj in (p0, p1):
        # Alice's outcome occurs with some probability; the post-measurement
        # state for Bob, averaged over Alice's outcomes, is what Bob sees.
        collapsed = proj @ psi            # apply on Alice's index
        rho_b += collapsed.conj().T @ collapsed
    return np.real(np.diag(rho_b))


def no_signalling_test(n_angles: int = 64) -> dict[str, object]:
    """Sweep Alice's basis; verify Bob's marginal never changes.

    This is the computational falsification test for superluminal signalling
    via entanglement. If Bob's distribution varied with Alice's free choice,
    faster-than-light communication would follow immediately. It does not
    vary -- here, to machine precision.
    """
    thetas = np.linspace(0.0, 2.0 * np.pi, n_angles)
    marginals = np.array([bob_marginal(t) for t in thetas])
    spread = float(np.abs(marginals - marginals[0]).max())
    return {
        "alice_angles_tested": n_angles,
        "bob_marginal_first": marginals[0].tolist(),
        "max_deviation_across_all_angles": spread,
        "bob_marginal_is_invariant": bool(spread < 1e-12),
        "conclusion": (
            "Bob's outcome distribution is independent of Alice's basis choice "
            "to machine precision. No information crosses the channel. "
            "Correlations become visible only after the two records are "
            "compared over a classical (light-speed-limited) link."
        ),
        "provenance": PROVENANCE["superluminal_signalling"],
    }


#: Optimal CHSH measurement angles for the Bell state used here, giving the
#: Tsirelson maximum S = 2*sqrt(2).
CHSH_OPTIMAL_ANGLES = (0.0, np.pi / 2, np.pi / 4, 3 * np.pi / 4)


def chsh_correlation(a1: float, a2: float, b1: float, b2: float) -> float:
    """CHSH parameter S for a Bell state at four measurement angles.

    Real entanglement is demonstrated by S > 2 (Tsirelson bound 2*sqrt(2) at
    the optimal angles). Note what this shows and does not show: nonlocal
    *correlation*, not nonlocal *signalling*. The same state that violates
    Bell's inequality still has a perfectly flat marginal for Bob.
    """
    def e(ta: float, tb: float) -> float:
        return float(-np.cos(ta - tb))
    return abs(e(a1, b1) - e(a1, b2) + e(a2, b1) + e(a2, b2))


def entanglement_summary() -> dict[str, object]:
    """Both facts side by side: strong correlation, zero signalling."""
    opt = chsh_correlation(*CHSH_OPTIMAL_ANGLES)
    ns = no_signalling_test(32)
    return {
        "chsh_S": opt,
        "classical_bound": 2.0,
        "tsirelson_bound": float(2 * np.sqrt(2)),
        "violates_bell_inequality": bool(opt > 2.0 + 1e-9),
        "bob_marginal_invariant": ns["bob_marginal_is_invariant"],
        "interpretation": (
            "S > 2 confirms genuine quantum nonlocal correlation. Bob's flat "
            "marginal confirms no usable channel. Both are true at once; this "
            "is the standard and well-tested situation, not a paradox."
        ),
    }
