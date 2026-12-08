"""Synthesis and measurement. Every synthesis claim is measured back out."""

import numpy as np
import pytest

from vajra.dsp import analysis as an
from vajra.dsp import modulation as mod
from vajra.dsp.synth import DDS, Channel
from vajra.lattice import golay

FS = 192_000.0


class TestSynth:
    @pytest.mark.parametrize("f0", [50.0, 440.0, 1234.5, 10_000.0])
    def test_rendered_frequency_is_measurable(self, f0):
        d = DDS(sample_rate=FS)
        y = d.render(Channel(frequency=f0), 1.0)
        assert abs(an.dominant_frequency(y, FS) - f0) < 0.1
        assert abs(an.frequency_by_zero_crossing(y, FS) - f0) < 0.1

    def test_two_estimators_agree(self):
        d = DDS(sample_rate=FS)
        y = d.render(Channel(frequency=777.0), 1.0)
        a, b = an.dominant_frequency(y, FS), an.frequency_by_zero_crossing(y, FS)
        assert abs(a - b) < 0.05

    @pytest.mark.parametrize("wave", ["sine", "square", "triangle", "sawtooth", "pulse"])
    def test_all_waveforms_bounded(self, wave):
        d = DDS(sample_rate=FS)
        y = d.render(Channel(frequency=1000.0, waveform=wave), 0.1)
        assert np.abs(y).max() <= 1.0 + 1e-12
        assert y.size == int(0.1 * FS)

    def test_sine_is_spectrally_pure(self):
        d = DDS(sample_rate=FS)
        y = d.render(Channel(frequency=1000.0), 1.0)
        assert an.thd(y, FS, 1000.0) < 1e-6

    def test_square_thd_near_theory(self):
        # A square wave's THD is sqrt(pi^2/8 - 1) = 0.483.
        d = DDS(sample_rate=FS)
        y = d.render(Channel(frequency=1000.0, waveform="square"), 1.0)
        assert 0.42 < an.thd(y, FS, 1000.0, n_harmonics=60) < 0.50

    def test_bandlimited_square_suppresses_aliasing(self):
        """Measure energy that is NOT at the fundamental -- i.e. the aliases.

        A naive 20 kHz square on a 48 kHz rate folds its odd harmonics back
        into the audible band (3rd: 60 -> 12 kHz, 5th: 100 -> 4 kHz). The
        band-limited version synthesises only harmonics below Nyquist, so
        there are none. Measuring harmonics *above* Nyquist, as an earlier
        version of this test did, reads zero for both and proves nothing.
        """
        fs = 48_000.0
        f0 = 20_000.0
        ch = Channel(frequency=f0, waveform="square")

        def alias_energy_fraction(y):
            freqs, mag = an.spectrum(y, fs, window="blackman")
            power = mag ** 2
            # Everything outside a narrow band around the fundamental is
            # either an alias or noise.
            off_fundamental = np.abs(freqs - f0) > 500.0
            return float(power[off_fundamental].sum() / max(power.sum(), 1e-30))

        naive = alias_energy_fraction(DDS(sample_rate=fs, bandlimited=False).render(ch, 0.5))
        limited = alias_energy_fraction(DDS(sample_rate=fs, bandlimited=True).render(ch, 0.5))
        assert naive > 0.15, f"expected heavy aliasing in the naive square, got {naive:.4f}"
        assert limited < 1e-12, f"band-limited square still has aliases: {limited:.3e}"
        assert limited < naive

    def test_accumulator_quantisation_matches_ad9833(self):
        d = DDS(sample_rate=25e6, accumulator_bits=28)
        assert abs(d.frequency_resolution() - 25e6 / 2**28) < 1e-12
        # Every quantised frequency is an integer multiple of the resolution.
        for f in (1.0, 440.0, 3.1e6):
            q = d.quantise_frequency(f)
            assert abs(q / d.frequency_resolution() - round(q / d.frequency_resolution())) < 1e-6
            assert abs(q - f) <= d.frequency_resolution() / 2 + 1e-9

    def test_sweep_endpoints_tracked(self):
        d = DDS(sample_rate=FS)
        y = d.sweep(500.0, 5000.0, 2.0, mode="linear")
        t, f = an.track_sweep(y, FS, nperseg=8192)
        assert f[0] < 900 and f[-1] > 4500
        assert np.all(np.diff(f) >= -200)  # monotone up to STFT jitter

    def test_log_sweep_rejects_zero(self):
        d = DDS(sample_rate=FS)
        with pytest.raises(ValueError):
            d.sweep_profile(0.0, 100.0, 1.0, "logarithmic")

    def test_phase_continuity_across_splice(self):
        d = DDS(sample_rate=48_000.0)
        d.reset_phase(0.0)
        a = d.render(Channel(frequency=440.0), 0.01, continuous=True)
        b = d.render(Channel(frequency=880.0), 0.01, continuous=True)
        joined = np.concatenate([a, b])
        jump = abs(joined[a.size] - joined[a.size - 1])
        max_step = 2 * np.pi * 880.0 / 48_000.0
        assert jump <= max_step, "frequency change introduced a phase discontinuity"

    def test_am_sideband_structure(self):
        d = DDS(sample_rate=FS)
        y = d.amplitude_modulate(Channel(frequency=10_000.0), 500.0, 0.5, 1.0)
        peaks = an.peak_frequencies(y, FS, n=3, min_separation_hz=200)
        for expected in (9500.0, 10_000.0, 10_500.0):
            assert np.min(np.abs(peaks - expected)) < 5.0

    def test_fm_occupies_carson_bandwidth(self):
        d = DDS(sample_rate=FS)
        dev, fm_ = 2000.0, 200.0
        y = d.frequency_modulate(Channel(frequency=20_000.0), fm_, dev, 1.0)
        lo, hi = an.occupied_bandwidth(y, FS, 0.99)
        carson = 2 * (dev + fm_)
        assert 0.4 * carson < (hi - lo) < 2.5 * carson

    def test_multi_carrier_recovers_every_tone(self):
        d = DDS(sample_rate=FS)
        wanted = [3100.0, 6000.0, 14_300.0, 20_000.0]
        y = d.multi_carrier([Channel(frequency=f) for f in wanted], 1.0, normalise=False)
        got = an.peak_frequencies(y, FS, n=len(wanted), min_separation_hz=500)
        np.testing.assert_allclose(np.sort(got), np.sort(wanted), atol=5.0)

    def test_gate_duty_cycle(self):
        d = DDS(sample_rate=FS)
        y = d.render(Channel(frequency=5000.0), 1.0)
        g = d.pulse_gate(y, 14.0, duty=0.5)
        assert 0.45 < float((np.abs(g) > 1e-12).mean()) < 0.55

    def test_channel_rejects_excess_current(self):
        with pytest.raises(ValueError, match="1000"):
            Channel(frequency=100.0, amplitude_ua=5000.0)

    def test_channel_rejects_bad_duty(self):
        with pytest.raises(ValueError):
            Channel(frequency=100.0, duty=0.0)
        with pytest.raises(ValueError):
            Channel(frequency=100.0, duty=1.0)

    def test_negative_frequency_rejected(self):
        with pytest.raises(ValueError):
            Channel(frequency=-1.0)


