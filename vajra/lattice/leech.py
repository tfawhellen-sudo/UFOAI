"""The Leech lattice Lambda_24: minimal vectors, membership, deep holes.

Lambda_24 is the unique even unimodular lattice in dimension 24 with no roots
(no vectors of norm 2), and the densest lattice sphere packing in R^24
(Cohn-Kumar-Miller-Radchenko-Viazovska, 2017). Its automorphism group is the
Conway group Co_0 of order 8,315,553,613,086,720,000; the quotient
Co_1 = Co_0 / {+-1} is sporadic simple, and the whole chain Co_0 -> M24 ->
G24 is why the Golay code sits underneath this module.

Coordinates
-----------
We use the standard *integer* model: Lambda_24 lives inside Z^24, scaled so
that the minimal norm is 32 (divide by sqrt(8) for the unit-minimal-norm
version). A vector x in Z^24 belongs to the lattice iff

  1. all coordinates share a parity m = x_i mod 2
  2. { i : x_i = m + 2  (mod 4) } is a codeword of the extended Golay code
  3. sum(x_i) = 4m  (mod 8)

The 196,560 minimal vectors fall into exactly three shape classes, and this
module builds each one explicitly rather than by search:

  shape              construction                              count
  (+-4^2, 0^22)      any 2 of 24 positions, any signs          1,104
  (+-2^8, 0^16)      an octad, even number of minus signs     97,152
  (+-3, +-1^23)      position of the 3, times a Golay word    98,304
                                                            --------
                                                            196,560

`verify_minimal_vectors()` checks the count, the norm of every vector, and
that every vector independently satisfies `contains()`. The generator and the
predicate are written from different definitions, so agreement between them is
a real cross-check and not a tautology.
"""

from __future__ import annotations

import itertools
from functools import lru_cache

import numpy as np

from . import golay

DIM = 24
MINIMAL_NORM = 32  # in the integer model; 4 after dividing coordinates by sqrt(8)
KISSING_NUMBER = 196_560
PACKING_DENSITY = 0.001930  # pi^12 / 12!
CONWAY_GROUP_ORDER = 8_315_553_613_086_720_000
CO1_ORDER = CONWAY_GROUP_ORDER // 2
M24_ORDER = 244_823_040

SHAPE_COUNTS = {"4^2": 1_104, "2^8": 97_152, "3_1^23": 98_304}


def contains(x: np.ndarray) -> bool:
    """Exact integer membership test in the integer model of Lambda_24."""
    x = np.asarray(x)
    if x.shape != (DIM,):
        return False
    xi = np.rint(x).astype(np.int64)
    if not np.array_equal(xi, x):
        return False
    par = xi % 2
    if par.min() != par.max():
        return False
    m = int(par[0])
    # Condition 2: the "congruent to m+2 mod 4" support must be a Golay codeword.
    support = ((xi - (m + 2)) % 4 == 0).astype(np.uint8)
    if not golay.is_codeword(support):
        return False
    # Condition 3.
    return int(xi.sum() - 4 * m) % 8 == 0


def _shape_4_4() -> np.ndarray:
    """1,104 vectors of shape (+-4, +-4, 0^22)."""
    out = []
    for i, j in itertools.combinations(range(DIM), 2):
        for si in (4, -4):
            for sj in (4, -4):
                v = np.zeros(DIM, dtype=np.int64)
                v[i], v[j] = si, sj
                out.append(v)
    return np.array(out, dtype=np.int64)


def _shape_2_8() -> np.ndarray:
    """97,152 vectors of shape (+-2^8, 0^16) supported on a Golay octad.

    The sum condition forces an even number of minus signs, leaving
    2^7 = 128 sign patterns per octad.
    """
    oct_ = golay.octads()
    out = np.zeros((oct_.shape[0] * 128, DIM), dtype=np.int64)
    row = 0
    for o in oct_:
        pos = np.flatnonzero(o)
        for bits in range(1 << 8):
            if bin(bits).count("1") % 2:
                continue
            v = np.zeros(DIM, dtype=np.int64)
            signs = np.array([-2 if (bits >> k) & 1 else 2 for k in range(8)], dtype=np.int64)
            v[pos] = signs
            out[row] = v
            row += 1
    assert row == out.shape[0], (row, out.shape)
    return out


