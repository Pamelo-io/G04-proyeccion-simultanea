"""Salida JSON de los láseres fijos con los campos de projection_result.

Cada láser i de la placa apunta al objetivo del taladro i (donde su eje corta la superficie), se
le suman sus errores de fabricación y se calcula dónde cae su haz. Todos los haces se encienden a
la vez (time_s = 0).

Uso: python -m g04_simul run --arch fixed_lasers ...
"""

from __future__ import annotations

import numpy as np

from g04_simul import comun
from g04_simul.aiming import aim_pan_tilt
from drillproj_common.frames import T_from_list, apply_T, direction_from_pan_tilt, invert_T
from g04_simul.plate import plate_points
from g04_simul.tolerances import FABRICATION_SEED, apply_errors, fabrication_errors


def build_result(pattern: dict, pose: dict, cloud: np.ndarray, face_id: str | None = None,
                 seed: int = FABRICATION_SEED) -> dict:  # fmt: skip
    """Calcula el resultado de la proyección de los láseres fijos."""
    T_F_D = T_from_list(pose["T_F_D"])
    T_D_F = invert_T(T_F_D)
    R = T_F_D[:3, :3]
    surface = comun.FaceSurface(cloud)
    plate = plate_points()
    holes = pattern["holes"]
    tgt, normals = comun.targets(holes, surface)
    d_pan, d_tilt, d_pos = fabrication_errors(len(holes), seed)

    points, ideal = [], []
    for i, hole in enumerate(holes):
        pan, tilt = aim_pan_tilt(apply_T(T_D_F, tgt[i]), plate[i])
        # línea base: el mismo haz sin errores de fabricación
        ideal.append(comun.intersect(surface, apply_T(T_F_D, plate[i]),
                                     R @ direction_from_pan_tilt(pan, tilt)))  # fmt: skip
        origin_D, dir_D = apply_errors(plate[i], pan, tilt, d_pan[i], d_tilt[i], d_pos[i])
        hit = comun.intersect(surface, apply_T(T_F_D, origin_D), R @ dir_D)
        points.append(comun.point_record(hole["id"], tgt[i], hit, normals[i], pan, tilt, 0.0))

    return comun.make_result(
        f"RUN_G04_FIXED_{pattern['pattern_id']}_S{seed}",
        pattern, pose, seed, points, comun.rmse(ideal, tgt), face_id,
    )  # fmt: skip
