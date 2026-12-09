"""Día 4: prueba de ida y vuelta del apuntado."""

import numpy as np

from g04_simul.aiming import aim_direction, aim_pan_tilt
from drillproj_common.frames import direction_from_pan_tilt


def test_ida_y_vuelta():
    # objetivo → pan y tilt → dirección: debe volver al mismo vector unitario
    rng = np.random.default_rng(0)
    for _ in range(100):
        origin = rng.uniform(-60, 60, 3)
        target = rng.uniform([-2000, 3000, -1500], [2000, 6000, 2000])
        pan, tilt = aim_pan_tilt(target, origin)
        assert np.allclose(direction_from_pan_tilt(pan, tilt), aim_direction(target, origin))
