"""Día 5: punto de impacto del haz.

Primero, la intersección del rayo p(t) = o + t·d con un plano y = constante:
t = (y_plano − o_y) / d_y. Después, la superficie del .ply: se corta el rayo con un plano,
se toma la profundidad media y de los k puntos de la nube más cercanos en (x, z) y se vuelve a
cortar con el plano a esa profundidad, hasta que el cambio sea menor que la tolerancia.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np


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
    """Lee los vértices x, y, z (mm, marco F) de un PLY ASCII."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    n = 0
    for i, line in enumerate(lines):
        if line.startswith("element vertex"):
            n = int(line.split()[2])
        if line.strip() == "end_header":
            start = i + 1
            break
    return np.array([[float(v) for v in ln.split()[:3]] for ln in lines[start : start + n]])


def intersect_surface(
    origin: np.ndarray,
    direction: np.ndarray,
    cloud: np.ndarray,
    k: int = 8,
    tol_mm: float = 0.01,
    max_iter: int = 50,
) -> np.ndarray | None:
    """Punto donde el rayo corta la superficie de la nube (aproximada por la media local de y)."""
    y = float(np.mean(cloud[:, 1]))
    p = intersect_plane_y(origin, direction, y)
    for _ in range(max_iter):
        if p is None:
            return None
        dist = np.hypot(cloud[:, 0] - p[0], cloud[:, 2] - p[2])
        y_new = float(np.mean(cloud[np.argsort(dist)[:k], 1]))
        p = intersect_plane_y(origin, direction, y_new)
        if abs(y_new - y) < tol_mm:
            return p
        y = y_new
    return p
