"""Deterministic image-to-frequency mapping.

What this is: a reproducible, documented transform from image statistics to a
set of audio frequencies. Given the same image and the same parameters it
returns the same frequencies, and every step is inspectable.

What this is not: a claim that an image "contains" those frequencies, or that
playing them transmits the image's content to anything. The mapping is a
*choice*, like choosing a colour map for a heatmap. It is useful because it is
deterministic and invertible-ish, which makes it good for sonification,
generative composition and reproducible art -- not because colour is secretly
sound.

The one physically honest part is the colour mapping. A colour really does
correspond to a light frequency (red ~ 650 nm ~ 4.6e14 Hz). Dividing by 2^n
until it lands in the audible band is *octave reduction*, a well-defined
operation that preserves pitch class. So "red maps to this audio tone" is a
precise statement about a chosen number of octave divisions, not a mystical
correspondence. The required n is about 40 -- which is itself the honest
measure of how far apart light and sound really are.

Spatial frequencies are handled properly too: an image's 2-D power spectrum
has real dominant spatial frequencies in cycles-per-image-width, and those
become temporal frequencies only once you fix a scan rate. The scan rate is an
explicit parameter here, not hidden.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

#: Approximate dominant wavelengths (nm) for named hues.
HUE_WAVELENGTHS_NM = {
    "red": 650.0,
    "orange": 600.0,
    "yellow": 580.0,
    "green": 530.0,
    "cyan": 490.0,
    "blue": 460.0,
    "violet": 410.0,
}

SPEED_OF_LIGHT = 2.997_924_58e8  # m/s
GOLDEN_RATIO = (1.0 + np.sqrt(5.0)) / 2.0


@dataclass
class FrequencySignature:
    """Everything extracted from one image, with each field's basis recorded."""

    colour_tones: dict[str, float] = field(default_factory=dict)
    spatial_tones: np.ndarray = field(default_factory=lambda: np.array([]))
    edge_orientation_tones: np.ndarray = field(default_factory=lambda: np.array([]))
    phi_ratios_found: list[dict[str, float]] = field(default_factory=list)
    luminance_envelope: np.ndarray = field(default_factory=lambda: np.array([]))
    octave_divisions_used: int = 0
    scan_rate_hz: float = 0.0
    provenance: str = (
        "DERIVED_MATHEMATICAL -- deterministic transform of image statistics. "
        "Asserts no physical or biological effect."
    )

    def all_frequencies(self) -> np.ndarray:
        parts = [
            np.array(list(self.colour_tones.values())),
            np.asarray(self.spatial_tones),
            np.asarray(self.edge_orientation_tones),
        ]
        present = [p for p in parts if p.size]
        if not present:
            return np.array([])
        return np.unique(np.round(np.concatenate(present), 4))


def octave_reduce(
    frequency_hz: float, f_min: float = 20.0, f_max: float = 20_000.0
) -> tuple[float, int]:
    """Halve (or double) a frequency until it lands in [f_min, f_max].

    Returns (reduced_frequency, n_divisions). Pitch class is preserved exactly,
    since every step is a factor of two.
    """
    f = float(frequency_hz)
    n = 0
    if f <= 0:
        return 0.0, 0
    while f > f_max:
        f /= 2.0
        n += 1
    while f < f_min:
        f *= 2.0
        n -= 1
    return f, n


def wavelength_to_audio(wavelength_nm: float) -> tuple[float, int]:
    """Light wavelength -> octave-reduced audio frequency, with the exponent."""
    f_light = SPEED_OF_LIGHT / (wavelength_nm * 1e-9)
    return octave_reduce(f_light)


