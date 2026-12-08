"""Image-to-frequency mapping: determinism and honest phi detection."""

import numpy as np

from vajra.imaging import image_freq as IF


def _ring_image(h=120, w=180):
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot(yy - h / 2, xx - w / 2)
    img = np.zeros((h, w, 3), dtype=np.uint8)
    img[..., 0] = (127 * (1 + np.sin(r / 4))).astype(np.uint8)
    img[..., 2] = (127 * (1 + np.cos(r / 7))).astype(np.uint8)
    return img


class TestOctaveReduction:
    def test_preserves_pitch_class(self):
        # Reduction halts as soon as the value is inside the band, so it does
        # not run all the way back to the seed. What must hold is that the
        # result times 2**n recovers the input exactly -- pitch class is
        # preserved because every step is a factor of two.
        original = 1000.0 * 2**10
        f, n = IF.octave_reduce(original)
        assert 20.0 <= f <= 20_000.0
        assert abs(f * 2**n - original) < 1e-6
        assert abs(f - 16_000.0) < 1e-9 and n == 6

    def test_lands_in_band(self):
        for wl in IF.HUE_WAVELENGTHS_NM.values():
            f, n = IF.wavelength_to_audio(wl)
            assert 20.0 <= f <= 20_000.0
            assert 30 < n < 40  # light to audio really is ~35 octaves

    def test_zero_handled(self):
        assert IF.octave_reduce(0.0) == (0.0, 0)

    def test_reduction_is_exact_power_of_two(self):
        f0 = IF.SPEED_OF_LIGHT / 650e-9
        f, n = IF.octave_reduce(f0)
        assert abs(f * 2**n - f0) < 1e-3


class TestPipeline:
    def test_deterministic(self):
        img = _ring_image()
        a = IF.analyse(img, scan_rate_hz=50.0)
        b = IF.analyse(img, scan_rate_hz=50.0)
        np.testing.assert_array_equal(a.all_frequencies(), b.all_frequencies())
        assert a.colour_tones == b.colour_tones

    def test_scan_rate_scales_spatial_tones_linearly(self):
        img = _ring_image()
        a = IF.analyse(img, scan_rate_hz=50.0)
        b = IF.analyse(img, scan_rate_hz=100.0)
        np.testing.assert_allclose(b.spatial_tones, 2 * a.spatial_tones, rtol=1e-12)

    def test_grayscale_input_has_no_colour_tones(self):
        g = _ring_image()[..., 0].astype(np.float64)
        sig = IF.analyse(g)
        assert sig.colour_tones == {}
        assert sig.spatial_tones.size > 0

    def test_provenance_is_recorded(self):
        sig = IF.analyse(_ring_image())
        assert "DERIVED_MATHEMATICAL" in sig.provenance
        assert "no physical" in sig.provenance.lower()

    def test_all_frequencies_sorted_unique(self):
        f = IF.analyse(_ring_image()).all_frequencies()
        assert f.size > 0
        assert (np.diff(f) > 0).all()


class TestPhiDetection:
    def test_detects_golden_aspect_ratio(self):
        h = 100
        w = int(round(h * IF.GOLDEN_RATIO))
        found = IF.find_phi_ratios(np.random.default_rng(0).normal(size=(h, w)))
        assert any(f["what"] == "aspect_w/h" for f in found)

    def test_reports_nothing_for_square(self):
        # A detector that always finds phi is useless; it must be able to say no.
        found = IF.find_phi_ratios(np.ones((100, 100)))
        assert not any(f["what"].startswith("aspect") for f in found)

    def test_reports_nothing_for_2_to_1(self):
        found = IF.find_phi_ratios(np.ones((100, 200)))
        assert not any(f["what"].startswith("aspect") for f in found)

    def test_tolerance_is_respected(self):
        h, w = 100, 162
        loose = IF.find_phi_ratios(np.ones((h, w)), tolerance=0.02)
        tight = IF.find_phi_ratios(np.ones((h, w)), tolerance=1e-6)
        assert len(loose) >= len(tight)


class TestRender:
    def test_renders_audible_signal(self):
        sig = IF.analyse(_ring_image())
        y = IF.render_signature(sig, duration=0.25, sample_rate=48_000.0)
        assert y.shape[0] == 12_000
        assert np.abs(y).max() <= 1.0 + 1e-12
        assert np.abs(y).max() > 0.1

    def test_empty_signature_renders_silence(self):
        empty = IF.FrequencySignature()
        y = IF.render_signature(empty, duration=0.1, sample_rate=48_000.0)
        assert np.abs(y).max() == 0.0
