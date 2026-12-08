"""Quaternion algebra H and quaternion-parameterised signal modulation.

Quaternions are a genuine 4-dimensional associative normed division algebra.
They are the right tool for composing rotations without gimbal lock, and for
carrying a 4-vector of correlated modulation parameters along a smooth path.

Historical note: Maxwell's 1873 *Treatise* did use quaternion notation, and
Heaviside and Gibbs did recast it in vector calculus. That is a change of
notation, not a loss of physics -- the two formulations are mathematically
equivalent and predict identical fields. Nothing is hidden in the quaternion
form that the vector form cannot express. See docs/PHYSICS_AUDIT.md.

Arrays are (..., 4) with component order (w, x, y, z).
"""

from __future__ import annotations

import numpy as np

IDENTITY = np.array([1.0, 0.0, 0.0, 0.0])


def multiply(p: np.ndarray, q: np.ndarray) -> np.ndarray:
    """Hamilton product, broadcasting over leading axes."""
    p = np.asarray(p, dtype=np.float64)
    q = np.asarray(q, dtype=np.float64)
    pw, px, py, pz = p[..., 0], p[..., 1], p[..., 2], p[..., 3]
    qw, qx, qy, qz = q[..., 0], q[..., 1], q[..., 2], q[..., 3]
    return np.stack(
        [
            pw * qw - px * qx - py * qy - pz * qz,
            pw * qx + px * qw + py * qz - pz * qy,
            pw * qy - px * qz + py * qw + pz * qx,
            pw * qz + px * qy - py * qx + pz * qw,
        ],
        axis=-1,
    )


def conjugate(q: np.ndarray) -> np.ndarray:
    q = np.asarray(q, dtype=np.float64).copy()
    q[..., 1:] *= -1.0
    return q


def norm(q: np.ndarray) -> np.ndarray:
    return np.linalg.norm(np.asarray(q, dtype=np.float64), axis=-1)


def inverse(q: np.ndarray) -> np.ndarray:
    q = np.asarray(q, dtype=np.float64)
    n2 = (q**2).sum(axis=-1, keepdims=True)
    return conjugate(q) / n2


def normalize(q: np.ndarray) -> np.ndarray:
    q = np.asarray(q, dtype=np.float64)
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


def exp(q: np.ndarray) -> np.ndarray:
    """Quaternion exponential. exp(v) for pure v is a unit rotation quaternion."""
    q = np.asarray(q, dtype=np.float64)
    w, v = q[..., 0], q[..., 1:]
    vn = np.linalg.norm(v, axis=-1, keepdims=True)
    ew = np.exp(w)[..., None]
    safe = np.where(vn > 1e-12, vn, 1.0)
    vec = ew * v / safe * np.sin(vn)
    scal = ew[..., 0] * np.cos(vn[..., 0])
    return np.concatenate([scal[..., None], vec], axis=-1)


def log(q: np.ndarray) -> np.ndarray:
    """Quaternion logarithm, inverse of `exp` on the unit sphere."""
    q = np.asarray(q, dtype=np.float64)
    n = np.linalg.norm(q, axis=-1, keepdims=True)
    w, v = q[..., :1], q[..., 1:]
    vn = np.linalg.norm(v, axis=-1, keepdims=True)
    safe = np.where(vn > 1e-12, vn, 1.0)
    theta = np.arctan2(vn, w)
    return np.concatenate([np.log(n), v / safe * theta], axis=-1)


def from_axis_angle(axis: np.ndarray, angle: float | np.ndarray) -> np.ndarray:
    axis = np.asarray(axis, dtype=np.float64)
    axis = axis / np.linalg.norm(axis, axis=-1, keepdims=True)
    half = np.asarray(angle, dtype=np.float64) / 2.0
    return np.concatenate(
        [np.cos(half)[..., None], axis * np.sin(half)[..., None]], axis=-1
    )


def to_rotation_matrix(q: np.ndarray) -> np.ndarray:
    """3x3 rotation matrix of a unit quaternion."""
    w, x, y, z = normalize(q)
    return np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
            [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
            [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)],
        ]
    )


def rotate(q: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Rotate a 3-vector by a unit quaternion: v' = q v q^-1."""
    v = np.asarray(v, dtype=np.float64)
    pure = np.concatenate([np.zeros(v.shape[:-1] + (1,)), v], axis=-1)
    return multiply(multiply(q, pure), conjugate(normalize(q)))[..., 1:]


def slerp(q0: np.ndarray, q1: np.ndarray, t: np.ndarray) -> np.ndarray:
    """Constant-angular-velocity interpolation on the unit quaternion sphere."""
    q0, q1 = normalize(q0), normalize(q1)
    dot = float(np.dot(q0, q1))
    if dot < 0.0:  # take the short way round
        q1, dot = -q1, -dot
    t = np.asarray(t, dtype=np.float64)[..., None]
    if dot > 0.9995:
        return normalize(q0 + t * (q1 - q0))
    theta0 = np.arccos(np.clip(dot, -1.0, 1.0))
    theta = theta0 * t
    s0 = np.sin(theta0 - theta) / np.sin(theta0)
    s1 = np.sin(theta) / np.sin(theta0)
    return s0 * q0 + s1 * q1


def modulation_path(
    waypoints: np.ndarray, samples_per_leg: int
) -> np.ndarray:
    """SLERP a loop through unit-quaternion waypoints.

    Each output row is a 4-tuple you can wire to four correlated modulation
    parameters (say amplitude, frequency offset, phase and duty cycle). Because
    SLERP moves at constant angular velocity on S^3, the four parameters sweep
    together smoothly and the trajectory is reproducible and loop-closing --
    which is the practical reason to use quaternions here rather than four
    independent LFOs.
    """
    waypoints = normalize(np.asarray(waypoints, dtype=np.float64).reshape(-1, 4))
    legs = []
    t = np.linspace(0.0, 1.0, samples_per_leg, endpoint=False)
    for i in range(waypoints.shape[0]):
        legs.append(slerp(waypoints[i], waypoints[(i + 1) % waypoints.shape[0]], t))
    return np.concatenate(legs, axis=0)
