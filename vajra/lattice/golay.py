"""Extended binary Golay code G24 = [24, 12, 8].

Constructed as the extension of the cyclic [23,12,7] perfect Golay code,
whose generator polynomial is a degree-11 factor of x^23 - 1 over GF(2).

The construction is self-verifying: the weight enumerator of G24 is uniquely
    W(x) = 1 + 759*x^8 + 2576*x^12 + 759*x^16 + x^24
so `verify_weight_distribution()` is a complete correctness proof of the
generator matrix. Nothing here is taken on faith.

G24 matters downstream because:
  * its 759 weight-8 codewords (the *octads*) index the Leech lattice's
    97,152 minimal vectors of shape (+-2^8, 0^16)  -> leech.py
  * its automorphism group is the Mathieu group M24 (order 244,823,040)
  * it corrects any 3 bit errors and detects 4, which is what makes it
    useful as a channel code for a noisy frequency link -> dsp/modulation.py
"""

from __future__ import annotations

import itertools
from functools import lru_cache

import numpy as np

# Both degree-11 factors of x^23 - 1 over GF(2). Either generates a [23,12,7]
# code; the two codes are equivalent (reciprocal polynomials). Coefficients are
# listed low-degree-first, so index i is the coefficient of x^i.
GENERATOR_POLYNOMIALS = {
    "g1": [1, 1, 0, 0, 0, 1, 1, 1, 0, 1, 0, 1],  # 1+x+x^5+x^6+x^7+x^9+x^11
    "g2": [1, 0, 1, 0, 1, 1, 1, 0, 0, 0, 1, 1],  # 1+x^2+x^4+x^5+x^6+x^10+x^11
}

N = 24
K = 12
D = 8


def _cyclic_generator_matrix(poly: list[int], n: int = 23, k: int = 12) -> np.ndarray:
    """Build the k x n generator matrix of a cyclic code by shifting `poly`."""
    g = np.zeros((k, n), dtype=np.uint8)
    deg = len(poly) - 1
    for row in range(k):
        g[row, row : row + deg + 1] = poly
    return g


@lru_cache(maxsize=4)
def generator_matrix(which: str = "g1") -> np.ndarray:
    """12 x 24 generator matrix of the extended binary Golay code.

    The [23,12] cyclic code is extended by an overall-parity column, which
    lifts the minimum distance from 7 to 8 and makes the code self-dual and
    doubly even (every weight divisible by 4).
    """
    g23 = _cyclic_generator_matrix(GENERATOR_POLYNOMIALS[which])
    parity = g23.sum(axis=1) % 2
    g24 = np.concatenate([g23, parity[:, None]], axis=1).astype(np.uint8)
    g24.flags.writeable = False
    return g24


@lru_cache(maxsize=4)
def all_codewords(which: str = "g1") -> np.ndarray:
    """All 4096 codewords as a (4096, 24) uint8 array.

    Enumerated by Gray-code-free direct matrix product: every 12-bit message
    times the generator matrix, mod 2.
    """
    g = generator_matrix(which)
    msgs = ((np.arange(1 << K)[:, None] >> np.arange(K)[::-1]) & 1).astype(np.uint8)
    cw = (msgs @ g) % 2
    cw.flags.writeable = False
    return cw.astype(np.uint8)


def weight_distribution(which: str = "g1") -> dict[int, int]:
    """Map weight -> number of codewords of that weight."""
    weights = all_codewords(which).sum(axis=1)
    vals, counts = np.unique(weights, return_counts=True)
    return {int(v): int(c) for v, c in zip(vals, counts)}


EXPECTED_WEIGHT_DISTRIBUTION = {0: 1, 8: 759, 12: 2576, 16: 759, 24: 1}


def verify_weight_distribution(which: str = "g1") -> bool:
    """True iff the code really is the extended binary Golay code.

    The weight enumerator of G24 is unique among [24,12] binary codes, so this
    single check validates the generator polynomial, the parity extension and
    the enumeration all at once.
    """
    return weight_distribution(which) == EXPECTED_WEIGHT_DISTRIBUTION


