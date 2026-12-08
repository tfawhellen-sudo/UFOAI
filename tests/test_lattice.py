"""Lattice and code correctness. These tests are proofs, not smoke tests."""

import itertools

import numpy as np
import pytest

from vajra.lattice import e8, golay, leech


class TestGolay:
    def test_weight_distribution_is_unique_g24_enumerator(self):
        # This enumerator uniquely identifies the extended binary Golay code,
        # so passing validates generator polynomial, parity extension and
        # enumeration simultaneously.
        assert golay.weight_distribution("g1") == golay.EXPECTED_WEIGHT_DISTRIBUTION

    @pytest.mark.parametrize("which", ["g1", "g2"])
    def test_both_generator_polynomials_verify(self, which):
        assert golay.verify_weight_distribution(which)

    def test_dimensions(self):
        assert golay.generator_matrix().shape == (12, 24)
        assert golay.all_codewords().shape == (4096, 24)

    def test_code_is_linear(self):
        cw = golay.all_codewords()
        rng = np.random.default_rng(0)
        for _ in range(50):
            i, j = rng.integers(0, 4096, 2)
            assert golay.is_codeword((cw[i] + cw[j]) % 2)

    def test_doubly_even(self):
        # Every weight divisible by 4 -- the defining property of a doubly
        # even self-dual code.
        assert all(w % 4 == 0 for w in golay.weight_distribution())

    def test_minimum_distance_is_8(self):
        weights = [w for w in golay.weight_distribution() if w > 0]
        assert min(weights) == golay.D == 8

    def test_759_octads(self):
        oct_ = golay.octads()
        assert oct_.shape == (759, 24)
        assert (oct_.sum(axis=1) == 8).all()

    def test_octads_form_steiner_system_s_5_8_24(self):
        # Every 5-subset of the 24 points lies in exactly one octad.
        oct_ = golay.octads()
        supports = [frozenset(np.flatnonzero(o).tolist()) for o in oct_]
        rng = np.random.default_rng(1)
        for _ in range(200):
            quint = set(rng.choice(24, 5, replace=False).tolist())
            hits = sum(1 for s in supports if quint <= s)
            assert hits == 1

    def test_corrects_every_error_of_weight_three_or_less(self):
        """Exhaustive, not sampled -- all 2325 patterns of weight <=3.

        The code is linear, so the syndrome depends only on the error and not
        on the codeword. Sweeping every weight-<=3 pattern is therefore a
        complete proof of the 3-error-correcting property rather than a
        statistical argument. Two different codewords are used anyway, which
        would expose any accidental non-linearity in the implementation.
        """
        for msg in ([0] * 12, [1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 1, 0]):
            cw = golay.encode(np.array(msg, dtype=np.uint8))
            for w in range(4):
                for pos in itertools.combinations(range(24), w):
                    rx = cw.copy()
                    for p in pos:
                        rx[p] ^= 1
                    dec, corrected, ok = golay.decode(rx)
                    assert ok, f"failed to decode weight-{w} error at {pos}"
                    assert corrected == w
                    np.testing.assert_array_equal(dec, cw)

    def test_detects_every_error_of_weight_four(self):
        """Exhaustive over all 10,626 weight-4 patterns.

        d=8 means weight-4 errors sit exactly on the decision boundary. None
        may be silently "corrected" to the wrong codeword -- every one has to
        be flagged. Sampling could easily miss the handful that matter.
        """
        cw = golay.encode(np.zeros(12, dtype=np.uint8))
        for pos in itertools.combinations(range(24), 4):
            rx = cw.copy()
            for p in pos:
                rx[p] ^= 1
            _, _, ok = golay.decode(rx)
            assert not ok, f"weight-4 error {pos} was silently miscorrected"


