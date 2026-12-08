"""End-to-end demonstration. Run: python -m vajra.demo

Every number this prints is computed live, and every claim it makes is backed
by a test in tests/. Nothing is hardcoded for display.
"""

from __future__ import annotations

import numpy as np

from . import frequencies as F
from . import hardware as hw
from .algebra import octonion, quaternion
from .dsp import analysis as an
from .dsp import modulation as mod
from .dsp.synth import DDS, Channel
from .imaging import image_freq as IF
from .lattice import e8, golay, leech
from .physics import aharonov_bohm as ab
from .physics import chladni
from .quantum import bb84, grover

RULE = "=" * 72


def _h(title: str) -> None:
    print(f"\n{RULE}\n  {title}\n{RULE}")


def demo_lattices() -> None:
    _h("1. LATTICES AND CODES  (theorems -- verified, not asserted)")
    print(f"  Golay G24 weight enumerator : {golay.weight_distribution()}")
    print(f"    is the unique G24 spectrum : {golay.verify_weight_distribution()}")
    print(f"    octads (Steiner S(5,8,24)) : {golay.octads().shape[0]}")
    print(f"  E8 roots                     : {e8.roots().shape[0]}, all norm 2")
    print(f"    Gram determinant           : {np.linalg.det(e8.gram_matrix()):.6f}  (unimodular)")
    print(f"    shell counts = 240*sigma3  : {e8.verify_theta_series(8)}")
    print(f"    {e8.shell_counts(8)}")
    rng = np.random.default_rng(1)
    pts = rng.uniform(-20, 20, size=(20_000, 8))
    q = np.array([e8.nearest_lattice_point(p) for p in pts])
    gain = 10 * np.log10(
        ((pts - np.rint(pts)) ** 2).sum(1).mean() / ((pts - q) ** 2).sum(1).mean()
    )
    mse = ((pts - q) ** 2).sum(1).mean()
    pred = 8.0 * e8.NORMALISED_SECOND_MOMENT
    print(f"    quantiser total MSE        : {mse:.6f}  vs 8G = {pred:.6f} "
          f"({100 * abs(mse - pred) / pred:.2f}% -- decodes to true nearest point)")
    print(f"    quantiser gain vs scalar   : {gain:.3f} dB "
          f"(theory {e8.THEORETICAL_GRANULAR_GAIN_DB:.3f} dB)")
    v = leech.verify_minimal_vectors()
    print(f"  Leech minimal vectors        : {v['count']:,}  (kissing number)")
    print(f"    shape classes              : {v['shape_counts']}")
    print(f"    all pass independent test  : {v['all_satisfy_membership']}")


def demo_algebra() -> None:
    _h("2. DIVISION ALGEBRAS")
    r = octonion.verify_algebra(trials=300)
    print(f"  octonion norm multiplicative : {r['norm_multiplicative']}")
    print(f"  alternative (left and right) : {r['left_alternative']} / {r['right_alternative']}")
    print(f"  Moufang identity             : {r['moufang']}")
    print(f"  associative                  : {r['is_associative']}  (max associator {r['max_associator']:.1f})")
    print("    -> non-associativity means modulation stage ORDER is recoverable")
    qq = quaternion.from_axis_angle([0, 0, 1], np.pi / 2)
    print(f"  quaternion 90deg z-rotation   : x -> {np.round(quaternion.rotate(qq, [1, 0, 0]), 9)}")


def demo_synthesis() -> None:
    _h("3. SYNTHESIS -- commanded vs MEASURED")
    fs = 192_000.0
    d = DDS(sample_rate=fs)
    print(f"  {'commanded':>12} {'FFT':>12} {'zero-cross':>12} {'THD':>10}")
    for f0 in (50.0, 440.0, 1234.5, 10_000.0):
        y = d.render(Channel(frequency=f0), 1.0)
        print(f"  {f0:>12.1f} {an.dominant_frequency(y, fs):>12.3f} "
              f"{an.frequency_by_zero_crossing(y, fs):>12.3f} {an.thd(y, fs, f0):>10.2e}")
    tones = [3100.0, 6000.0, 14_300.0, 20_000.0]
    y = d.multi_carrier([Channel(frequency=f) for f in tones], 1.0, normalise=False)
    got = an.peak_frequencies(y, fs, n=4, min_separation_hz=500)
    print(f"  multi-carrier commanded      : {tones}")
    print(f"  multi-carrier recovered      : {[round(float(g), 3) for g in got]}")
    print(f"  AD9833 resolution (25 MHz)   : {hw.AD9833_RESOLUTION_HZ:.7f} Hz")
    print(f"    3.1 MHz is achievable as   : {hw.achievable_frequency(3.1e6):.6f} Hz "
          f"(error {hw.quantisation_error(3.1e6):+.6f} Hz)")