def _shape_3_1() -> np.ndarray:
    """98,304 vectors of shape (+-3, +-1^23), one per (position, Golay word).

    For a codeword c and a chosen position j, condition 2 forces
    x_i in {-1, +3} exactly where c_i = 1. Requiring |x_j| = 3 then pins the
    whole vector down, and the sum condition turns out to hold automatically
    for every Golay weight (0, 8, 12, 16, 24) -- hence 24 * 4096 vectors.
    """
    cw = golay.all_codewords()
    out = np.zeros((DIM * cw.shape[0], DIM), dtype=np.int64)
    row = 0
    for c in cw:
        base = np.where(c == 1, -1, 1).astype(np.int64)
        for j in range(DIM):
            v = base.copy()
            v[j] = 3 if c[j] == 1 else -3
            out[row] = v
            row += 1
    assert row == out.shape[0], (row, out.shape)
    return out


@lru_cache(maxsize=1)
def minimal_vectors() -> np.ndarray:
    """All 196,560 minimal vectors as a (196560, 24) int64 array."""
    arr = np.concatenate([_shape_4_4(), _shape_2_8(), _shape_3_1()], axis=0)
    assert arr.shape == (KISSING_NUMBER, DIM), arr.shape
    arr.flags.writeable = False
    return arr


def shape_of(x: np.ndarray) -> str:
    """Classify a minimal vector into one of the three shape classes."""
    a = np.abs(np.asarray(x).astype(np.int64))
    mx = int(a.max())
    if mx == 4:
        return "4^2"
    if mx == 2:
        return "2^8"
    if mx == 3:
        return "3_1^23"
    raise ValueError(f"not a minimal vector: max|x_i| = {mx}")


def contains_many(x: np.ndarray) -> np.ndarray:
    """Vectorised membership test. `x` is (N, 24) integer; returns (N,) bool.

    Same three conditions as `contains()`, evaluated with numpy so the whole
    minimal-vector set can be validated at once.
    """
    xi = np.asarray(x, dtype=np.int64).reshape(-1, DIM)
    par = xi % 2
    same_parity = par.min(axis=1) == par.max(axis=1)
    m = par[:, 0]
    support = (((xi - (m[:, None] + 2)) % 4) == 0).astype(np.uint8)
    h = golay.parity_check_matrix().astype(np.int64)
    in_code = ((support.astype(np.int64) @ h.T) % 2).sum(axis=1) == 0
    sum_ok = ((xi.sum(axis=1) - 4 * m) % 8) == 0
    return same_parity & in_code & sum_ok


def verify_minimal_vectors() -> dict[str, object]:
    """Independent validation of the whole construction.

    Checks the total count, that every vector has norm 32, that the three
    shape classes have their known cardinalities, that all vectors are
    distinct, that the set is symmetric under negation, and that every vector
    satisfies the `contains()` predicate (which is derived from a different
    definition than the generators).
    """
    v = minimal_vectors()
    norms = (v**2).sum(axis=1)
    counts = {
        "4^2": int((np.abs(v).max(axis=1) == 4).sum()),
        "2^8": int((np.abs(v).max(axis=1) == 2).sum()),
        "3_1^23": int((np.abs(v).max(axis=1) == 3).sum()),
    }
    uniq = np.unique(v, axis=0).shape[0]
    all_in = bool(contains_many(v).all())
    # The minimal-vector set must be closed under negation.
    neg_closed = np.unique(np.concatenate([v, -v]), axis=0).shape[0] == KISSING_NUMBER
    return {
        "count": int(v.shape[0]),
        "count_ok": v.shape[0] == KISSING_NUMBER,
        "all_norm_32": bool((norms == MINIMAL_NORM).all()),
        "shape_counts": counts,
        "shape_counts_ok": counts == SHAPE_COUNTS,
        "all_distinct": uniq == KISSING_NUMBER,
        "closed_under_negation": neg_closed,
        "all_satisfy_membership": all_in,
    }


def theta_coefficient(norm: int) -> int:
    """Known low-order theta-series coefficients of Lambda_24 (integer model).

    Theta(q) = 1 + 196560 q^4 + 16773120 q^6 + 398034000 q^8 + ...
    in the unit-minimal-norm scaling; norms here are 8x those.
    """
    table = {0: 1, 32: 196_560, 48: 16_773_120, 64: 398_034_000}
    return table.get(norm, 0)


def channels(
    n: int = DIM, f_min: float = 20.0, f_max: float = 20_000.0
) -> np.ndarray:
    """`n` log-spaced carrier frequencies, one per Leech dimension.

    As with E8, the lattice does not dictate frequencies -- this is a
    convention that gives 24 well-separated carriers for the 24-channel
    modulator in `dsp.modulation`.
    """
    return f_min * (f_max / f_min) ** np.linspace(0.0, 1.0, n)
