"""Quaternion and octonion algebra. The property tests characterise the algebras."""

import numpy as np
import pytest

from vajra.algebra import octonion as oct_
from vajra.algebra import quaternion as quat


class TestQuaternion:
    def test_associative(self):
        rng = np.random.default_rng(0)
        a, b, c = (rng.normal(size=(50, 4)) for _ in range(3))
        np.testing.assert_allclose(
            quat.multiply(quat.multiply(a, b), c),
            quat.multiply(a, quat.multiply(b, c)),
            atol=1e-12,
        )

    def test_norm_multiplicative(self):
        rng = np.random.default_rng(1)
        a, b = rng.normal(size=(100, 4)), rng.normal(size=(100, 4))
        np.testing.assert_allclose(
            quat.norm(quat.multiply(a, b)), quat.norm(a) * quat.norm(b), atol=1e-12
        )

    def test_not_commutative(self):
        # i*j = k but j*i = -k; non-commutativity is the point of H.
        i = np.array([0.0, 1, 0, 0])
        j = np.array([0.0, 0, 1, 0])
        np.testing.assert_allclose(quat.multiply(i, j), [0, 0, 0, 1], atol=1e-12)
        np.testing.assert_allclose(quat.multiply(j, i), [0, 0, 0, -1], atol=1e-12)

    def test_inverse(self):
        rng = np.random.default_rng(2)
        for q in rng.normal(size=(50, 4)):
            np.testing.assert_allclose(
                quat.multiply(q, quat.inverse(q)), quat.IDENTITY, atol=1e-10
            )

    def test_exp_log_roundtrip(self):
        rng = np.random.default_rng(3)
        for q in quat.normalize(rng.normal(size=(30, 4))):
            if q[0] < 0:
                q = -q  # log is single-valued on the positive-scalar hemisphere
            np.testing.assert_allclose(quat.exp(quat.log(q)), q, atol=1e-9)

    def test_rotation_is_proper_orthogonal(self):
        rng = np.random.default_rng(4)
        for q in rng.normal(size=(30, 4)):
            r = quat.to_rotation_matrix(q)
            np.testing.assert_allclose(r @ r.T, np.eye(3), atol=1e-10)
            assert abs(np.linalg.det(r) - 1.0) < 1e-10

    def test_rotation_known_case(self):
        q = quat.from_axis_angle([0, 0, 1], np.pi / 2)
        np.testing.assert_allclose(quat.rotate(q, [1.0, 0, 0]), [0, 1, 0], atol=1e-12)

    def test_rotation_preserves_length(self):
        rng = np.random.default_rng(5)
        q = quat.from_axis_angle([1.0, 2, 3], 0.7)
        for v in rng.normal(size=(50, 3)):
            assert abs(np.linalg.norm(quat.rotate(q, v)) - np.linalg.norm(v)) < 1e-10

    def test_slerp_endpoints_and_unit_norm(self):
        a = quat.from_axis_angle([1.0, 0, 0], 0.3)
        b = quat.from_axis_angle([0.0, 1, 0], 1.1)
        path = quat.slerp(a, b, np.linspace(0, 1, 33))
        np.testing.assert_allclose(quat.norm(path), 1.0, atol=1e-12)
        np.testing.assert_allclose(path[0], a, atol=1e-10)
        np.testing.assert_allclose(path[-1], b, atol=1e-10)

    def test_modulation_path_closes_and_is_unit(self):
        wps = np.array([[1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 1.0, 0]])
        p = quat.modulation_path(wps, 32)
        assert p.shape == (96, 4)
        np.testing.assert_allclose(quat.norm(p), 1.0, atol=1e-12)


class TestOctonion:
    def test_characterising_properties(self):
        r = oct_.verify_algebra(trials=300)
        assert r["norm_multiplicative"]
        assert r["left_alternative"] and r["right_alternative"]
        assert r["moufang"]
        assert r["inverse_ok"]
        assert not r["is_associative"]
        assert r["max_associator"] > 1.0

    def test_identity_element(self):
        e0 = np.zeros(8)
        e0[0] = 1.0
        rng = np.random.default_rng(0)
        for a in rng.normal(size=(50, 8)):
            np.testing.assert_allclose(oct_.multiply(a, e0), a, atol=1e-12)
            np.testing.assert_allclose(oct_.multiply(e0, a), a, atol=1e-12)

    def test_imaginary_units_square_to_minus_one(self):
        e0 = np.zeros(8)
        e0[0] = -1.0
        for i in range(1, 8):
            e = np.zeros(8)
            e[i] = 1.0
            np.testing.assert_allclose(oct_.multiply(e, e), e0, atol=1e-12)

    def test_fano_triples_hold(self):
        def unit(i):
            v = np.zeros(8)
            v[i] = 1.0
            return v

        for i, j, k in oct_.FANO_TRIPLES:
            np.testing.assert_allclose(
                oct_.multiply(unit(i), unit(j)), unit(k), atol=1e-12
            )
            np.testing.assert_allclose(
                oct_.multiply(unit(j), unit(i)), -unit(k), atol=1e-12
            )

    def test_no_zero_divisors(self):
        # A division algebra: a product vanishes only if a factor does.
        rng = np.random.default_rng(1)
        a, b = rng.normal(size=(200, 8)), rng.normal(size=(200, 8))
        assert (oct_.norm(oct_.multiply(a, b)) > 1e-12).all()

    def test_subalgebra_of_two_elements_is_associative(self):
        # Alternativity implies any two generators span an associative
        # subalgebra -- so associators involving only a and b must vanish.
        rng = np.random.default_rng(2)
        a, b = rng.normal(size=(40, 8)), rng.normal(size=(40, 8))
        np.testing.assert_allclose(oct_.associator(a, a, b), 0.0, atol=1e-10)
        np.testing.assert_allclose(oct_.associator(a, b, b), 0.0, atol=1e-10)

    def test_modulation_order_matters(self):
        rng = np.random.default_rng(3)
        carriers, env = rng.normal(size=(64, 8)), rng.normal(size=(64, 8))
        left = oct_.modulate_8channel(carriers, env, order="left")
        right = oct_.modulate_8channel(carriers, env, order="right")
        assert not np.allclose(left, right)

    def test_modulation_preserves_power(self):
        rng = np.random.default_rng(4)
        carriers, env = rng.normal(size=(32, 8)), rng.normal(size=(32, 8))
        out = oct_.modulate_8channel(carriers, env)
        np.testing.assert_allclose(
            oct_.norm(out), oct_.norm(env) * oct_.norm(carriers), atol=1e-10
        )

    def test_bad_order_rejected(self):
        with pytest.raises(ValueError):
            oct_.modulate_8channel(np.zeros((4, 8)), np.zeros((4, 8)), order="sideways")
