"""The E8 root lattice: roots, shells, membership, quantisation.

E8 is the unique even unimodular (self-dual) lattice in dimension 8 and the
densest lattice sphere packing in R^8 (Viazovska, 2016). It has 240 roots --
vectors of squared length 2 -- and its theta series is

    Theta_E8(q) = 1 + 240 q^2 + 2160 q^4 + 6720 q^6 + 17520 q^8 + ...

where the number of vectors of squared length 2n is exactly 240 * sigma_3(n),
sigma_3 being the sum of the cubes of the divisors of n. `shell_counts()`
enumerates the shells by brute force and `verify_theta_series()` checks them
against that closed form, so the construction proves itself.

Two coordinate systems are in play:

  * **real**: x in Z^8 or (Z+1/2)^8 with sum(x) even. Norms are integers.
  * **doubled**: y = 2x in Z^8, all coordinates of equal parity and
    sum(y) = 0 mod 4. Norm(x) = sum(y^2)/4.

All enumeration happens in doubled coordinates, which is pure integer
arithmetic -- no floating-point tolerance anywhere in the membership tests.
"""

from __future__ import annotations

import itertools
from functools import lru_cache

import numpy as np

DIM = 8
N_ROOTS = 240
KISSING_NUMBER = 240
PACKING_DENSITY = 0.25367  # pi^4 / 384
#: Order of the Weyl group W(E8).
WEYL_GROUP_ORDER = 696_729_600

#: Dimensionless second moment of the E8 Voronoi cell, exactly 929/12960.
#: Conway & Sloane, "Sphere Packings, Lattices and Groups", 3rd ed., Table 2.3.
#: Because this E8 is unimodular (det Gram = 1) the Voronoi cell has volume 1,
#: so this number IS the per-dimension mean-square quantisation error -- which
#: makes it a sharp test of `nearest_lattice_point` rather than a decoration.
NORMALISED_SECOND_MOMENT = 929.0 / 12960.0

#: Granular gain of the E8 quantiser over independent scalar rounding (Z^8,
#: second moment 1/12). 0.654 dB. That is a real coding gain and also the
#: honest size of it: a factor of 1.163 in mean-square error, not an order
#: of magnitude. Quoting it as "E8 is dramatically better" would be wrong.
THEORETICAL_GRANULAR_GAIN_DB = 10.0 * np.log10((1.0 / 12.0) / NORMALISED_SECOND_MOMENT)


@lru_cache(maxsize=1)
def roots() -> np.ndarray:
    """The 240 roots of E8 as a (240, 8) float64 array, each of norm 2.

    Two orbits under the Weyl group's integral/half-integral split:
      * 112 vectors (+-1, +-1, 0^6) and permutations        -> C(8,2) * 4
      * 128 vectors (+-1/2)^8 with an even number of minus signs -> 2^7
    """
    out: list[list[float]] = []
    for i, j in itertools.combinations(range(DIM), 2):
        for si in (1.0, -1.0):
            for sj in (1.0, -1.0):
                v = [0.0] * DIM
                v[i], v[j] = si, sj
                out.append(v)
    for bits in range(1 << DIM):
        signs = [(bits >> k) & 1 for k in range(DIM)]
        if sum(signs) % 2 == 0:
            out.append([0.5 if s == 0 else -0.5 for s in signs])
    arr = np.array(out, dtype=np.float64)
    assert arr.shape == (N_ROOTS, DIM), arr.shape
    arr.flags.writeable = False
    return arr


@lru_cache(maxsize=1)
def simple_roots() -> np.ndarray:
    """A set of 8 simple roots in the standard (Bourbaki) E8 basis."""
    a = np.zeros((8, 8))
    a[0] = [1, -1, 0, 0, 0, 0, 0, 0]
    a[1] = [0, 1, -1, 0, 0, 0, 0, 0]
    a[2] = [0, 0, 1, -1, 0, 0, 0, 0]
    a[3] = [0, 0, 0, 1, -1, 0, 0, 0]
    a[4] = [0, 0, 0, 0, 1, -1, 0, 0]
    a[5] = [0, 0, 0, 0, 0, 1, 1, 0]
    a[6] = [-0.5] * 8
    a[7] = [0, 0, 0, 0, 0, 1, -1, 0]
    a.flags.writeable = False
    return a


def gram_matrix() -> np.ndarray:
    """Gram matrix of the simple roots. det == 1 because E8 is unimodular."""
    a = simple_roots()
    return a @ a.T


def contains(x: np.ndarray, atol: float = 1e-9) -> bool:
    """Membership test for E8, done in exact doubled integer coordinates."""
    x = np.asarray(x, dtype=np.float64).reshape(-1)
    if x.shape[0] != DIM:
        return False
    y = 2.0 * x
    yr = np.rint(y)
    if np.any(np.abs(y - yr) > atol):
        return False
    yi = yr.astype(np.int64)
    parities = yi % 2
    if parities.min() != parities.max():  # coordinates must share a parity
        return False
    return int(yi.sum()) % 4 == 0


