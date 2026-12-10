"""Pruebas del DOE (Marco): ecuación de la rejilla, ajuste y salida."""

import copy
import json

import numpy as np
import pytest

from g04_simul.contrato import DATA, load_params, read_json
from g04_simul.doe import (
    first_order_angle_deg,
    make_test_grid,
    order_directions,
    simulate_doe,
    transform_grid,
)
from g04_simul.impact import read_ply

PARAMS = load_params()
PATTERN = read_json(DATA / "pattern_sample.json")
POSE = read_json(DATA / "device_pose_sample.json")
CLOUD = read_ply(DATA / "face_synthetic_sample.ply")


def test_ecuacion_de_la_rejilla():
    # sin θ1 = λ/Λ = 0.532/17.7 → 1.722°, y el orden (1, 0) tiene α = λ/Λ
    assert abs(first_order_angle_deg(532.0, 17.7) - 1.7224) < 1e-3
    mn, d = order_directions(1, 532.0, 17.7)
    i = np.where((mn[:, 0] == 1) & (mn[:, 1] == 0))[0][0]
    assert np.isclose(d[i, 0], 0.532 / 17.7)
    assert np.allclose(np.linalg.norm(d, axis=1), 1.0)


def test_ordenes_evanescentes():
    with pytest.raises(ValueError):
        order_directions(40, 532.0, 17.7)  # 40·0.03 > 1


def test_transformacion_identidad():
    _, base = order_directions(3, 532.0, 17.7)
    assert np.allclose(transform_grid(base, 0.0, 1.0, 0.0, 0.0), base)


@pytest.fixture(scope="module")
def res():
    return simulate_doe(PATTERN, POSE, CLOUD, PARAMS, seed=42)


def test_salida_y_representacion(res):
    s = res["summary"]
    assert res["architecture"] == "simultaneous" and len(res["points"]) == 22
    assert s["n_orders"] == 625
    # una rejilla fija no reproduce la malla: el error de representación domina
    assert 10.0 < s["representation_rmse_mm"] < 40.0
    assert abs(s["rmse_mm"] - s["representation_rmse_mm"]) < 5.0


def test_misma_semilla_mismo_resultado(res):
    otra = simulate_doe(PATTERN, POSE, CLOUD, PARAMS, seed=42)
    assert json.dumps(otra, sort_keys=True) == json.dumps(res, sort_keys=True)


def _sin_tolerancias():
    p = copy.deepcopy(PARAMS)
    for k in ("pointing_sigma_deg", "roll_sigma_deg", "order_angle_sigma_mrad"):
        p["doe"][k]["value"] = 0.0
    return p


def test_sin_tolerancias_frente_plano_error_igual_a_representacion():
    xs, zs = np.meshgrid(np.linspace(-2500, 2500, 51), np.linspace(-500, 4000, 46))
    plano = np.column_stack([xs.ravel(), np.zeros(xs.size), zs.ravel()])
    r = simulate_doe(PATTERN, POSE, plano, _sin_tolerancias(), seed=1)
    for q in r["points"]:
        assert q["error_3d_mm"] == pytest.approx(q["representation_error_mm"], abs=2e-3)


def test_malla_de_prueba_alineada_se_representa():
    """Respuesta a la ficha: una rejilla fija reproduce una malla alineada con ella (error casi
    nulo), pero no la malla de muestra (más de 10 mm de RMSE)."""
    grid = make_test_grid(PARAMS, POSE, CLOUD)
    r = simulate_doe(grid, POSE, CLOUD, _sin_tolerancias(), seed=1)
    assert len(grid["holes"]) == 20
    assert r["summary"]["representation_rmse_mm"] < 0.5
