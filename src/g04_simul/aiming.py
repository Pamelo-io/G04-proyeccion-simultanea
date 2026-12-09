"""Día 4: apuntado de cada láser fijo.

La dirección del haz es el vector objetivo − origen normalizado. Pan y tilt salen de la fórmula
del contrato, d = [sin(pan)·cos(tilt), cos(pan)·cos(tilt), sin(tilt)], despejada:
tilt = asin(d_z) y pan = atan2(d_x, d_y). Se usa frames.py del paquete, sin reescribirlo.
"""

from __future__ import annotations

import numpy as np

from g04_simul.contrato import PACKAGE  # noqa: F401  (agrega el paquete del contrato al path)
from drillproj_common.frames import pan_tilt_from_direction  # noqa: E402


def aim_direction(target_D: np.ndarray, origin_D: np.ndarray) -> np.ndarray:
    """Vector unitario desde el origen del láser hasta el objetivo (marco D)."""
    v = np.asarray(target_D, dtype=float) - np.asarray(origin_D, dtype=float)
    return v / np.linalg.norm(v)


def aim_pan_tilt(target_D: np.ndarray, origin_D: np.ndarray) -> tuple[float, float]:
    """Pan y tilt (grados) para que el láser en origin_D apunte a target_D."""
    return pan_tilt_from_direction(aim_direction(target_D, origin_D))