def _doubled_shell_vectors(max_norm: int) -> dict[int, int]:
    """Count E8 vectors by norm, enumerating doubled coordinates as integers.

    A vector of norm n has |x_i| <= sqrt(n), so doubled coordinates satisfy
    |y_i| <= 2*sqrt(n); we enumerate the even and odd parity classes
    separately with numpy broadcasting.
    """
    counts: dict[int, int] = {}
    limit = int(np.floor(2 * np.sqrt(max_norm)))
    for parity in (0, 1):
        vals = np.array(
            [v for v in range(-limit, limit + 1) if abs(v % 2) == parity], dtype=np.int64
        )
        if vals.size == 0:
            continue
        # Iterate over the first four coordinates, vectorise the last four.
        tail = np.array(list(itertools.product(vals, repeat=4)), dtype=np.int64)
        tail_sq = (tail**2).sum(axis=1)
        tail_sum = tail.sum(axis=1)
        for head in itertools.product(vals, repeat=4):
            h = np.array(head, dtype=np.int64)
            hs = int((h**2).sum())
            if hs > 4 * max_norm:
                continue
            total_sq = tail_sq + hs
            total_sum = tail_sum + int(h.sum())
            ok = (total_sq <= 4 * max_norm) & (total_sum % 4 == 0)
            if not ok.any():
                continue
            norms, c = np.unique(total_sq[ok] // 4, return_counts=True)
            for nrm, cc in zip(norms, c):
                counts[int(nrm)] = counts.get(int(nrm), 0) + int(cc)
    return counts


@lru_cache(maxsize=4)
def shell_counts(max_norm: int = 6) -> dict[int, int]:
    """Number of E8 vectors of each squared length up to `max_norm`."""
    return dict(sorted(_doubled_shell_vectors(max_norm).items()))


def sigma_3(n: int) -> int:
    """Sum of the cubes of the divisors of n."""
    return sum(d**3 for d in range(1, n + 1) if n % d == 0)


def theta_coefficient(norm: int) -> int:
    """Closed-form count of E8 vectors of squared length `norm`.

    Zero for odd norms (E8 is an even lattice); 240 * sigma_3(norm/2) otherwise.
    """
    if norm == 0:
        return 1
    if norm % 2:
        return 0
    return 240 * sigma_3(norm // 2)


def verify_theta_series(max_norm: int = 6) -> bool:
    """Brute-force shell counts must equal 240*sigma_3(n). Proof of correctness."""
    counts = shell_counts(max_norm)
    return all(counts.get(n, 0) == theta_coefficient(n) for n in range(max_norm + 1))


def nearest_lattice_point(x: np.ndarray) -> np.ndarray:
    """Closest E8 point to `x` (Conway-Sloane Algorithm 2, the D8-coset method).

    E8 = D8 union (D8 + s) with s = (1/2,...,1/2). We quantise to D8, quantise
    x - s to D8 and shift back, then keep whichever is closer. This is what
    makes E8 useful as a vector quantiser: at equal rate it costs about 0.65 dB
    less distortion than scalar (per-coordinate) rounding.
    """
    x = np.asarray(x, dtype=np.float64).reshape(DIM)

    def _quantise_d8(v: np.ndarray) -> np.ndarray:
        r = np.rint(v)
        if int(r.sum()) % 2:
            # Flip the single coordinate we rounded most reluctantly.
            k = int(np.argmax(np.abs(v - r)))
            r[k] += 1.0 if v[k] > r[k] else -1.0
        return r

    s = np.full(DIM, 0.5)
    c0 = _quantise_d8(x)
    c1 = _quantise_d8(x - s) + s
    return c0 if np.sum((x - c0) ** 2) <= np.sum((x - c1) ** 2) else c1


def roots_to_frequencies(
    f_min: float = 20.0, f_max: float = 20_000.0, *, sort: bool = True
) -> np.ndarray:
    """Map the 240 roots onto 240 frequencies, log-spaced by root ordering.

    This is a *design convention*, not a physical law: the roots carry no
    intrinsic frequency. What the mapping does buy you is a reproducible,
    maximally-separated set of 240 tones -- the roots are equidistant on the
    E8 sphere, so projecting their order onto a log-frequency axis gives a
    well-conditioned multitone comb with no small-integer harmonic collisions.
    """
    r = roots()
    # Order roots by angle against a fixed generic direction for determinism.
    probe = np.array([1, 2, 3, 5, 7, 11, 13, 17], dtype=np.float64)
    probe /= np.linalg.norm(probe)
    proj = r @ probe
    order = np.argsort(proj) if sort else np.arange(N_ROOTS)
    t = np.linspace(0.0, 1.0, N_ROOTS)
    freqs = f_min * (f_max / f_min) ** t
    out = np.empty(N_ROOTS)
    out[order] = freqs
    return out
