"""Pruebas del DOE (Marco): ecuación de la rejilla, ajuste y salida."""

import copy

import numpy as np
import pytest

from contrato import DATA, load_params, read_json
from doe import first_order_angle_deg, order_directions, simulate_doe, transform_grid
from impact import read_ply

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
    assert simulate_doe(PATTERN, POSE, CLOUD, PARAMS, seed=42) == res


def test_sin_tolerancias_error_igual_a_representacion():
    p = copy.deepcopy(PARAMS)
    for k in ("pointing_sigma_deg", "roll_sigma_deg", "order_angle_sigma_mrad"):
        p["doe"][k]["value"] = 0.0
    r = simulate_doe(PATTERN, POSE, CLOUD, p, seed=1)
    for q in r["points"]:
        assert abs(q["error_3d_mm"] - q["representation_error_mm"]) < 1e-9
