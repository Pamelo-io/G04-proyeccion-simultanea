"""Pruebas del punto de impacto, la lectura PLY y las reglas comunes del contrato v1.0.1."""

import json
import runpy

import numpy as np
import pytest

from g04_simul import comun
from g04_simul.contrato import DATA, ROOT
from g04_simul.impact import intersect_plane_y, read_ply
from g04_simul.run import ARCHS, load_inputs, simulate


def test_plano_y_constante():
    p = intersect_plane_y([0.0, -5000.0, 1500.0], [0.0, 1.0, 0.1], 0.0)
    assert np.allclose(p, [0.0, 0.0, 2000.0])


def test_rayo_paralelo_o_hacia_atras():
    assert intersect_plane_y([0.0, -5000.0, 0.0], [1.0, 0.0, 0.0], 0.0) is None
    assert intersect_plane_y([0.0, -5000.0, 0.0], [0.0, -1.0, 0.0], 0.0) is None


def test_superficie_plana_coincide_con_el_plano():
    xs, zs = np.meshgrid(np.linspace(-2000, 2000, 41), np.linspace(0, 3500, 36))
    cloud = np.column_stack([xs.ravel(), np.full(xs.size, 10.0), zs.ravel()])
    o, d = np.array([0.0, -5000.0, 1500.0]), np.array([0.05, 1.0, 0.02])
    assert np.allclose(comun.intersect(comun.FaceSurface(cloud), o, d), intersect_plane_y(o, d, 10.0))


def test_ply_ascii_y_binario():
    a = read_ply(DATA / "face_synthetic_sample.ply")
    b = read_ply(DATA / "face_synthetic_sample_binary.ply")
    assert a.shape == (3000, 3) and np.allclose(a, b, atol=1e-3)


@pytest.mark.parametrize("arch", ARCHS)
def test_campos_v101_y_descomposicion(arch):
    r = simulate(arch, *load_inputs(), 42)
    assert r["target_definition"] == "surface_intersection"
    assert r["baseline_rmse_mm"] >= 0.0
    for p in r["points"]:
        suma = np.hypot(p["error_tangential_mm"], p["error_normal_mm"])
        assert suma == pytest.approx(p["error_3d_mm"], abs=2e-3)
    assert r["summary"]["tangential_rmse_mm"] <= r["summary"]["rmse_mm"] + 1e-3
    if arch != "doe":  # el DOE conserva su error de representación aun sin tolerancias
        assert r["baseline_rmse_mm"] < 0.01
    else:
        assert r["baseline_rmse_mm"] == pytest.approx(r["summary"]["representation_rmse_mm"], abs=0.01)


def test_leer_patron(capsys):
    runpy.run_path(str(ROOT / "src" / "g04_simul" / "leer_patron.py"))
    assert "holes" in capsys.readouterr().out