def demo_coding() -> None:
    _h("4. GOLAY-CODED MFSK -- the one scheme with a real engineering win")
    m = mod.GolayMFSK(sample_rate=48_000.0, symbol_duration=0.02)
    print(f"  24 orthogonal tone slots     : {m.tone_frequencies()[:6].astype(int)} ... Hz")
    n_sym = 500
    n_bits = n_sym * 12
    print(f"  {n_sym} symbols/point = {n_bits} payload bits. Error COUNTS are shown")
    print("  because the ratio is a quotient of two small counts at high SNR --")
    print("  quoting it without the counts would be false precision.")
    print(f"  {'SNR dB':>8} {'coded':>16} {'uncoded':>16}   verdict")
    for snr in (-12.0, -9.0, -6.0, -3.0):
        c = m.measure_ber(n_symbols=n_sym, snr_db=snr, seed=0, coded=True)
        u = m.measure_ber(n_symbols=n_sym, snr_db=snr, seed=0, coded=False)
        ec, eu = c * n_bits, u * n_bits
        if c == 0.0 and u == 0.0:
            verdict = "both clean: nothing to fix"
        elif c == 0.0:
            verdict = "code fixes every error"
        elif c < u:
            rel = np.sqrt(1 / max(ec, 1) + 1 / max(eu, 1))
            verdict = f"{u / c:.1f}x +/- {u / c * rel:.1f} fewer errors"
        else:
            verdict = "below threshold: code HURTS"
        print(f"  {snr:>8.0f} {c:>9.5f}({ec:>4.0f}) {u:>9.5f}({eu:>4.0f})   {verdict}")
    print(f"  E8 constellation min distance: {mod.E8Constellation().minimum_distance():.6f} (= sqrt 2)")
    print(f"  Leech bits per symbol        : {mod.LeechConstellation().bits_per_symbol():.3f}")


def demo_quantum() -> None:
    _h("5. QUANTUM")
    res = grover.search(10, lambda i: i == 777)
    print(f"  Grover N=1024, 1 marked      : found {res.best_index} in {res.iterations} oracle calls")
    print(f"    simulated P(success)       : {res.probability:.6f}")
    print(f"    closed form                : {grover.theoretical_success_probability(1024, 1, res.iterations):.6f}")
    print(f"    classical would need       : ~{(1024 + 1) / 2:.0f} calls  ({(1024 + 1) / 2 / res.iterations:.1f}x)")
    over = grover.search(10, lambda i: i == 777, iterations=2 * res.iterations)
    print(f"    at 2x iterations           : {over.probability:.6f}  (NOT monotone -- overshoot)")
    s = bb84.detection_study(8192, trials=8)
    print(f"  BB84 QBER, clean channel     : {s['mean_qber_clean']:.4f}")
    print(f"  BB84 QBER, intercept-resend  : {s['mean_qber_with_eve']:.4f}  (theory {s['expected_qber_with_eve']})")
    print(f"    eavesdropper detected      : {s['detection_rate'] * 100:.0f}% of sessions")
    print(f"    secure key rate, clean     : {s['secure_key_rate_clean']:.4f}")
    print(f"    secure key rate, attacked  : {s['secure_key_rate_with_eve']:.4f}")


