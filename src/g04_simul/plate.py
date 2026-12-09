"""Día 2: placa de los láseres fijos.

La placa tiene 4 filas y 6 columnas (24 posiciones, al menos 22) con paso de 30 mm, en el
plano y = 0 del marco D. Cada columna y cada fila se centran en el origen. Para quedarse con
22 puntos se quitan dos esquinas opuestas (arriba a la izquierda y abajo a la derecha), así la
placa sigue centrada.
"""

from __future__ import annotations

import numpy as np

ROWS = 4
COLUMNS = 6
PITCH_MM = 30.0
N_LASERS = 22


def plate_points(pitch_mm: float = PITCH_MM) -> np.ndarray:
    """Devuelve los 22 puntos de la placa (mm, marco D) con y = 0, fila por fila de arriba
    hacia abajo y de izquierda a derecha."""
    # Centrado: la columna j está en x = (j − (C − 1)/2)·paso y la fila i en
    # z = ((F − 1)/2 − i)·paso, de modo que el centro de la placa queda en el origen.
    xs = (np.arange(COLUMNS) - (COLUMNS - 1) / 2.0) * pitch_mm
    zs = ((ROWS - 1) / 2.0 - np.arange(ROWS)) * pitch_mm
    removed = {(0, 0), (ROWS - 1, COLUMNS - 1)}  # esquinas opuestas
    points = [
        (xs[j], 0.0, zs[i]) for i in range(ROWS) for j in range(COLUMNS) if (i, j) not in removed
    ]
    return np.array(points, dtype=float)
