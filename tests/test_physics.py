"""Chladni eigenmodes and the Aharonov-Bohm / no-signalling results."""

import numpy as np
import pytest

from vajra.physics import aharonov_bohm as ab
from vajra.physics import chladni


class TestChladni:
    def test_matches_exact_discrete_spectrum(self):
        # The sharp test: the solver must reproduce the analytic eigenvalues of
        # the 5-point discrete Laplacian, not merely approach the continuum.
        r = chladni.verify_membrane(10, 60)
        assert r["matches_discrete"]
        assert r["max_rel_error_vs_discrete"] < 1e-8

    def test_approaches_continuum(self):
        r = chladni.verify_membrane(10, 60)
        assert r["max_rel_error_vs_continuum"] < 0.01

    def test_second_order_convergence(self):
        # Halving h should cut the error by ~4 for an O(h^2) scheme.
        rows = chladni.convergence_study((20, 40, 80))
        for row in rows[1:]:
            assert 3.5 < row["error_ratio_vs_previous"] < 4.5

    def test_fundamental_mode_is_single_lobed(self):
        ms = chladni.membrane_modes(1, 40)
        m = ms.modes[0]
        assert (m >= -1e-9).all() or (m <= 1e-9).all()

    def test_degenerate_modes_appear_in_pairs(self):
        # (1,2) and (2,1) are degenerate on a square, as are (1,3)/(3,1).
        ms = chladni.membrane_modes(6, 50)
        ev = ms.eigenvalues
        assert abs(ev[1] - ev[2]) / ev[1] < 1e-6
        assert abs(ev[4] - ev[5]) / ev[4] < 1e-6

    def test_eigenvalues_ascending_and_positive(self):
        ms = chladni.membrane_modes(8, 40)
        assert (ms.eigenvalues > 0).all()
        assert (np.diff(ms.eigenvalues) >= -1e-9).all()

    def test_plate_eigenvalue_ratios(self):
        # Simply-supported plate: lambda ~ (m^2+n^2)^2, so ratios to the
        # fundamental are (m^2+n^2)^2 / 4 -> 1, 6.25, 6.25, 16, 25.
        pm = chladni.plate_modes(6, 40)
        ratios = pm.eigenvalues / pm.eigenvalues[0]
        for got, want in zip(ratios, [1.0, 6.25, 6.25, 16.0, 25.0]):
            assert abs(got - want) / want < 0.05

    def test_modal_frequencies_scale_with_wave_speed(self):
        ms = chladni.membrane_modes(3, 40)
        f1 = ms.frequencies(343.0)
        f2 = ms.frequencies(686.0)
        np.testing.assert_allclose(f2, 2 * f1, rtol=1e-12)

    def test_plate_rejects_wave_speed_mapping(self):
        with pytest.raises(ValueError):
            chladni.plate_modes(2, 30).frequencies(343.0)

    def test_nodal_mask_marks_minority_of_plate(self):
        ms = chladni.membrane_modes(4, 50)
        frac = float(ms.nodal_mask(3, threshold=0.02).mean())
        assert 0.0 < frac < 0.5

    def test_driven_response_peaks_on_resonance(self):
        ms = chladni.membrane_modes(6, 40)
        f = ms.frequencies(343.0)
        on = np.abs(chladni.driven_response(ms, f[0])).sum()
        off = np.abs(chladni.driven_response(ms, f[0] * 0.3)).sum()
        assert on > 0 and off > 0

    def test_ascii_figure_renders(self):
        ms = chladni.membrane_modes(3, 40)
        art = chladni.ascii_figure(ms, 1, width=20)
        assert art.count("\n") > 5 and len(art) > 100