def demo_physics() -> None:
    _h("6. PHYSICS")
    r = chladni.verify_membrane(10, 60)
    print(f"  Chladni vs exact discrete    : max rel error {r['max_rel_error_vs_discrete']:.2e}")
    print(f"  Chladni vs continuum         : max rel error {r['max_rel_error_vs_continuum']:.2e}")
    ratios = [row.get("error_ratio_vs_previous") for row in chladni.convergence_study((20, 40, 80))]
    print(f"  convergence ratio per halving: {[f'{x:.2f}' for x in ratios if x]}  (4.0 == O(h^2))")
    print()
    print(f"  AB phase at one flux quantum : {ab.magnetic_ab_phase(ab.FLUX_PERIOD_E) / np.pi:.4f} pi  "
          f"(h/e = {ab.FLUX_PERIOD_E:.4e} Wb)")
    t = np.linspace(0, 1e-3, 1000)
    obs = ab.observable_phase(ab.electric_ab_phase(np.full_like(t, 1e-6), t[1] - t[0]))
    print(f"  electric scalar AB, 1uV x 1ms: {obs['full_fringes']:,.0f} full fringes")
    print(f"    only this is observable    : {obs['observable_phase_rad']:.4f} rad (mod 2pi)")
    print()
    ns = ab.no_signalling_test(64)
    es = ab.entanglement_summary()
    print("  THE NULL TEST")
    print(f"    CHSH S                     : {es['chsh_S']:.6f}  (classical max 2, Tsirelson {es['tsirelson_bound']:.4f})")
    print(f"    Bell inequality violated   : {es['violates_bell_inequality']}  <- real nonlocal correlation")
    print(f"    Bob's marginal across 64   : deviation {ns['max_deviation_across_all_angles']:.2e}")
    print(f"    usable as a channel        : {not ns['bob_marginal_is_invariant']}  <- NO signalling")


def demo_frequencies() -> None:
    _h("7. FREQUENCY DATABASE -- provenance is mandatory")
    for status, n in F.status_summary().items():
        print(f"  {status:<24} {n:>3}")
    print(f"\n  entries carrying a warning   : {sum(1 for e in F.all_entries() if e.requires_warning)}"
          f" of {len(F.all_entries())}")
    bx = [e for e in F.all_entries() if "BX" in e.name][0]
    try:
        F.assert_not_medical(bx)
        print("  INTERLOCK FAILED")
    except F.TherapeuticClaimError:
        print(f"  interlock on {bx.name!r}: raised correctly")
    try:
        F.FrequencyEntry(528.0, "x", "y", F.ValidationStatus.FOLKLORE,
                         source="a blog", therapeutic_claim="cures things")
        print("  CLAIM GUARD FAILED")
    except ValueError:
        print("  unsourced therapeutic claim  : rejected at construction time")


def demo_imaging() -> None:
    _h("8. IMAGE -> FREQUENCY (a documented convention, not a discovery)")
    print("  how far light really is from sound:")
    for name in ("red", "green", "violet"):
        wl = IF.HUE_WAVELENGTHS_NM[name]
        f, n = IF.wavelength_to_audio(wl)
        print(f"    {name:<7} {wl:.0f} nm = {IF.SPEED_OF_LIGHT / (wl * 1e-9):.3e} Hz "
              f"-> {f:8.1f} Hz after {n} octave halvings")
    h = 120
    w = int(round(h * IF.GOLDEN_RATIO))
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot(yy - h / 2, xx - w / 2)
    img = np.zeros((h, w, 3), dtype=np.uint8)
    img[..., 0] = (127 * (1 + np.sin(r / 4))).astype(np.uint8)
    img[..., 2] = (127 * (1 + np.cos(r / 7))).astype(np.uint8)
    sig = IF.analyse(img, scan_rate_hz=50.0)
    print(f"  radial test image {img.shape[1]}x{img.shape[0]}, aspect {w / h:.4f}")
    print(f"    spatial tones (Hz)         : {sig.spatial_tones.astype(int)}")
    phi = ", ".join(f"{d['what']}={d['ratio']:.4f}" for d in sig.phi_ratios_found)
    print(f"    phi ratios actually found  : {phi or 'none'}")
    print(f"    total distinct frequencies : {sig.all_frequencies().size}")
    print(f"    deterministic              : "
          f"{np.array_equal(sig.all_frequencies(), IF.analyse(img, scan_rate_hz=50.0).all_frequencies())}")


def main() -> None:
    print("\n  VAJRA-QUANTUM  --  live verification run")
    print("  Every figure below is computed now. See docs/PHYSICS_AUDIT.md for")
    print("  what each result does and does not support.")
    demo_lattices()
    demo_algebra()
    demo_synthesis()
    demo_coding()
    demo_quantum()
    demo_physics()
    demo_frequencies()
    demo_imaging()
    print(f"\n{RULE}")
    print("  NOT A MEDICAL DEVICE. See hardware/SAFETY.md before connecting")
    print("  anything to an amplifier, an electrode, or a person.")
    print(f"{RULE}\n")


if __name__ == "__main__":
    main()