@lru_cache(maxsize=4)
def octads(which: str = "g1") -> np.ndarray:
    """The 759 weight-8 codewords ("octads") as a (759, 24) uint8 array.

    These are the blocks of the Steiner system S(5,8,24): every 5-subset of the
    24 coordinates lies in exactly one octad.
    """
    cw = all_codewords(which)
    oct_ = cw[cw.sum(axis=1) == 8]
    oct_ = np.ascontiguousarray(oct_)
    oct_.flags.writeable = False
    return oct_


@lru_cache(maxsize=4)
def parity_check_matrix(which: str = "g1") -> np.ndarray:
    """12 x 24 parity-check matrix. G24 is self-dual, so H generates the code.

    We obtain H by Gaussian elimination on G to systematic form [I | A]; then
    H = [A^T | I] and, because the code is self-dual, H also generates it.
    """
    g = np.array(generator_matrix(which), dtype=np.uint8, copy=True)
    # Gauss-Jordan over GF(2) to get [I_12 | A].
    pivots = []
    row = 0
    for col in range(N):
        pivot = None
        for r in range(row, K):
            if g[r, col]:
                pivot = r
                break
        if pivot is None:
            continue
        g[[row, pivot]] = g[[pivot, row]]
        for r in range(K):
            if r != row and g[r, col]:
                g[r] ^= g[row]
        pivots.append(col)
        row += 1
        if row == K:
            break
    free = [c for c in range(N) if c not in pivots]
    a = g[:, free]
    h = np.zeros((K, N), dtype=np.uint8)
    h[:, pivots] = a.T
    h[:, free] = np.eye(K, dtype=np.uint8)
    h.flags.writeable = False
    return h


@lru_cache(maxsize=4)
def _coset_leader_table(which: str = "g1") -> dict[int, tuple[int, ...]]:
    """syndrome -> minimal-weight error pattern, for all weights <= 3.

    There are C(24,0..3) = 1 + 24 + 276 + 2024 = 2325 such patterns and 4096
    syndromes, so the map is injective (G24 corrects 3 errors) but not onto:
    the leftover syndromes correspond to >=4 errors, which G24 detects but
    cannot correct.
    """
    table: dict[int, tuple[int, ...]] = {}
    h = parity_check_matrix(which)
    cols = [int("".join(map(str, h[:, j].tolist())), 2) for j in range(N)]
    table[0] = ()
    for w in (1, 2, 3):
        for combo in itertools.combinations(range(N), w):
            s = 0
            for j in combo:
                s ^= cols[j]
            table.setdefault(s, combo)
    return table


def encode(message: np.ndarray, which: str = "g1") -> np.ndarray:
    """Encode 12 message bits into a 24-bit codeword."""
    message = np.asarray(message, dtype=np.uint8).reshape(K)
    return ((message @ generator_matrix(which)) % 2).astype(np.uint8)


def decode(received: np.ndarray, which: str = "g1") -> tuple[np.ndarray, int, bool]:
    """Syndrome-decode a 24-bit word.

    Returns (codeword, n_errors_corrected, ok). `ok` is False when the
    syndrome has no coset leader of weight <= 3, i.e. >= 4 errors were
    detected and the word is left unchanged.
    """
    received = np.asarray(received, dtype=np.uint8).reshape(N) % 2
    s = int("".join(map(str, ((parity_check_matrix(which) @ received) % 2).tolist())), 2)
    if s == 0:
        return received.copy(), 0, True
    leader = _coset_leader_table(which).get(s)
    if leader is None:
        return received.copy(), 0, False
    out = received.copy()
    for j in leader:
        out[j] ^= 1
    return out, len(leader), True


def is_codeword(word: np.ndarray, which: str = "g1") -> bool:
    word = np.asarray(word, dtype=np.uint8).reshape(N) % 2
    return not ((parity_check_matrix(which) @ word) % 2).any()
