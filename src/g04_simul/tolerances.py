"""Día 6: tolerancias de fabricación de los láseres fijos.

Cada láser tiene un error de montaje de 0.05° (desviación típica) en pan y en tilt, y un error
de posición de 0.5 mm por eje. Los errores salen de un generador aleatorio propio de
fabricación, con semilla fija, separado de cualquier otro azar del programa.
"""

from __future__ import annotations

import numpy as np

from g04_simul import aiming  # noqa: F401  (agrega el paquete del contrato al path)
from drillproj_common.frames import direction_from_pan_tilt

ANGLE_SIGMA_DEG = 0.05
POSITION_SIGMA_MM = 0.5
FABRICATION_SEED = 2026


def fabrication_errors(
    n: int, seed: int = FABRICATION_SEED
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Errores de n láseres: (Δpan °, Δtilt °, Δposición mm de tamaño n×3)."""
    rng = np.random.default_rng(seed)
    d_pan = rng.normal(0.0, ANGLE_SIGMA_DEG, n)
    d_tilt = rng.normal(0.0, ANGLE_SIGMA_DEG, n)
    d_pos = rng.normal(0.0, POSITION_SIGMA_MM, (n, 3))
    return d_pan, d_tilt, d_pos


def apply_errors(
    origin: np.ndarray, pan_deg: float, tilt_deg: float, d_pan: float, d_tilt: float, d_pos
) -> tuple[np.ndarray, np.ndarray]:
    """Origen y dirección reales de un láser después de sumar sus errores."""
    real_origin = np.asarray(origin, dtype=float) + np.asarray(d_pos, dtype=float)
    return real_origin, direction_from_pan_tilt(pan_deg + d_pan, tilt_deg + d_tilt)
