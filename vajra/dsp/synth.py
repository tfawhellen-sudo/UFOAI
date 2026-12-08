"""Direct-digital-synthesis waveform engine.

Mirrors the architecture of the AD9833 and of real function generators: a
phase accumulator advances by a tuning word each sample, and the accumulator
output indexes a waveform function. Doing it this way (rather than evaluating
sin(2*pi*f*t) on an absolute time axis) is what makes frequency sweeps
*phase-continuous* -- there is no discontinuity at the moment the frequency
changes, so no click and no spectral splatter.

Everything is float64 numpy. Sample rates, frequencies and times are in Hz and
seconds. Output is normalised to +-1.0 unless a gain is applied.

Aliasing
--------
Square, sawtooth and pulse waveforms are infinitely rich in harmonics, so the
naive versions alias above fs/2. Pass `bandlimited=True` to synthesise them
additively from only those harmonics that fit below Nyquist. That is slower
but spectrally correct, which matters when you are going to *measure* the
output and compare it to a prediction.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

import numpy as np

Waveform = Literal["sine", "square", "triangle", "sawtooth", "pulse"]
SweepMode = Literal["linear", "logarithmic", "exponential"]

TWO_PI = 2.0 * np.pi


def _wrap(phase: np.ndarray) -> np.ndarray:
    """Wrap phase to [0, 1)."""
    return np.mod(phase, 1.0)


def shape(phase: np.ndarray, wave: Waveform, duty: float = 0.5) -> np.ndarray:
    """Evaluate a waveform at normalised phase in [0, 1). Range is [-1, 1]."""
    p = _wrap(np.asarray(phase, dtype=np.float64))
    if wave == "sine":
        return np.sin(TWO_PI * p)
    if wave == "square":
        return np.where(p < duty, 1.0, -1.0)
    if wave == "pulse":
        return np.where(p < duty, 1.0, 0.0) * 2.0 - 1.0
    if wave == "sawtooth":
        return 2.0 * p - 1.0
    if wave == "triangle":
        return np.where(p < 0.5, 4.0 * p - 1.0, 3.0 - 4.0 * p)
    raise ValueError(f"unknown waveform {wave!r}")


def _bandlimited(phase: np.ndarray, wave: Waveform, f0: np.ndarray, fs: float,
                 duty: float = 0.5) -> np.ndarray:
    """Additive, alias-free synthesis of the discontinuous waveforms."""
    p = _wrap(phase)
    fmax = float(np.max(np.abs(f0)))
    if fmax <= 0:
        return np.zeros_like(p)
    n_harm = max(1, int(np.floor((fs / 2.0) / fmax)))
    out = np.zeros_like(p)
    if wave == "sine":
        return np.sin(TWO_PI * p)
    if wave == "square":
        for k in range(1, n_harm + 1, 2):
            out += np.sin(TWO_PI * k * p) / k
        return out * (4.0 / np.pi)
    if wave == "sawtooth":
        for k in range(1, n_harm + 1):
            out += ((-1.0) ** (k + 1)) * np.sin(TWO_PI * k * p) / k
        return out * (2.0 / np.pi)
    if wave == "triangle":
        for k in range(1, n_harm + 1, 2):
            out += ((-1.0) ** ((k - 1) // 2)) * np.sin(TWO_PI * k * p) / (k * k)
        return out * (8.0 / np.pi**2)
    if wave == "pulse":
        out = np.full_like(p, 2.0 * duty - 1.0)
        for k in range(1, n_harm + 1):
            out += (4.0 / (k * np.pi)) * np.sin(np.pi * k * duty) * np.cos(TWO_PI * k * p)
        return out
    raise ValueError(f"unknown waveform {wave!r}")


@dataclass
class Channel:
    """One independently-controlled output channel.

    Attributes mirror what you would set on the front panel of a generator:
    frequency, waveform, amplitude, DC offset, starting phase, duty cycle.
    `amplitude_ua` records the intended output current in microamps for the
    contact-electrode path, where compliance limits matter.
    """

    frequency: float
    waveform: Waveform = "sine"
    amplitude: float = 1.0
    offset: float = 0.0
    phase: float = 0.0
    duty: float = 0.5
    amplitude_ua: float | None = None

    def __post_init__(self) -> None:
        if self.frequency < 0:
            raise ValueError("frequency must be non-negative")
        if not 0.0 < self.duty < 1.0:
            raise ValueError("duty must lie strictly between 0 and 1")
        if self.amplitude_ua is not None and self.amplitude_ua > 1000.0:
            raise ValueError(
                "amplitude_ua above 1000 uA exceeds the microcurrent envelope this "
                "project targets; raise deliberately and re-read docs/SAFETY.md"
            )


@dataclass
class DDS:
    """Phase-accumulator synthesiser.

    Parameters
    ----------
    sample_rate
        Output rate in Hz.
    bandlimited
        Use additive alias-free synthesis for discontinuous waveforms.
    accumulator_bits
        Width of the simulated phase accumulator. The AD9833 uses 28 bits,
        giving a frequency resolution of fs / 2^28. Set to None for exact
        float phase (no quantisation).
    """

    sample_rate: float = 192_000.0
    bandlimited: bool = False
    accumulator_bits: int | None = None
    _phase: float = field(default=0.0, repr=False)

    # -- frequency resolution --------------------------------------------
    def frequency_resolution(self) -> float:
        """Smallest representable frequency step, given the accumulator width."""
        if self.accumulator_bits is None:
            return 0.0
        return self.sample_rate / float(1 << self.accumulator_bits)

    def quantise_frequency(self, f: float) -> float:
        """Snap a frequency to what the accumulator can actually produce."""
        res = self.frequency_resolution()
        if res == 0.0:
            return float(f)
        return round(float(f) / res) * res

    # -- core rendering --------------------------------------------------
    def _accumulate(self, f_inst: np.ndarray, start_phase: float) -> np.ndarray:
        """Integrate instantaneous frequency into normalised phase.

        Uses a cumulative sum of per-sample phase increments -- the discrete
        analogue of phi(t) = 2*pi*integral f dt. This is what keeps phase
        continuous across frequency changes.
        """
        inc = f_inst / self.sample_rate
        if self.accumulator_bits is not None:
            step = 1.0 / float(1 << self.accumulator_bits)
            inc = np.round(inc / step) * step
        phase = start_phase + np.cumsum(inc) - inc  # phase *before* each sample
        return phase

    def render(
        self,
        channel: Channel,
        duration: float,
        *,
        f_instantaneous: np.ndarray | None = None,
        continuous: bool = False,
    ) -> np.ndarray:
        """Render one channel for `duration` seconds.

        If `f_instantaneous` is given it overrides `channel.frequency` sample
        by sample, which is how FM and sweeps are implemented. With
        `continuous=True` the internal phase carries over to the next call, so
        consecutive renders splice without a click.
        """
        n = int(round(duration * self.sample_rate))
        if n <= 0:
            return np.zeros(0)
        if f_instantaneous is None:
            f_inst = np.full(n, self.quantise_frequency(channel.frequency))
        else:
            f_inst = np.asarray(f_instantaneous, dtype=np.float64)
            if f_inst.shape[0] != n:
                raise ValueError(
                    f"f_instantaneous has {f_inst.shape[0]} samples, expected {n}"
                )
        start = self._phase if continuous else channel.phase
        phase = self._accumulate(f_inst, start)
        if continuous:
            self._phase = float(_wrap(phase[-1] + f_inst[-1] / self.sample_rate))
        if self.bandlimited:
            y = _bandlimited(phase, channel.waveform, f_inst, self.sample_rate, channel.duty)
        else:
            y = shape(phase, channel.waveform, channel.duty)
        return channel.amplitude * y + channel.offset

    def reset_phase(self, phase: float = 0.0) -> None:
        self._phase = float(_wrap(phase))

    # -- sweeps ----------------------------------------------------------
    def sweep_profile(
        self, f_start: float, f_stop: float, duration: float, mode: SweepMode = "linear"
    ) -> np.ndarray:
        """Instantaneous-frequency profile for a sweep. Feed to `render`."""
        n = int(round(duration * self.sample_rate))
        t = np.linspace(0.0, 1.0, n, endpoint=False)
        if mode == "linear":
            return f_start + (f_stop - f_start) * t
        if mode in ("logarithmic", "exponential"):
            if f_start <= 0 or f_stop <= 0:
                raise ValueError("logarithmic sweep needs strictly positive endpoints")
            return f_start * (f_stop / f_start) ** t
        raise ValueError(f"unknown sweep mode {mode!r}")

    def sweep(
        self,
        f_start: float,
        f_stop: float,
        duration: float,
        *,
        mode: SweepMode = "linear",
        waveform: Waveform = "sine",
        amplitude: float = 1.0,
    ) -> np.ndarray:
        prof = self.sweep_profile(f_start, f_stop, duration, mode)
        ch = Channel(frequency=f_start, waveform=waveform, amplitude=amplitude)
        return self.render(ch, duration, f_instantaneous=prof)

    # -- modulation ------------------------------------------------------
    def amplitude_modulate(
        self, carrier: Channel, mod_freq: float, depth: float, duration: float
    ) -> np.ndarray:
        """Classic AM: y = (1 + m*sin(2*pi*fm*t)) * carrier.

        For 0 <= depth <= 1 this is undermodulated and the envelope is
        recoverable; depth > 1 overmodulates and inverts phase at the troughs.
        """
        n = int(round(duration * self.sample_rate))
        t = np.arange(n) / self.sample_rate
        env = 1.0 + depth * np.sin(TWO_PI * mod_freq * t)
        return env * self.render(carrier, duration)

    def frequency_modulate(
        self, carrier: Channel, mod_freq: float, deviation: float, duration: float
    ) -> np.ndarray:
        """FM with peak deviation `deviation` Hz. Modulation index = dev/mod_freq."""
        n = int(round(duration * self.sample_rate))
        t = np.arange(n) / self.sample_rate
        f_inst = carrier.frequency + deviation * np.sin(TWO_PI * mod_freq * t)
        return self.render(carrier, duration, f_instantaneous=f_inst)

    def phase_modulate(
        self, carrier: Channel, mod_freq: float, deviation_rad: float, duration: float
    ) -> np.ndarray:
        n = int(round(duration * self.sample_rate))
        t = np.arange(n) / self.sample_rate
        base = TWO_PI * carrier.frequency * t + carrier.phase * TWO_PI
        return carrier.amplitude * np.sin(
            base + deviation_rad * np.sin(TWO_PI * mod_freq * t)
        )

    def pulse_gate(
        self, signal: np.ndarray, gate_freq: float, duty: float = 0.5
    ) -> np.ndarray:
        """Gate a signal with a rectangular envelope (the Rife 'pulsing cycle').

        A 14 Hz gate on a 3.1 MHz carrier is the classic plasma-tube recipe;
        this implements the gate, nothing more.
        """
        n = signal.shape[0]
        t = np.arange(n) / self.sample_rate
        return signal * (np.mod(t * gate_freq, 1.0) < duty)

    def multi_carrier(
        self, channels: list[Channel], duration: float, *, normalise: bool = True
    ) -> np.ndarray:
        """Sum several independent carriers into one output.

        With `normalise=True` the sum is scaled so the peak is 1.0, which is
        what you want before a DAC; without it you can inspect true
        superposition amplitudes.
        """
        if not channels:
            return np.zeros(int(round(duration * self.sample_rate)))
        acc = np.zeros(int(round(duration * self.sample_rate)))
        for ch in channels:
            acc += self.render(ch, duration)
        if normalise:
            peak = float(np.max(np.abs(acc)))
            if peak > 0:
                acc = acc / peak
        return acc
