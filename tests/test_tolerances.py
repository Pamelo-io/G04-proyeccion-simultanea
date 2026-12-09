"""Día 6: prueba de reproducibilidad con la misma semilla."""

import numpy as np

from g04_simul.tolerances import fabrication_errors


def test_misma_semilla_mismos_errores():
    a = fabrication_errors(22, seed=2026)
    b = fabrication_errors(22, seed=2026)
    for x, y in zip(a, b):
        assert np.array_equal(x, y)


def test_otra_semilla_otros_errores():
    a = fabrication_errors(22, seed=2026)
    b = fabrication_errors(22, seed=7)
    assert not np.array_equal(a[0], b[0])
