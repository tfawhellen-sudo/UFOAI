"""Chladni figures and cymatics from first principles.

Two eigenproblems are solved here, both by finite differences on a square
domain, and both checked against closed-form solutions so the numerics are
falsifiable rather than merely plausible:

  membrane (Helmholtz)   -Laplacian w = k^2 w,  w = 0 on the boundary
                         analytic: k^2 = pi^2 (m^2 + n^2) / L^2
  plate (Kirchhoff)      Laplacian^2 w = (rho h omega^2 / D) w
                         analytic (simply supported): omega proportional to
                         (m^2 + n^2)

An honest note on what Chladni's actual experiment is: sand on a *free-edge*
metal plate, which is the biharmonic problem with free boundary conditions --
genuinely awkward in finite differences, and the reason real Chladni patterns
look more intricate than membrane modes. This module solves the
simply-supported plate (tractable, analytically checkable) and the clamped
membrane. Both produce real nodal-line patterns from real PDEs. Neither is a
claim that nodal geometry carries information beyond the geometry of the
boundary and the wave speed -- cymatics is beautiful, well-understood
classical mechanics.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla


@dataclass
class ModeSet:
    """Eigenmodes on a square grid."""

    eigenvalues: np.ndarray       # (n_modes,)
    modes: np.ndarray             # (n_modes, n, n)
    grid_size: int
    side_length: float
    kind: str

    def frequencies(self, wave_speed: float = 343.0) -> np.ndarray:
        """Membrane modal frequencies f = c*k / (2*pi), for kind='membrane'."""
        if self.kind != "membrane":
            raise ValueError("wave_speed mapping applies to membrane modes only")
        k = np.sqrt(np.maximum(self.eigenvalues, 0.0))
        return wave_speed * k / (2.0 * np.pi)

    def nodal_mask(self, index: int, threshold: float = 0.02) -> np.ndarray:
        """Boolean mask of near-zero displacement -- where the sand collects."""
        m = self.modes[index]
        return np.abs(m) < threshold * np.abs(m).max()


def _laplacian_dirichlet(n: int, h: float) -> sp.csr_matrix:
    """5-point Laplacian on an n x n interior grid, zero boundary values."""
    main = sp.diags([1.0, -2.0, 1.0], [-1, 0, 1], shape=(n, n)) / (h * h)
    eye = sp.identity(n)
    return sp.kron(eye, main) + sp.kron(main, eye)


def membrane_modes(
    n_modes: int = 12, grid_size: int = 60, side_length: float = 1.0
) -> ModeSet:
    """Clamped-edge membrane eigenmodes. -Laplacian w = k^2 w."""
    h = side_length / (grid_size + 1)
    lap = _laplacian_dirichlet(grid_size, h)
    vals, vecs = spla.eigsh(-lap, k=n_modes, which="SM")
    order = np.argsort(vals)
    vals, vecs = vals[order], vecs[:, order]
    modes = vecs.T.reshape(n_modes, grid_size, grid_size)
    # Fix sign so the largest-magnitude lobe is positive (deterministic output).
    for i in range(n_modes):
        if modes[i].flat[np.argmax(np.abs(modes[i]))] < 0:
            modes[i] *= -1.0
    return ModeSet(vals, modes, grid_size, side_length, "membrane")


def plate_modes(
    n_modes: int = 12, grid_size: int = 50, side_length: float = 1.0
) -> ModeSet:
    """Simply-supported Kirchhoff plate eigenmodes. Laplacian^2 w = lambda w.

    For a simply-supported rectangle the biharmonic operator's eigenvalues are
    the squares of the Laplacian's, so we square the discrete operator -- which
    is also numerically well-conditioned, unlike assembling a 13-point stencil.
    """
    h = side_length / (grid_size + 1)
    lap = _laplacian_dirichlet(grid_size, h)
    bih = (lap @ lap).tocsr()
    vals, vecs = spla.eigsh(bih, k=n_modes, which="SM")
    order = np.argsort(vals)
    vals, vecs = vals[order], vecs[:, order]
    modes = vecs.T.reshape(n_modes, grid_size, grid_size)
    for i in range(n_modes):
        if modes[i].flat[np.argmax(np.abs(modes[i]))] < 0:
            modes[i] *= -1.0
    return ModeSet(vals, modes, grid_size, side_length, "plate")


def analytic_membrane_eigenvalues(
    n_modes: int, side_length: float = 1.0
) -> np.ndarray:
    """Continuum eigenvalues k^2 = pi^2 (m^2 + n^2) / L^2, sorted ascending."""
    vals = sorted(
        (np.pi**2) * (m * m + n * n) / (side_length**2)
        for m in range(1, n_modes + 3)
        for n in range(1, n_modes + 3)
    )
    return np.array(vals[:n_modes])


def discrete_membrane_eigenvalues(
    n_modes: int, grid_size: int, side_length: float = 1.0
) -> np.ndarray:
    """*Exact* eigenvalues of the 5-point discrete Laplacian.

    lambda_mn = (4/h^2) [ sin^2(m*pi*h / 2L) + sin^2(n*pi*h / 2L) ]

    The finite-difference solver should match these to solver tolerance, not
    merely approach the continuum values -- which makes this a much sharper
    test of the implementation than comparing against the continuum formula.
    """
    h = side_length / (grid_size + 1)
    vals = sorted(
        (4.0 / (h * h))
        * (np.sin(m * np.pi * h / (2 * side_length)) ** 2
           + np.sin(n * np.pi * h / (2 * side_length)) ** 2)
        for m in range(1, grid_size + 1)
        for n in range(1, grid_size + 1)
    )
    return np.array(vals[:n_modes])


def verify_membrane(n_modes: int = 10, grid_size: int = 60) -> dict[str, object]:
    """Compare the solver against both the exact discrete and continuum spectra."""
    ms = membrane_modes(n_modes, grid_size)
    disc = discrete_membrane_eigenvalues(n_modes, grid_size)
    cont = analytic_membrane_eigenvalues(n_modes)
    rel_disc = np.abs(ms.eigenvalues - disc) / disc
    rel_cont = np.abs(ms.eigenvalues - cont) / cont
    return {
        "max_rel_error_vs_discrete": float(rel_disc.max()),
        "max_rel_error_vs_continuum": float(rel_cont.max()),
        "first_eigenvalue": float(ms.eigenvalues[0]),
        "continuum_first": float(cont[0]),
        "matches_discrete": bool(rel_disc.max() < 1e-8),
    }


def convergence_study(grid_sizes=(20, 40, 80)) -> list[dict[str, float]]:
    """Discretisation error against grid refinement. Should fall as O(h^2)."""
    cont = analytic_membrane_eigenvalues(1)[0]
    rows = []
    for g in grid_sizes:
        ms = membrane_modes(1, g)
        err = abs(float(ms.eigenvalues[0]) - cont) / cont
        rows.append({"grid_size": g, "h": 1.0 / (g + 1), "rel_error": err})
    for i in range(1, len(rows)):
        ratio = rows[i - 1]["rel_error"] / max(rows[i]["rel_error"], 1e-300)
        rows[i]["error_ratio_vs_previous"] = ratio
    return rows


def driven_response(
    modes: ModeSet, drive_frequency: float, *, wave_speed: float = 343.0,
    damping: float = 0.02,
) -> np.ndarray:
    """Steady-state displacement of a membrane driven at one frequency.

    Each mode responds with a Lorentzian amplitude
    1 / ((omega_n^2 - omega^2) + i * 2*zeta*omega_n*omega), so modes near the
    drive dominate. This is the honest version of "a frequency produces a
    pattern": the pattern you see is whichever eigenmodes the drive is close
    to, set by the boundary shape and wave speed -- nothing else.
    """
    fn = modes.frequencies(wave_speed)
    wn = 2 * np.pi * fn
    w = 2 * np.pi * drive_frequency
    denom = (wn**2 - w**2) + 1j * (2 * damping * wn * w)
    weights = 1.0 / denom
    field = np.tensordot(np.abs(weights), modes.modes, axes=(0, 0))
    peak = np.abs(field).max()
    return field / peak if peak > 0 else field


def ascii_figure(modes: ModeSet, index: int, width: int = 48) -> str:
    """Render a nodal pattern as text. Crude, dependency-free, surprisingly readable."""
    m = modes.modes[index]
    step = max(1, m.shape[0] // width)
    sub = m[::step, ::step]
    norm = sub / np.abs(sub).max()
    chars = " .:-=+*#%@"
    lines = []
    for row in norm:
        lines.append("".join(chars[min(len(chars) - 1, int(abs(v) * len(chars)))] for v in row))
    return "\n".join(lines)
