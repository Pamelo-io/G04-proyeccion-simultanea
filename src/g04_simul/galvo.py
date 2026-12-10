"""Simulador galvo (G04): un haz, dos espejos, un taladro tras otro (casi simultáneo).

1. Objetivo: donde el eje de diseño del taladro corta la superficie (contrato v1.0.1).
2. Ángulos ópticos pan/tilt desde el dispositivo; cada espejo gira la mitad.
3. Error normal de cada espejo (semilla --seed); en el haz se duplica.
4. El haz perturbado se corta con la superficie; error 3D, normal y tangencial.
5. Tiempos: time_s = i·(t_dwell + t_salto) y refresco f = 1/(N·(t_dwell + t_salto)).

t_salto es el del datasheet para pasos de 0.1°, así que el refresco es optimista.
"""

from __future__ import annotations

import numpy as np

from g04_simul import comun
from drillproj_common.frames import (
    T_from_list,
    apply_T,
    direction_from_pan_tilt,
    invert_T,
    pan_tilt_from_direction,
)


def periodo_refresco_s(n_puntos, params):
    """Tiempo para redibujar la malla: N·(t_dwell + t_salto). Con un solo punto no hay salto."""
    g = params["galvo"]
    salto = g["t_salto_s"]["value"] if n_puntos > 1 else 0.0
    return n_puntos * (g["t_dwell_s"]["value"] + salto)


def simular_galvo(pattern, pose, params, seed, nube, face_id=None):
    """Devuelve el projection_result de la arquitectura galvo."""
    sigma = params["galvo"]["sigma_espejo_deg"]["value"]
    holes = pattern["holes"]
    T_F_D = T_from_list(pose["T_F_D"])
    T_D_F = invert_T(T_F_D)
    origen_F, R_F_D = T_F_D[:3, 3], T_F_D[:3, :3]
    rng = np.random.default_rng(seed)
    superficie = comun.FaceSurface(nube)
    objetivos, normales = comun.targets(holes, superficie)
    ciclo = periodo_refresco_s(len(holes), params)

    def disparar(pan, tilt):
        return comun.intersect(superficie, origen_F, R_F_D @ direction_from_pan_tilt(pan, tilt))

    puntos, ideales, giro_max, espejos = [], [], 0.0, []
    for i, h in enumerate(holes):
        pan, tilt = pan_tilt_from_direction(apply_T(T_D_F, objetivos[i]))
        giro_max = max(giro_max, abs(pan / 2), abs(tilt / 2))
        espejos.append((pan / 2, tilt / 2))
        ideales.append(disparar(pan, tilt))  # línea base: espejos sin error
        pan_real = 2 * (pan / 2 + rng.normal(0.0, sigma))
        tilt_real = 2 * (tilt / 2 + rng.normal(0.0, sigma))
        puntos.append(
            comun.point_record(h["id"], objetivos[i], disparar(pan_real, tilt_real), normales[i],
                               pan_real, tilt_real, i * ciclo / len(holes))  # fmt: skip
        )

    resultado = comun.make_result(
        f"G04_GALVO_{pattern['pattern_id']}_{pose['pose_id']}_S{seed}",
        pattern, pose, seed, puntos, comun.rmse(ideales, objetivos), face_id,
    )  # fmt: skip
    # salto mayor entre taladros consecutivos (incluye el regreso) y la velocidad que exigiría
    salto = float(np.max(np.abs(np.diff(np.array(espejos + espejos[:1]), axis=0))))
    resultado["scan"] = {
        "quasi_simultaneous": bool(params["galvo"]["quasi_simultaneous"]),
        "n_points": len(puntos),
        "cycle_s": round(ciclo, 6),
        "refresh_hz": round(1.0 / ciclo, 4),
        "max_mechanical_deg": round(float(giro_max), 3),
        "max_jump_mechanical_deg": round(salto, 3),
        "required_speed_deg_s": round(salto / params["galvo"]["t_salto_s"]["value"], 0),
    }
    return resultado
