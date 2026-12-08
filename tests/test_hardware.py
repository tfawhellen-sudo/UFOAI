"""Host-side control and AD9833 word arithmetic."""

import numpy as np
import pytest

from vajra import hardware as hw


class TestFrequencyWord:
    def test_resolution_matches_datasheet(self):
        assert abs(hw.AD9833_RESOLUTION_HZ - 25e6 / 2**28) < 1e-12
        assert abs(hw.AD9833_RESOLUTION_HZ - 0.09313225746154785) < 1e-15

    def test_word_arithmetic(self):
        assert hw.frequency_word(0.0) == 0
        assert hw.frequency_word(25e6 / 2) == (1 << 27)

    @pytest.mark.parametrize("f", [0.1, 1.0, 7.83, 440.0, 1000.0, 3.1e6, 12.5e6])
    def test_quantisation_within_half_lsb(self, f):
        assert abs(hw.quantisation_error(f)) <= hw.AD9833_RESOLUTION_HZ / 2 + 1e-9

    def test_word_is_in_range(self):
        for f in (0.0, 1.0, 12.5e6, 1e9):
            w = hw.frequency_word(f)
            assert 0 <= w < (1 << 28)

    def test_matches_python_dds_model(self):
        from vajra.dsp.synth import DDS
        d = DDS(sample_rate=hw.AD9833_MCLK_HZ, accumulator_bits=28)
        for f in (440.0, 3.1e6):
            assert abs(d.quantise_frequency(f) - hw.achievable_frequency(f)) < 1e-6


class TestFunctionGenerator:
    def test_set_frequency(self):
        m = hw.MockGenerator()
        g = hw.FunctionGenerator(m)
        assert g.set_frequency(1000.0) == "OK"
        assert abs(m.frequency - 1000.0) < 0.05
        assert m.log[-1].startswith("F")

    def test_out_of_range_rejected_before_transmission(self):
        m = hw.MockGenerator()
        g = hw.FunctionGenerator(m)
        with pytest.raises(ValueError, match="outside the AD9833 range"):
            g.set_frequency(50e6)
        assert not m.log, "nothing should be sent when validation fails"

    @pytest.mark.parametrize("name", list(hw.WAVEFORMS))
    def test_waveforms(self, name):
        m = hw.MockGenerator()
        hw.FunctionGenerator(m).set_waveform(name)
        assert m.waveform == name

    def test_bad_waveform_rejected(self):
        with pytest.raises(ValueError, match="waveform must be"):
            hw.FunctionGenerator(hw.MockGenerator()).set_waveform("trapezoid")

    def test_output_toggle(self):
        m = hw.MockGenerator()
        g = hw.FunctionGenerator(m)
        g.output(False)
        assert not m.output_on
        g.output(True)
        assert m.output_on

    def test_sweep(self):
        m = hw.MockGenerator()
        g = hw.FunctionGenerator(m)
        g.sweep(100.0, 10_000.0, 5000, logarithmic=True)
        assert m.sweeping
        g.stop_sweep()
        assert not m.sweeping

    @pytest.mark.parametrize("lo,hi,ms", [(0.0, 100.0, 10), (100.0, 100.0, 10), (100.0, 200.0, 0)])
    def test_bad_sweep_args_rejected(self, lo, hi, ms):
        with pytest.raises(ValueError):
            hw.FunctionGenerator(hw.MockGenerator()).sweep(lo, hi, ms)

    def test_gate(self):
        m = hw.MockGenerator()
        g = hw.FunctionGenerator(m)
        g.gate(14.0, 0.5)
        assert m.gating
        g.gate_off()
        assert not m.gating

    @pytest.mark.parametrize("hz,duty", [(0.0, 0.5), (20_000.0, 0.5), (14.0, 0.0), (14.0, 1.0)])
    def test_bad_gate_args_rejected(self, hz, duty):
        with pytest.raises(ValueError):
            hw.FunctionGenerator(hw.MockGenerator()).gate(hz, duty)

    def test_state_report(self):
        g = hw.FunctionGenerator(hw.MockGenerator())
        s = g.state()
        assert "F=" in s and "RES=" in s

    def test_play_sequence_returns_achievable_frequencies(self):
        g = hw.FunctionGenerator(hw.MockGenerator())
        got = g.play_sequence([100.0, 440.0, 1000.0], dwell_s=0.0, sleep=lambda _: None)
        assert len(got) == 3
        for want, actual in zip([100.0, 440.0, 1000.0], got):
            assert abs(actual - want) <= hw.AD9833_RESOLUTION_HZ / 2 + 1e-9

    def test_connect_without_port_gives_mock(self):
        g = hw.connect(None)
        assert isinstance(g.t, hw.MockGenerator)
        g.close()
