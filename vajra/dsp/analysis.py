"""Measurement tools. Every synthesis claim in this package is checked here.

The rule for this project: if a module says it produces frequency f, there is
a test that *measures* f out of the rendered samples and compares. These are
the measuring instruments for that -- the software equivalent of putting a
scope and a spectrum analyser on the bench output.
"""

from __future__ import annotations

import numpy as np

TWO_PI = 2.0 * np.pi


def spectrum(
    x: np.ndarray, fs: float, *, window: str = "hann", db: bool = False
) -> tuple[np.ndarray, np.ndarray]:
    """One-sided amplitude spectrum. Returns (freqs, magnitude).

    Windowing is coherent-gain corrected, so a full-scale sinusoid reads back
    at amplitude 1.0 regardless of the window choice.
    """
    x = np.asarray(x, dtype=np.float64)
    n = x.shape[0]
    if window == "hann":
        w = np.hanning(n)
    elif window == "hamming":
        w = np.hamming(n)
    elif window == "blackman":
        w = np.blackman(n)
    elif window in ("rect", "boxcar", "none"):
        w = np.ones(n)
    else:
        raise ValueError(f"unknown window {window!r}")
    cg = w.mean()  # coherent gain
    spec = np.fft.rfft(x * w)
    mag = np.abs(spec) * 2.0 / (n * cg)
    freqs = np.fft.rfftfreq(n, 1.0 / fs)
    if db:
        mag = 20.0 * np.log10(np.maximum(mag, 1e-20))
    return freqs, mag


def dominant_frequency(x: np.ndarray, fs: float, *, interpolate: bool = True) -> float:
    """Estimate the strongest frequency component.

    With `interpolate=True` a parabolic fit across the peak bin and its
    neighbours is used, which beats the raw bin resolution fs/N by roughly an
    order of magnitude -- necessary to verify a generator to better than a bin.
    """
    freqs, mag = spectrum(x, fs, window="hann")
    k = int(np.argmax(mag))
    if not interpolate or k == 0 or k == mag.shape[0] - 1:
        return float(freqs[k])
    a, b, c = mag[k - 1], mag[k], mag[k + 1]
    denom = a - 2.0 * b + c
    delta = 0.0 if denom == 0 else 0.5 * (a - c) / denom
    df = freqs[1] - freqs[0]
    return float(freqs[k] + delta * df)


def frequency_by_zero_crossing(x: np.ndarray, fs: float) -> float:
    """Frequency from mean rising-zero-crossing interval, with linear sub-sample
    interpolation. Independent of the FFT path, so the two cross-check."""
    x = np.asarray(x, dtype=np.float64)
    x = x - x.mean()
    s = np.signbit(x)
    idx = np.flatnonzero(~s[1:] & s[:-1])  # negative -> positive
    if idx.size < 2:
        return 0.0
    frac = x[idx] / (x[idx] - x[idx + 1])
    crossings = idx + frac
    return float(fs / np.mean(np.diff(crossings)))


def thd(x: np.ndarray, fs: float, f0: float, n_harmonics: int = 10) -> float:
    """Total harmonic distortion as a ratio (not percent).

    sqrt(sum of squared harmonic amplitudes) / fundamental amplitude.
    A pure sine should read < 1e-6; a square wave reads about 0.483.
    """
    freqs, mag = spectrum(x, fs, window="blackman")
    df = freqs[1] - freqs[0]

    def amp_at(f: float) -> float:
        if f <= 0 or f >= freqs[-1]:
            return 0.0
        k = int(round(f / df))
        lo, hi = max(0, k - 2), min(mag.shape[0], k + 3)
        return float(mag[lo:hi].max())

    fund = amp_at(f0)
    if fund <= 0:
        return float("nan")
    harm = np.sqrt(sum(amp_at(f0 * h) ** 2 for h in range(2, n_harmonics + 1)))
    return float(harm / fund)


def snr_db(signal: np.ndarray, noisy: np.ndarray) -> float:
    """SNR in dB between a clean reference and a noisy observation."""
    signal = np.asarray(signal, dtype=np.float64)
    noise = np.asarray(noisy, dtype=np.float64) - signal
    ps, pn = float((signal**2).mean()), float((noise**2).mean())
    if pn == 0:
        return float("inf")
    return 10.0 * np.log10(ps / pn)


def spectrogram(
    x: np.ndarray, fs: float, *, nperseg: int = 1024, overlap: float = 0.5
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Short-time Fourier magnitude. Returns (times, freqs, magnitude[t, f])."""
    x = np.asarray(x, dtype=np.float64)
    step = max(1, int(nperseg * (1.0 - overlap)))
    starts = range(0, max(1, x.shape[0] - nperseg + 1), step)
    w = np.hanning(nperseg)
    rows, times = [], []
    for s in starts:
        seg = x[s : s + nperseg]
        if seg.shape[0] < nperseg:
            break
        rows.append(np.abs(np.fft.rfft(seg * w)) * 2.0 / (nperseg * w.mean()))
        times.append((s + nperseg / 2.0) / fs)
    freqs = np.fft.rfftfreq(nperseg, 1.0 / fs)
    return np.array(times), freqs, np.array(rows)


def track_sweep(x: np.ndarray, fs: float, *, nperseg: int = 1024) -> tuple[np.ndarray, np.ndarray]:
    """Recover the instantaneous-frequency track of a sweep. Returns (t, f)."""
    t, freqs, mag = spectrogram(x, fs, nperseg=nperseg)
    if mag.size == 0:
        return np.array([]), np.array([])
    peak = np.argmax(mag, axis=1)
    return t, freqs[peak]


def occupied_bandwidth(x: np.ndarray, fs: float, fraction: float = 0.99) -> tuple[float, float]:
    """Band containing `fraction` of total power. Returns (f_low, f_high)."""
    freqs, mag = spectrum(x, fs, window="hann")
    p = mag**2
    total = p.sum()
    if total <= 0:
        return 0.0, 0.0
    c = np.cumsum(p) / total
    lo_t = (1.0 - fraction) / 2.0
    lo = int(np.searchsorted(c, lo_t))
    hi = int(np.searchsorted(c, 1.0 - lo_t))
    return float(freqs[min(lo, freqs.size - 1)]), float(freqs[min(hi, freqs.size - 1)])


def peak_frequencies(
    x: np.ndarray, fs: float, n: int = 8, *, min_separation_hz: float = 0.0
) -> np.ndarray:
    """The `n` strongest spectral peaks, optionally enforcing a minimum spacing.

    Used to verify multi-carrier and lattice-modulation output: render k tones,
    then confirm exactly those k frequencies come back out.
    """
    freqs, mag = spectrum(x, fs, window="blackman")
    order = np.argsort(mag)[::-1]
    chosen: list[int] = []
    for k in order:
        if len(chosen) >= n:
            break
        if min_separation_hz > 0 and any(
            abs(freqs[k] - freqs[j]) < min_separation_hz for j in chosen
        ):
            continue
        chosen.append(int(k))
    return np.sort(freqs[np.array(chosen, dtype=int)]) if chosen else np.array([])
