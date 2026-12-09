from __future__ import annotations

import math
import pytest

from g04_simul.perspectiva import (
    compute_incidence_angle_deg,
    compute_intensity_uniformity,
    compute_spot_diameter_mm,
    evaluate_spot,
)


def test_normal_incidence_and_spot_size() -> None:
    """Verifica incidencia normal (0 deg) y diámetro lineal d(z) = d0 + theta * z."""
    angle = compute_incidence_angle_deg((0.0, 1.0, 0.0), (0.0, -1.0, 0.0))
    assert math.isclose(angle, 0.0, abs_tol=1e-6)

    spot_mm, elongated_mm = compute_spot_diameter_mm(
        d0_mm=2.0,
        divergence_rad=0.001,
        distance_mm=5000.0,
        incidence_angle_deg=angle,
    )
    assert math.isclose(spot_mm, 7.0, rel_tol=1e-6)
    assert math.isclose(elongated_mm, 7.0, rel_tol=1e-6)


def test_oblique_incidence_elongation() -> None:
    """Verifica el factor de alargamiento 1 / cos(60 deg) = 2.0."""
    spot_mm, elongated_mm = compute_spot_diameter_mm(
        d0_mm=2.0,
        divergence_rad=0.001,
        distance_mm=3000.0,
        incidence_angle_deg=60.0,
    )
    assert math.isclose(spot_mm, 5.0, rel_tol=1e-6)
    assert math.isclose(elongated_mm, 10.0, rel_tol=1e-6)


def test_uniformity_decreases_with_angle() -> None:
    """Verifica que la uniformidad disminuya al aumentar el ángulo de incidencia."""
    u_normal = compute_intensity_uniformity(0.0, 0.001)
    u_oblique = compute_intensity_uniformity(45.0, 0.001)
    assert u_normal > u_oblique > 0.0


def test_invalid_negative_inputs() -> None:
    """Verifica que distancias o diámetros iniciales negativos lancen ValueError."""
    with pytest.raises(ValueError):
        compute_spot_diameter_mm(-1.0, 0.001, 1000.0, 0.0)
    with pytest.raises(ValueError):
        compute_spot_diameter_mm(1.0, 0.001, -100.0, 0.0)