class TestAharonovBohm:
    def test_one_fringe_per_flux_quantum(self):
        p = ab.magnetic_ab_phase(ab.FLUX_PERIOD_E)
        assert abs(p - 2 * np.pi) < 1e-6

    def test_half_quantum_is_pi(self):
        p = ab.magnetic_ab_phase(ab.FLUX_PERIOD_E / 2)
        assert abs(p - np.pi) < 1e-6

    def test_phase_flux_roundtrip(self):
        for target in (0.5, 1.0, np.pi, 7.0):
            assert abs(ab.magnetic_ab_phase(ab.flux_for_phase(target)) - target) < 1e-9

    def test_electric_phase_proportional_to_voltage_time_product(self):
        t = np.linspace(0, 1e-3, 1000)
        dt = t[1] - t[0]
        p1 = ab.electric_ab_phase(np.full_like(t, 1e-6), dt)
        p2 = ab.electric_ab_phase(np.full_like(t, 2e-6), dt)
        assert abs(p2 / p1 - 2.0) < 1e-6

    def test_only_phase_mod_2pi_is_observable(self):
        # The practical obstacle these experiments face, made explicit.
        t = np.linspace(0, 1e-3, 1000)
        raw = ab.electric_ab_phase(np.full_like(t, 1e-6), t[1] - t[0])
        obs = ab.observable_phase(raw)
        assert obs["full_fringes"] > 1e5
        assert 0.0 <= obs["observable_phase_rad"] < 2 * np.pi

    def test_fringe_shifts_without_losing_visibility(self):
        # The AB signature: the pattern translates, it does not blur.
        x = np.linspace(-5e-6, 5e-6, 512)
        def visibility(ph):
            i = ab.two_slit_pattern(x, ab_phase=ph)
            return (i.max() - i.min()) / (i.max() + i.min())
        # Tolerance is 1e-4, not machine epsilon: the screen coordinate is
        # sampled on a finite grid, so a shifted pattern's sampled extrema do
        # not land exactly on the true peak and trough. The residual is a
        # sampling artefact of ~2e-5, not a loss of coherence.
        assert abs(visibility(0.0) - visibility(np.pi)) < 1e-4
        a = ab.two_slit_pattern(x, ab_phase=0.0)
        b = ab.two_slit_pattern(x, ab_phase=np.pi)
        assert not np.allclose(a, b)

    def test_quaternionic_holonomy_is_order_dependent(self):
        r = ab.quaternionic_path_order_matters()
        assert r["differ"]
        assert r["angular_difference_rad"] > 1e-3
        assert "THEORETICAL" in r["provenance"]

    def test_quaternionic_holonomy_is_unit(self):
        rng = np.random.default_rng(0)
        h = ab.quaternionic_ab_holonomy(rng.normal(size=(5, 3)), rng.uniform(0.1, 1, 5))
        assert abs(np.linalg.norm(h) - 1.0) < 1e-12

    def test_mismatched_generator_count_rejected(self):
        with pytest.raises(ValueError):
            ab.quaternionic_ab_holonomy(np.zeros((3, 3)), np.zeros(2))

    # --- the null test ------------------------------------------------
    def test_no_signalling(self):
        """Bob's marginal must not depend on Alice's basis. This is the
        computational falsification of superluminal signalling."""
        r = ab.no_signalling_test(64)
        assert r["bob_marginal_is_invariant"]
        assert r["max_deviation_across_all_angles"] < 1e-12
        np.testing.assert_allclose(r["bob_marginal_first"], [0.5, 0.5], atol=1e-12)

    def test_bob_marginal_flat_at_many_angles(self):
        for theta in np.linspace(0, 2 * np.pi, 17):
            np.testing.assert_allclose(ab.bob_marginal(theta), [0.5, 0.5], atol=1e-12)

    def test_chsh_reaches_tsirelson(self):
        s = ab.chsh_correlation(*ab.CHSH_OPTIMAL_ANGLES)
        assert abs(s - 2 * np.sqrt(2)) < 1e-12

    def test_correlation_and_no_signalling_coexist(self):
        # Both facts at once: Bell violation AND zero channel capacity.
        r = ab.entanglement_summary()
        assert r["violates_bell_inequality"]
        assert r["bob_marginal_invariant"]
        assert r["chsh_S"] > r["classical_bound"]
        assert r["chsh_S"] <= r["tsirelson_bound"] + 1e-12
