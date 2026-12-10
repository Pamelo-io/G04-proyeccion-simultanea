"""Reglas comunes a las tres arquitecturas (contrato v1.0.1).

Objetivo, intersección con la superficie y métricas de error se calculan en un solo lugar para
que láseres fijos, DOE y galvo sean comparables. La superficie y las métricas son las de
drillproj_common.surface (sin modificar).
"""

from __future__ import annotations

import numpy as np

from g04_simul import contrato  # noqa: F401  (agrega la raíz del módulo al path)
from drillproj_common.surface import (  # noqa: E402
    FaceSurface,
    decompose_error,
    summarize,
    target_on_surface,
)

TARGET_DEFINITION = "surface_intersection"


def targets(holes: list, surface: FaceSurface) -> tuple[np.ndarray, np.ndarray]:
    """Objetivo (N×3) y normal local (N×3): el eje de diseño de cada taladro corta la superficie."""
    pairs = [target_on_surface(h, surface) for h in holes]
    return np.array([p for p, _ in pairs]), np.array([n for _, n in pairs])


def intersect(surface: FaceSurface, origin, direction, max_iter: int = 50) -> np.ndarray:
    """Punto donde el haz corta la superficie.

    FaceSurface.intersect_line itera hasta que el conjunto de vecinos no cambia. En el borde de la
    nube puede alternar entre dos conjuntos (puntos separados unas décimas de mm) y lanza
    RuntimeError; en ese caso se devuelve el punto medio de los dos últimos valores.
    """
    try:
        return surface.intersect_line(origin, direction, max_iter=max_iter)[0]
    except RuntimeError:
        o = np.asarray(origin, float)
        d = np.asarray(direction, float)
        d = d / np.linalg.norm(d)
        p, last = o.copy(), []
        for _ in range(max_iter):
            c, n = surface.local_plane(p)
            p = o + (float(n @ (c - o)) / float(n @ d)) * d
            last = (last + [p.copy()])[-2:]
        return np.mean(last, axis=0)


def point_record(hole_id: str, target, hit, normal, pan: float, tilt: float, time_s: float) -> dict:
    """Punto del projection_result con error 3D, normal y tangencial."""
    return {
        "hole_id": hole_id,
        "target_mm": [round(float(v), 3) for v in target],
        "projected_mm": [round(float(v), 3) for v in hit],
        **decompose_error(hit, target, normal),
        "surface_normal": [round(float(v), 4) for v in normal],
        "pan_deg": round(float(pan), 4),
        "tilt_deg": round(float(tilt), 4),
        "time_s": round(float(time_s), 6),
    }


def summary(points: list) -> dict:
    """MAE, RMSE, máximo y p95 del error 3D y tangencial, y RMSE normal."""
    s = summarize([p["error_3d_mm"] for p in points])
    t = summarize([p["error_tangential_mm"] for p in points])
    s.update({f"tangential_{k}": v for k, v in t.items()})
    s["normal_rmse_mm"] = summarize([p["error_normal_mm"] for p in points])["rmse_mm"]
    return s


def rmse(hits, targets_) -> float:
    """RMSE 3D entre dos listas de puntos (para la línea base)."""
    d = np.linalg.norm(np.asarray(hits, float) - np.asarray(targets_, float), axis=1)
    return round(float(np.sqrt(np.mean(d**2))), 3)


def make_result(run_id: str, pattern: dict, pose: dict, seed: int, points: list,
                baseline_rmse_mm: float, face_id: str | None = None) -> dict:  # fmt: skip
    """Cabecera común del projection_result."""
    result = {
        "schema_version": "1.0",
        "run_id": run_id,
        "architecture": "simultaneous",
        "pattern_id": pattern["pattern_id"],
        "pose_id": pose["pose_id"],
        "random_seed": seed,
        "params_ref": contrato.PARAMS_REF,
        "target_definition": TARGET_DEFINITION,
        "baseline_rmse_mm": baseline_rmse_mm,
        "points": points,
        "summary": summary(points),
    }
    if face_id:
        result["face_id"] = face_id
    return result
