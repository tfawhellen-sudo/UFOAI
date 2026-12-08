"""Grover and BB84 against closed-form results."""

import numpy as np
import pytest

from vajra.quantum import bb84, grover


class TestGrover:
    @pytest.mark.parametrize("n_qubits", [2, 4, 6, 8, 10])
    def test_matches_closed_form(self, n_qubits):
        target = (1 << n_qubits) - 3
        res = grover.search(n_qubits, lambda i: i == target)
        theory = grover.theoretical_success_probability(
            1 << n_qubits, 1, res.iterations
        )
        assert abs(res.probability - theory) < 1e-9

    def test_finds_the_target(self):
        for target in (0, 1, 500, 1023):
            res = grover.search(10, lambda i, t=target: i == t)
            assert res.best_index == target
            assert res.probability > 0.99

    def test_n4_is_exact(self):
        # N=4, M=1 is the special case Grover solves with certainty in one
        # iteration. A floating-point floor bug makes this read 0 iterations.
        res = grover.search(2, lambda i: i == 1)
        assert res.iterations == 1
        assert abs(res.probability - 1.0) < 1e-12

    def test_overshooting_degrades(self):
        # Grover is NOT monotone in iteration count: past the optimum the
        # amplitude rotates back out of the solution subspace.
        opt = grover.optimal_iterations(1024, 1)
        good = grover.search(10, lambda i: i == 777, iterations=opt).probability
        over = grover.search(10, lambda i: i == 777, iterations=2 * opt).probability
        assert good > 0.99
        assert over < 0.2

    def test_multiple_solutions(self):
        marked = {10, 20, 30, 40}
        res = grover.search(8, lambda i: i in marked)
        assert res.probability > 0.9
        assert res.best_index in marked

    def test_no_solution_returns_sentinel(self):
        res = grover.search(6, lambda i: False)
        assert res.best_index == -1
        assert res.probability == 0.0

    def test_quadratic_scaling(self):
        # Oracle calls must grow like sqrt(N): doubling the qubit count
        # should roughly double the call count, not quadruple it.
        rows = {r["qubits"]: r["grover_calls"] for r in grover.speedup_table(14)}
        assert rows[12] / rows[10] == pytest.approx(2.0, abs=0.25)
        for n in (8, 10, 12, 14):
            assert rows[n] == pytest.approx(np.pi / 4 * np.sqrt(1 << n), rel=0.05)

    def test_probabilities_normalised(self):
        res = grover.search(8, lambda i: i == 5)
        assert abs(res.probabilities.sum() - 1.0) < 1e-10

    def test_frequency_search(self):
        cands = np.array([100.0, 440.0, 1000.0, 3100.0, 7830.0])
        f, res = grover.search_frequency_set(cands, lambda x: 3000.0 < x < 4000.0)
        assert f == 3100.0

    def test_invalid_solution_count(self):
        with pytest.raises(ValueError):
            grover.optimal_iterations(16, 0)
        with pytest.raises(ValueError):
            grover.optimal_iterations(16, 99)


class TestBB84:
    def test_clean_channel_has_no_errors(self):
        r = bb84.run(8192, eavesdropper=False, seed=1)
        assert r.qber == 0.0
        assert not r.aborted
        assert r.final_key.size > 0

    def test_sifting_keeps_about_half(self):
        r = bb84.run(16384, seed=2)
        assert 0.47 < r.sifting_ratio < 0.53

    def test_eavesdropper_produces_25_percent_qber(self):
        # The signature of intercept-resend: Eve guesses the basis wrong half
        # the time, and when she does Bob disagrees half the time -> 0.25.
        study = bb84.detection_study(8192, trials=8)
        assert abs(study["mean_qber_with_eve"] - 0.25) < 0.03
        assert study["mean_qber_clean"] == 0.0

    def test_eavesdropper_always_detected(self):
        assert bb84.detection_study(8192, trials=10)["detection_rate"] == 1.0

    def test_eavesdropped_session_aborts_and_yields_no_key(self):
        r = bb84.run(8192, eavesdropper=True, seed=3)
        assert r.aborted
        assert r.final_key.size == 0

    def test_realistic_noise_does_not_false_abort(self):
        r = bb84.run(8192, channel_error_rate=0.04, seed=4)
        assert not r.aborted
        assert 0.02 < r.qber < 0.07

    def test_secure_key_rate_vanishes_at_threshold(self):
        assert bb84.secure_key_rate(0.0) == 1.0
        assert bb84.secure_key_rate(bb84.ABORT_QBER) < 0.01
        assert bb84.secure_key_rate(0.25) == 0.0
        assert bb84.secure_key_rate(0.5) == 0.0

    def test_key_rate_monotone_decreasing(self):
        qs = np.linspace(0.0, 0.11, 12)
        rates = [bb84.secure_key_rate(q) for q in qs]
        assert all(a >= b - 1e-12 for a, b in zip(rates, rates[1:]))

    def test_binary_entropy_endpoints(self):
        assert bb84.binary_entropy(0.5) == pytest.approx(1.0)
        assert bb84.binary_entropy(0.0) == 0.0
        assert bb84.binary_entropy(1.0) == 0.0

    def test_eve_gains_information_but_is_caught(self):
        # Eve does learn roughly half the bits -- the protocol does not stop
        # her reading, it stops her reading *undetected*.
        r = bb84.run(4096, eavesdropper=True, seed=5)
        assert r.eve_information_bits > 0
        assert r.eve_information_bits == pytest.approx(r.n_pulses / 2, rel=0.1)
        assert r.aborted
        assert r.final_key.size == 0
