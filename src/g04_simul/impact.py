"""Punto de impacto en un plano y lectura de la nube del frente.

La intersección con la superficie está en comun.intersect (método del contrato v1.0.1).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from g04_simul import contrato  # noqa: F401  (agrega la raíz del módulo al path)
from drillproj_common.ply import read_ply as _read_ply  # noqa: E402


def intersect_plane_y(
    origin: np.ndarray, direction: np.ndarray, y_plane_mm: float
) -> np.ndarray | None:
    """Punto donde el rayo corta el plano y = y_plane_mm, o None si es paralelo o queda
    detrás del origen."""
    o = np.asarray(origin, dtype=float)
    d = np.asarray(direction, dtype=float)
    if abs(d[1]) < 1e-12:
        return None
    t = (y_plane_mm - o[1]) / d[1]
    if t < 0:
        return None
    return o + t * d


def read_ply(path: str | Path) -> np.ndarray:
    """Vértices x, y, z (mm, marco F) de un PLY ASCII o binario."""
    return _read_ply(path)[0]
