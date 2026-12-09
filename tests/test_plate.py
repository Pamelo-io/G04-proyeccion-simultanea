"""Días 2 y 3: verificación y pruebas de la placa."""

import numpy as np

from g04_simul.plate import N_LASERS, plate_points


def test_numero_de_puntos():
    p = plate_points()
    assert p.shape == (N_LASERS, 3)


def test_y_igual_a_cero():
    assert np.all(plate_points()[:, 1] == 0.0)


def test_suma_de_x_igual_a_cero():
    assert abs(plate_points()[:, 0].sum()) < 1e-9


def test_simetria_respecto_al_origen():
    p = plate_points()
    # para cada punto q, el punto −q también está en la placa
    for q in p:
        assert np.min(np.linalg.norm(p + q, axis=1)) < 1e-9
