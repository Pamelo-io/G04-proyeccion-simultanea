"""Día 5: pruebas del punto de impacto."""

from pathlib import Path

import numpy as np

from g04_simul.aiming import PACKAGE
from g04_simul.impact import intersect_plane_y, intersect_surface, read_ply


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
    assert np.allclose(intersect_surface(o, d, cloud), intersect_plane_y(o, d, 10.0))


def test_lectura_del_ply_de_muestra():
    cloud = read_ply(Path(PACKAGE) / "samples" / "face_synthetic_sample.ply")
    assert cloud.shape == (3000, 3)
