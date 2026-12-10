"""Perspectiva, tamaño de mancha y uniformidad (David).

Funciones de optics_perspective.py sin cambios. En la integración (v0.3.0) se agregaron la normal
local de la nube (plano de mínimos cuadrados de los k vecinos) y evaluate_result, que aplica
evaluate_spot a cada punto de un projection_result de cualquiera de las tres arquitecturas.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class SpotMetrics:
    """Resultados geométricos y radiométricos de un punto proyectado."""

    incidence_angle_deg: float
    spot_diameter_mm: float
    elongated_diameter_mm: float
    uniformity_index: float


def normalize_vector(vec: tuple[float, float, float]) -> tuple[float, float, float]:
    """Normaliza un vector tridimensional; devuelve vector nulo si la norma es cero."""
    vx, vy, vz = vec
    norm = math.sqrt(vx * vx + vy * vy + vz * vz)
    if norm == 0.0:
        return (0.0, 0.0, 0.0)
    return (vx / norm, vy / norm, vz / norm)


def compute_incidence_angle_deg(
    ray_dir: tuple[float, float, float],
    surface_normal: tuple[float, float, float],
) -> float:
    """Calcula el ángulo de incidencia en grados entre el rayo incidente y la normal."""
    r_hat = normalize_vector(ray_dir)
    n_hat = normalize_vector(surface_normal)

    cos_theta = abs(r_hat[0] * n_hat[0] + r_hat[1] * n_hat[1] + r_hat[2] * n_hat[2])
    cos_theta = max(0.0, min(1.0, cos_theta))
    return math.degrees(math.acos(cos_theta))


def compute_spot_diameter_mm(
    d0_mm: float,
    divergence_rad: float,
    distance_mm: float,
    incidence_angle_deg: float,
    min_cos_threshold: float = 1e-3,
) -> tuple[float, float]:
    """Calcula diámetro de mancha d(z) = d0 + theta * z y alargamiento 1 / cos(alpha)."""
    if d0_mm < 0.0:
        raise ValueError("d0_mm no puede ser negativo.")
    if distance_mm < 0.0:
        raise ValueError("distance_mm no puede ser negativo.")

    spot_mm = d0_mm + divergence_rad * distance_mm
    cos_alpha = math.cos(math.radians(incidence_angle_deg))
    safe_cos = max(abs(cos_alpha), min_cos_threshold)
    elongated_mm = spot_mm / safe_cos
    return (spot_mm, elongated_mm)


def compute_intensity_uniformity(
    incidence_angle_deg: float,
    divergence_rad: float,
    reference_divergence_rad: float = 1e-3,
) -> float:
    """Estima uniformidad relativa mediante coseno de incidencia y factor de divergencia."""
    cos_term = max(0.0, math.cos(math.radians(incidence_angle_deg)))
    if reference_divergence_rad <= 0.0:
        div_term = 1.0
    else:
        ratio = max(0.0, divergence_rad) / reference_divergence_rad
        div_term = 1.0 / (1.0 + ratio * ratio)
    return cos_term * div_term


def evaluate_spot(
    ray_dir: tuple[float, float, float],
    surface_normal: tuple[float, float, float],
    distance_mm: float,
    d0_mm: float,
    divergence_rad: float,
) -> SpotMetrics:
    """Evalúa incidencia, diámetro, alargamiento y uniformidad para un impacto."""
    inc_deg = compute_incidence_angle_deg(ray_dir, surface_normal)
    spot_mm, elong_mm = compute_spot_diameter_mm(
        d0_mm=d0_mm,
        divergence_rad=divergence_rad,
        distance_mm=distance_mm,
        incidence_angle_deg=inc_deg,
    )
    uniformity = compute_intensity_uniformity(
        incidence_angle_deg=inc_deg,
        divergence_rad=divergence_rad,
    )
    return SpotMetrics(
        incidence_angle_deg=inc_deg,
        spot_diameter_mm=spot_mm,
        elongated_diameter_mm=elong_mm,
        uniformity_index=uniformity,
    )


def surface_normal(cloud, point, k: int = 8) -> tuple[float, float, float]:
    """Normal local de la nube en point: vector propio de menor valor propio de la covarianza
    de los k vecinos más cercanos en (x, z), orientada hacia −Y (hacia el dispositivo)."""
    import numpy as np

    c = np.asarray(cloud, dtype=float)
    dist = np.hypot(c[:, 0] - point[0], c[:, 2] - point[2])
    nb = c[np.argsort(dist)[:k]]
    _, vecs = np.linalg.eigh(np.cov((nb - nb.mean(axis=0)).T))
    n = vecs[:, 0]
    if n[1] > 0:
        n = -n
    return (float(n[0]), float(n[1]), float(n[2]))


def evaluate_result(result: dict, origin_F, cloud, d0_mm: float, divergence_rad: float,
                    k: int = 8) -> list[SpotMetrics]:  # fmt: skip
    """SpotMetrics de cada punto proyectado. El rayo se toma desde origin_F (origen del marco D
    en F); en los láseres fijos el emisor real está a menos de 80 mm, despreciable a 5 m."""
    metrics = []
    for p in result["points"]:
        hit = p["projected_mm"]
        ray = tuple(hit[i] - origin_F[i] for i in range(3))
        metrics.append(
            evaluate_spot(ray, p.get("surface_normal") or surface_normal(cloud, hit, k), math.sqrt(sum(r * r for r in ray)),
                          d0_mm, divergence_rad)  # fmt: skip
        )
    return metrics