def colour_tones(
    rgb: np.ndarray, *, n_colours: int = 5, seed: int = 0
) -> dict[str, float]:
    """Dominant colours by k-means, each mapped to an octave-reduced tone."""
    pix = np.asarray(rgb, dtype=np.float64).reshape(-1, 3)
    if pix.shape[0] > 20_000:  # subsample for speed, deterministically
        idx = np.linspace(0, pix.shape[0] - 1, 20_000).astype(int)
        pix = pix[idx]
    rng = np.random.default_rng(seed)
    centres = pix[rng.choice(pix.shape[0], n_colours, replace=False)]
    for _ in range(25):
        d = ((pix[:, None, :] - centres[None, :, :]) ** 2).sum(axis=2)
        lab = np.argmin(d, axis=1)
        new = np.array([
            pix[lab == k].mean(axis=0) if np.any(lab == k) else centres[k]
            for k in range(n_colours)
        ])
        if np.allclose(new, centres):
            break
        centres = new
    counts = np.array([(lab == k).sum() for k in range(n_colours)])
    order = np.argsort(counts)[::-1]

    out: dict[str, float] = {}
    for rank, k in enumerate(order):
        r, g, b = centres[k]
        name = _nearest_hue(r, g, b)
        f, _ = wavelength_to_audio(HUE_WAVELENGTHS_NM[name])
        out[f"{rank}_{name}_rgb({int(r)},{int(g)},{int(b)})"] = round(f, 4)
    return out


def _nearest_hue(r: float, g: float, b: float) -> str:
    """Map an RGB triple to the nearest named hue by HSV hue angle."""
    mx, mn = max(r, g, b), min(r, g, b)
    if mx == mn:
        return "green"  # achromatic; pick the band centre
    d = mx - mn
    if mx == r:
        h = (60 * ((g - b) / d) + 360) % 360
    elif mx == g:
        h = 60 * ((b - r) / d) + 120
    else:
        h = 60 * ((r - g) / d) + 240
    bands = [(0, "red"), (30, "orange"), (60, "yellow"), (120, "green"),
             (180, "cyan"), (240, "blue"), (280, "violet"), (360, "red")]
    best = min(bands, key=lambda bd: min(abs(h - bd[0]), 360 - abs(h - bd[0])))
    return best[1]


def spatial_tones(
    gray: np.ndarray, *, scan_rate_hz: float = 50.0, n_peaks: int = 8
) -> np.ndarray:
    """Dominant spatial frequencies converted to temporal frequencies.

    The 2-D power spectrum is radially averaged to give power per
    cycles-per-image-width; the strongest radii are multiplied by `scan_rate_hz`
    (image widths swept per second) to become audio frequencies. The scan rate
    is the physical bridge between space and time and it is an explicit
    argument, because there is no canonical value.
    """
    g = np.asarray(gray, dtype=np.float64)
    g = g - g.mean()
    win = np.outer(np.hanning(g.shape[0]), np.hanning(g.shape[1]))
    spec = np.abs(np.fft.fftshift(np.fft.fft2(g * win))) ** 2
    cy, cx = np.array(spec.shape) // 2
    yy, xx = np.indices(spec.shape)
    r = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2).astype(int)
    nbins = min(cy, cx)
    radial = np.array([spec[r == k].mean() if np.any(r == k) else 0.0 for k in range(1, nbins)])
    if radial.size == 0:
        return np.array([])
    peaks = np.argsort(radial)[::-1][:n_peaks] + 1  # cycles per image
    return np.sort(peaks.astype(np.float64) * float(scan_rate_hz))


def edge_orientation_tones(
    gray: np.ndarray, *, f_min: float = 100.0, f_max: float = 8000.0, n_bins: int = 12
) -> np.ndarray:
    """Map the edge-orientation histogram onto a log-frequency scale.

    Sobel gradients give an orientation histogram over [0, pi); each populated
    bin becomes one tone, weighted by edge energy. Strongly geometric images
    (mandalas, yantras, lattice diagrams) produce sharply peaked histograms and
    therefore a sparse, harmonically clean tone set -- which is a real and
    checkable property of the image, not an interpretation of it.
    """
    g = np.asarray(gray, dtype=np.float64)
    kx = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float64)
    ky = kx.T
    gx = _convolve2d(g, kx)
    gy = _convolve2d(g, ky)
    mag = np.hypot(gx, gy)
    ang = np.mod(np.arctan2(gy, gx), np.pi)
    hist, _ = np.histogram(ang, bins=n_bins, range=(0.0, np.pi), weights=mag)
    if hist.sum() <= 0:
        return np.array([])
    keep = hist > hist.max() * 0.25
    t = np.linspace(0.0, 1.0, n_bins)
    freqs = f_min * (f_max / f_min) ** t
    return np.sort(freqs[keep])