class TestNumberTheory:
    def test_primes(self):
        np.testing.assert_array_equal(
            mod.first_n_primes(10), [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
        )

    def test_twin_primes(self):
        pairs = mod.twin_prime_pairs(50)
        assert [3, 5] in pairs.tolist() and [41, 43] in pairs.tolist()
        assert all(b - a == 2 for a, b in pairs)

    def test_twin_beats_are_all_identical(self):
        # The honest result: every twin pair beats at exactly 2f.
        beats = mod.twin_prime_couplings(1000.0, 500)
        assert np.unique(beats).size == 1
        assert abs(np.unique(beats)[0] - 2000.0) < 1e-9

    def test_tesla_369_never_hits_369(self):
        seq = mod.tesla_369_sequence(60)
        assert set(seq.tolist()) == {1, 2, 4, 8, 7, 5}
        assert not ({3, 6, 9} & set(seq.tolist()))

    def test_prime_comb_has_no_small_integer_ratios(self):
        comb = mod.prime_comb(100.0, 12)
        for i in range(len(comb)):
            for j in range(i + 1, len(comb)):
                r = comb[j] / comb[i]
                assert abs(r - round(r)) > 1e-9 or round(r) > 3

    def test_moonshine_in_band(self):
        f = mod.moonshine_ratios(1.0, 5, f_max=20_000.0)
        assert f.size == 5 and (f <= 20_000.0).all() and (f > 0).all()


class TestGolayMFSK:
    def test_every_codeword_survives_a_clean_channel(self):
        """Exhaustive over all 4096 Golay codewords, no noise.

        This is the test that caught the all-ones bug. The old Otsu threshold
        inferred its cut from the spread of the slot energies, which does not
        exist when every slot carries the same energy -- and G24 contains
        exactly one weight-24 codeword, so 1 message in 4096 came back fully
        scrambled. Sampling 100 random symbols finds that with probability
        about 2%, which is why it survived for so long.

        4096 is enumerable, so enumerate it.
        """
        m = mod.GolayMFSK(sample_rate=48_000.0, symbol_duration=0.02)
        n = int(m.sample_rate * m.symbol_duration)
        t = np.arange(n) / m.sample_rate
        tf = m.tone_frequencies()
        for msg in range(4096):
            payload = np.array([(msg >> i) & 1 for i in range(12)], dtype=np.uint8)
            bits = golay.encode(payload)
            y = np.zeros_like(t)
            for i in range(golay.N):
                if bits[i]:
                    y += np.sin(2 * np.pi * tf[i] * t)
            got = m.hard_decide(y)
            assert np.array_equal(got, bits), (
                f"message {msg} (codeword weight {int(bits.sum())}) "
                f"decided as {''.join(map(str, got))}"
            )

    def test_degenerate_codewords_specifically(self):
        """The two unimodal cases, called out by name.

        all-ones and all-zeros are both valid Golay codewords and both give
        24 identical slot energies. Any threshold rule inferred from the
        spread alone fails here, so these two get their own test rather than
        relying on the exhaustive sweep to cover them.
        """
        m = mod.GolayMFSK(sample_rate=48_000.0, symbol_duration=0.02)
        n = int(m.sample_rate * m.symbol_duration)
        t = np.arange(n) / m.sample_rate
        tf = m.tone_frequencies()

        all_ones = np.ones(golay.N, dtype=np.uint8)
        assert golay.is_codeword(all_ones), "G24 must contain the all-ones vector"
        y = sum(np.sin(2 * np.pi * tf[i] * t) for i in range(golay.N))
        np.testing.assert_array_equal(m.hard_decide(y), all_ones)

        silence = np.zeros(n)
        np.testing.assert_array_equal(
            m.hard_decide(silence), np.zeros(golay.N, dtype=np.uint8)
        )

    def test_guard_bins_carry_no_signal(self):
        """The noise reference is only valid if the guard bins are truly empty.

        Slots are exact integer multiples of 1/symbol_duration, so over one
        symbol a tone in slot k contributes exactly zero to every other
        integer bin. If that ever stops holding, the absolute threshold loses
        its reference and hard_decide degrades silently -- so it is asserted.
        """
        m = mod.GolayMFSK(sample_rate=48_000.0, symbol_duration=0.02)
        n = int(m.sample_rate * m.symbol_duration)
        t = np.arange(n) / m.sample_rate
        tf = m.tone_frequencies()
        guard = m.guard_frequencies()
        assert guard.size > 0
        y = sum(np.sin(2 * np.pi * tf[i] * t) for i in range(0, golay.N, 3))
        assert m.noise_reference(y) < 1e-12, "guard bins picked up signal energy"

    def test_tone_slots_orthogonal_to_symbol_rate(self):
        m = mod.GolayMFSK(sample_rate=48_000.0, symbol_duration=0.02)
        tf = m.tone_frequencies()
        assert tf.size == 24
        assert np.unique(tf).size == 24
        np.testing.assert_allclose(tf / (1 / 0.02), np.round(tf / (1 / 0.02)))

    def test_clean_channel_is_lossless(self):
        m = mod.GolayMFSK(sample_rate=48_000.0, symbol_duration=0.02)
        rng = np.random.default_rng(0)
        for _ in range(40):
            payload = rng.integers(0, 2, 12).astype(np.uint8)
            word, _, ok = m.demodulate(m.modulate(payload))
            assert ok
            np.testing.assert_array_equal(word, golay.encode(payload))

    def test_coding_gain_is_real(self):
        # The headline engineering claim: the code must measurably beat uncoded
        # at moderate SNR, not merely tie.
        m = mod.GolayMFSK(sample_rate=48_000.0, symbol_duration=0.02)
        coded = m.measure_ber(n_symbols=60, snr_db=-6.0, seed=1, coded=True)
        uncoded = m.measure_ber(n_symbols=60, snr_db=-6.0, seed=1, coded=False)
        assert coded < uncoded
        assert coded < 0.05

    def test_high_snr_is_error_free(self):
        m = mod.GolayMFSK(sample_rate=48_000.0, symbol_duration=0.02)
        assert m.measure_ber(n_symbols=40, snr_db=6.0, seed=2, coded=True) == 0.0


class TestConstellations:
    def test_e8_minimum_distance(self):
        assert abs(mod.E8Constellation().minimum_distance() - np.sqrt(2)) < 1e-9

    def test_e8_symbols_are_constant_energy(self):
        # All 240 roots have norm 2, so symbol energy must not vary.
        c = mod.E8Constellation(sample_rate=48_000.0, symbol_duration=0.01)
        energies = [float((c.symbol(i) ** 2).sum()) for i in range(0, 240, 40)]
        assert np.std(energies) / np.mean(energies) < 0.2

    def test_e8_amplitude_decode_roundtrip(self):
        from vajra.lattice import e8
        c = mod.E8Constellation()
        rng = np.random.default_rng(0)
        for idx in rng.integers(0, 240, 30):
            noisy = e8.roots()[idx] + rng.normal(0, 0.1, 8)
            assert c.decode_amplitudes(noisy) == idx

    def test_leech_bits_per_symbol(self):
        assert abs(mod.LeechConstellation().bits_per_symbol() - np.log2(196_560)) < 1e-9

    def test_e8_modulated_sweep_bounded(self):
        y = mod.e8_modulated_sweep(200.0, 2000.0, 0.2, sample_rate=48_000.0, root_index=7)
        assert np.abs(y).max() <= 1.0 + 1e-12
