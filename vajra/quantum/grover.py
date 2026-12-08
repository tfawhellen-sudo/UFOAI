"""Grover's algorithm on an exact statevector simulator.

Pure numpy -- no Qiskit required, though `to_qiskit()` emits an equivalent
circuit if you have it installed.

What Grover actually gives you, stated precisely so the speedup is not
oversold: for an unstructured search over N candidates with M solutions,
Grover finds a solution with high probability in O(sqrt(N/M)) oracle calls
where classical brute force needs O(N/M). That is a *quadratic* speedup, not
exponential, and it only applies when you have no structure to exploit. If
your frequency-search problem has gradients or monotonicity, classical
optimisation will beat Grover. Use this when the objective really is a black
box over a discrete set.

The amplitude of the marked states after k iterations is exactly
    sin((2k+1) * theta),  where sin(theta) = sqrt(M/N),
which is what `theoretical_success_probability` returns and what the
simulator reproduces to machine precision.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np


@dataclass
class GroverResult:
    """Outcome of a Grover run."""

    best_index: int
    probability: float
    iterations: int
    probabilities: np.ndarray
    oracle_calls: int

    def __repr__(self) -> str:  # pragma: no cover - display only
        return (
            f"GroverResult(best_index={self.best_index}, "
            f"probability={self.probability:.4f}, iterations={self.iterations}, "
            f"oracle_calls={self.oracle_calls})"
        )


def uniform_superposition(n_qubits: int) -> np.ndarray:
    """|s> = H^n |0>, the equal-amplitude state over all 2^n basis states."""
    n = 1 << n_qubits
    return np.full(n, 1.0 / np.sqrt(n), dtype=np.complex128)


def optimal_iterations(n_items: int, n_solutions: int = 1) -> int:
    """floor(pi/4 * sqrt(N/M)) -- the iteration count that maximises success.

    Overshooting makes things *worse*: the amplitude rotates past the solution
    subspace and back down. That non-monotonicity is the most common way
    Grover implementations get misused.
    """
    if n_solutions <= 0 or n_solutions > n_items:
        raise ValueError("n_solutions must lie in 1..n_items")
    theta = np.arcsin(np.sqrt(n_solutions / n_items))
    exact = (np.pi / 2 - theta) / (2 * theta)
    # Nudge before flooring: for N=4, M=1 the exact value is 1.0 but lands at
    # 0.9999999... in floating point, which would floor to zero iterations and
    # throw away a case Grover solves with certainty.
    return max(0, int(np.floor(exact + 1e-9)))


def theoretical_success_probability(
    n_items: int, n_solutions: int, iterations: int
) -> float:
    """Exact closed form: M/N * sin^2((2k+1) * theta) / sin^2(theta)."""
    theta = np.arcsin(np.sqrt(n_solutions / n_items))
    return float(np.sin((2 * iterations + 1) * theta) ** 2)


def _apply_oracle(state: np.ndarray, marked: np.ndarray) -> np.ndarray:
    """Phase oracle: flip the sign of marked amplitudes."""
    out = state.copy()
    out[marked] *= -1.0
    return out


def _apply_diffuser(state: np.ndarray) -> np.ndarray:
    """Grover diffusion operator 2|s><s| - I, i.e. inversion about the mean."""
    mean = state.mean()
    return 2.0 * mean - state


def search(
    n_qubits: int,
    predicate: Callable[[int], bool],
    *,
    iterations: int | None = None,
    return_state: bool = False,
) -> GroverResult:
    """Run Grover's algorithm over 2^n_qubits candidates.

    `predicate(i) -> bool` is the oracle; it is evaluated once per candidate
    up front (the simulator needs the full marked set), and `oracle_calls`
    reports the number of *algorithmic* oracle invocations a real quantum
    device would make, which is `iterations`.
    """
    n_items = 1 << n_qubits
    marked = np.array([i for i in range(n_items) if predicate(i)], dtype=np.int64)
    n_sol = marked.size
    if n_sol == 0:
        probs = np.abs(uniform_superposition(n_qubits)) ** 2
        return GroverResult(-1, 0.0, 0, probs, 0)

    k = optimal_iterations(n_items, n_sol) if iterations is None else int(iterations)
    state = uniform_superposition(n_qubits)
    for _ in range(k):
        state = _apply_diffuser(_apply_oracle(state, marked))

    probs = np.abs(state) ** 2
    best = int(np.argmax(probs))
    return GroverResult(
        best_index=best,
        probability=float(probs[marked].sum()),
        iterations=k,
        probabilities=probs if return_state else probs,
        oracle_calls=k,
    )


def search_frequency_set(
    candidates: np.ndarray,
    objective: Callable[[float], bool],
    *,
    iterations: int | None = None,
) -> tuple[float, GroverResult]:
    """Grover-search a list of candidate frequencies for one satisfying `objective`.

    The candidate list is padded up to the next power of two with entries that
    the oracle always rejects, which is the standard way to fit an arbitrary
    search space onto n qubits.
    """
    candidates = np.asarray(candidates, dtype=np.float64).reshape(-1)
    n_qubits = max(1, int(np.ceil(np.log2(max(2, candidates.size)))))
    size = 1 << n_qubits

    def pred(i: int) -> bool:
        return i < candidates.size and bool(objective(float(candidates[i])))

    res = search(n_qubits, pred, iterations=iterations)
    freq = float(candidates[res.best_index]) if 0 <= res.best_index < candidates.size else float("nan")
    return freq, res


def speedup_table(max_qubits: int = 14) -> list[dict[str, float]]:
    """Oracle-call comparison, single solution: Grover vs classical average.

    Classical expected calls for one solution in N items is (N+1)/2.
    """
    rows = []
    for n in range(2, max_qubits + 1):
        N = 1 << n
        g = optimal_iterations(N, 1)
        rows.append(
            {
                "qubits": n,
                "n_items": N,
                "grover_calls": g,
                "classical_avg_calls": (N + 1) / 2,
                "speedup": ((N + 1) / 2) / max(1, g),
                "success_probability": theoretical_success_probability(N, 1, g),
            }
        )
    return rows


def to_qiskit(n_qubits: int, marked: list[int]):  # pragma: no cover - optional dep
    """Build an equivalent Qiskit circuit, if Qiskit is installed.

    Kept optional on purpose: the numpy simulator above is exact and has no
    dependencies, so the test suite never needs Qiskit to run.
    """
    try:
        from qiskit import QuantumCircuit
        from qiskit.circuit.library import Statevector  # noqa: F401
    except ImportError as exc:
        raise ImportError(
            "Qiskit is not installed. `pip install qiskit` for the circuit "
            "export; the numpy simulator in this module needs no extras."
        ) from exc

    import numpy as _np

    qc = QuantumCircuit(n_qubits)
    qc.h(range(n_qubits))
    size = 1 << n_qubits
    diag = _np.ones(size)
    diag[_np.asarray(marked, dtype=int)] = -1.0
    k = optimal_iterations(size, len(marked))
    for _ in range(k):
        qc.diagonal(diag.tolist(), list(range(n_qubits)))
        qc.h(range(n_qubits))
        qc.x(range(n_qubits))
        qc.mcp(_np.pi, list(range(n_qubits - 1)), n_qubits - 1)
        qc.x(range(n_qubits))
        qc.h(range(n_qubits))
    qc.measure_all()
    return qc