def _convolve2d(img: np.ndarray, kernel: np.ndarray) -> np.ndarray:
    """Minimal 'valid' 2-D convolution via stride tricks (no scipy needed)."""
    kh, kw = kernel.shape
    h, w = img.shape
    if h < kh or w < kw:
        return np.zeros((max(h - kh + 1, 0), max(w - kw + 1, 0)))
    shape = (h - kh + 1, w - kw + 1, kh, kw)
    strides = img.strides + img.strides
    windows = np.lib.stride_tricks.as_strided(img, shape=shape, strides=strides)
    return np.einsum("ijkl,kl->ij", windows, kernel)


def find_phi_ratios(
    gray: np.ndarray, *, tolerance: float = 0.02
) -> list[dict[str, float]]:
    """Report golden-ratio relationships that are actually present.

    Checks the overall aspect ratio and the ratios between the strongest
    projection peaks along each axis. Reports only matches inside `tolerance`,
    and reports an empty list when there are none -- the point being that this
    function is allowed to say "no phi here", which is what makes a positive
    result mean anything.
    """
    g = np.asarray(gray, dtype=np.float64)
    found: list[dict[str, float]] = []
    h, w = g.shape
    for num, den, label in ((w, h, "aspect_w/h"), (h, w, "aspect_h/w")):
        ratio = num / den
        if abs(ratio - GOLDEN_RATIO) / GOLDEN_RATIO <= tolerance:
            found.append({"what": label, "ratio": ratio,
                          "deviation_pct": 100 * abs(ratio - GOLDEN_RATIO) / GOLDEN_RATIO})
    for axis, label in ((0, "vertical_peaks"), (1, "horizontal_peaks")):
        proj = g.sum(axis=axis)
        proj = proj - proj.mean()
        idx = np.argsort(np.abs(proj))[::-1][:4]
        idx = np.sort(idx[idx > 0])
        for i in range(len(idx) - 1):
            if idx[i] == 0:
                continue
            ratio = float(idx[i + 1] / idx[i])
            if abs(ratio - GOLDEN_RATIO) / GOLDEN_RATIO <= tolerance:
                found.append({"what": label, "ratio": ratio,
                              "deviation_pct": 100 * abs(ratio - GOLDEN_RATIO) / GOLDEN_RATIO})
    return found


def analyse(
    image: np.ndarray, *, scan_rate_hz: float = 50.0, n_colours: int = 5
) -> FrequencySignature:
    """Full pipeline. `image` is (H, W, 3) uint8/float or (H, W) grayscale."""
    arr = np.asarray(image)
    if arr.ndim == 3:
        rgb = arr[..., :3].astype(np.float64)
        gray = rgb @ np.array([0.2126, 0.7152, 0.0722])
        cols = colour_tones(rgb, n_colours=n_colours)
    else:
        gray = arr.astype(np.float64)
        cols = {}
    _, n_oct = wavelength_to_audio(HUE_WAVELENGTHS_NM["green"])
    return FrequencySignature(
        colour_tones=cols,
        spatial_tones=spatial_tones(gray, scan_rate_hz=scan_rate_hz),
        edge_orientation_tones=edge_orientation_tones(gray),
        phi_ratios_found=find_phi_ratios(gray),
        luminance_envelope=gray.mean(axis=0) / max(gray.max(), 1e-12),
        octave_divisions_used=n_oct,
        scan_rate_hz=scan_rate_hz,
    )


def render_signature(
    sig: FrequencySignature, duration: float = 2.0, sample_rate: float = 48_000.0
) -> np.ndarray:
    """Additively synthesise a signature's tones, shaped by the luminance envelope."""
    from ..dsp.synth import DDS, Channel

    freqs = sig.all_frequencies()
    freqs = freqs[(freqs >= 20.0) & (freqs <= sample_rate / 2.0)]
    if freqs.size == 0:
        return np.zeros(int(duration * sample_rate))
    dds = DDS(sample_rate=sample_rate)
    out = dds.multi_carrier(
        [Channel(frequency=float(f), amplitude=1.0 / np.sqrt(freqs.size)) for f in freqs],
        duration, normalise=True,
    )
    env = sig.luminance_envelope
    if env.size > 1:
        shaped = np.interp(np.linspace(0, 1, out.size), np.linspace(0, 1, env.size), env)
        out = out * (0.3 + 0.7 * shaped)
    peak = float(np.abs(out).max())
    return out / peak if peak > 0 else out