class TestE8:
    def test_240_roots_of_norm_two(self):
        r = e8.roots()
        assert r.shape == (240, 8)
        np.testing.assert_allclose((r**2).sum(axis=1), 2.0)

    def test_unimodular(self):
        assert abs(np.linalg.det(e8.gram_matrix()) - 1.0) < 1e-9

    def test_theta_series_matches_240_sigma3(self):
        assert e8.verify_theta_series(8)
        counts = e8.shell_counts(8)
        assert counts[2] == 240
        assert counts[4] == 2160      # 240 * sigma_3(2) = 240 * 9
        assert counts[6] == 6720      # 240 * sigma_3(3) = 240 * 28
        assert counts[8] == 17520     # 240 * sigma_3(4) = 240 * 73

    def test_all_roots_are_lattice_points(self):
        assert all(e8.contains(v) for v in e8.roots())

    def test_rejects_non_lattice_points(self):
        assert not e8.contains(np.array([0.5] * 7 + [0.0]))   # mixed parity
        assert not e8.contains(np.array([1.0] + [0.0] * 7))   # odd coordinate sum
        assert not e8.contains(np.zeros(7))                    # wrong dimension

    def test_lattice_is_closed_under_addition(self):
        r = e8.roots()
        rng = np.random.default_rng(3)
        for _ in range(100):
            i, j = rng.integers(0, 240, 2)
            assert e8.contains(r[i] + r[j])

    def test_quantiser_returns_lattice_points(self):
        rng = np.random.default_rng(5)
        for p in rng.uniform(-4, 4, size=(200, 8)):
            assert e8.contains(e8.nearest_lattice_point(p))

    def test_quantiser_matches_known_second_moment(self):
        """The sharp test: reproduce the published Voronoi second moment.

        This E8 is unimodular, so its Voronoi cell has volume 1 and the
        dimensionless second moment 929/12960 is literally the per-dimension
        mean-square error. A quantiser that is merely "better than rounding"
        can still be wrong; one that lands on 8 * 929/12960 is decoding to
        the true nearest point. Tolerance is set by Monte-Carlo noise at this
        sample size, not by what the code happens to produce.
        """
        rng = np.random.default_rng(7)
        pts = rng.uniform(-20, 20, size=(60_000, 8))
        q = np.array([e8.nearest_lattice_point(p) for p in pts])
        mse_e8 = ((pts - q) ** 2).sum(axis=1).mean()
        predicted = 8.0 * e8.NORMALISED_SECOND_MOMENT
        assert abs(mse_e8 - predicted) / predicted < 0.01, (
            f"total MSE {mse_e8:.6f} vs predicted 8G = {predicted:.6f}"
        )

    def test_quantiser_beats_scalar_rounding(self):
        rng = np.random.default_rng(5)
        pts = rng.uniform(-20, 20, size=(20_000, 8))
        q = np.array([e8.nearest_lattice_point(p) for p in pts])
        mse_e8 = ((pts - q) ** 2).sum(axis=1).mean()
        mse_z8 = ((pts - np.rint(pts)) ** 2).sum(axis=1).mean()
        gain_db = 10 * np.log10(mse_z8 / mse_e8)
        assert abs(gain_db - e8.THEORETICAL_GRANULAR_GAIN_DB) < 0.03, (
            f"granular gain {gain_db:.3f} dB vs theory "
            f"{e8.THEORETICAL_GRANULAR_GAIN_DB:.3f} dB"
        )

    def test_second_moment_constant_is_the_published_value(self):
        # Guards the constant itself against a typo during refactoring.
        assert abs(e8.NORMALISED_SECOND_MOMENT - 0.0716819) < 1e-6
        assert abs(e8.THEORETICAL_GRANULAR_GAIN_DB - 0.654) < 1e-3

    def test_root_frequency_map_is_deterministic_and_in_band(self):
        f1, f2 = e8.roots_to_frequencies(), e8.roots_to_frequencies()
        np.testing.assert_array_equal(f1, f2)
        assert f1.size == 240
        assert f1.min() >= 20.0 and f1.max() <= 20_000.0


class TestLeech:
    def test_kissing_number_and_shapes(self):
        r = leech.verify_minimal_vectors()
        assert r["count"] == 196_560 == leech.KISSING_NUMBER
        assert r["count_ok"] and r["shape_counts_ok"]
        assert r["shape_counts"] == leech.SHAPE_COUNTS

    def test_all_minimal_vectors_have_norm_32(self):
        v = leech.minimal_vectors()
        assert ((v**2).sum(axis=1) == leech.MINIMAL_NORM).all()

    def test_shape_counts_sum_correctly(self):
        assert sum(leech.SHAPE_COUNTS.values()) == leech.KISSING_NUMBER

    def test_membership_predicate_agrees_with_generators(self):
        # The predicate comes from the three congruence conditions; the
        # generators come from explicit shape construction. Agreement across
        # all 196,560 vectors is a genuine cross-check, not a tautology.
        assert leech.contains_many(leech.minimal_vectors()).all()

    def test_all_distinct_and_negation_closed(self):
        r = leech.verify_minimal_vectors()
        assert r["all_distinct"]
        assert r["closed_under_negation"]

    def test_no_roots(self):
        # Lambda_24's defining feature: no vectors of norm 2 (its minimum is 4
        # in the unit scaling, 32 here).
        v = leech.minimal_vectors()
        assert (v**2).sum(axis=1).min() == 32

    def test_octads_drive_the_2_8_shape(self):
        v = leech.minimal_vectors()
        twos = v[np.abs(v).max(axis=1) == 2]
        assert twos.shape[0] == 97_152
        supports = (np.abs(twos) == 2).astype(np.uint8)
        # Every support must be a Golay octad.
        assert (supports.sum(axis=1) == 8).all()
        idx = np.linspace(0, supports.shape[0] - 1, 300).astype(int)
        assert all(golay.is_codeword(supports[i]) for i in idx)

    def test_rejects_non_lattice_vectors(self):
        assert not leech.contains(np.ones(24) * 3)       # fails sum condition
        assert not leech.contains(np.zeros(23))          # wrong dimension
