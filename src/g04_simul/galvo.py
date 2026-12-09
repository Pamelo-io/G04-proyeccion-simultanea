"""Simulador galvo (G04): paso 3 + guardar el resultado en el JSON oficial.

Uso: python run.py --arch galvo ...  (o python galvo.py, que usa las muestras de data/)

Integración (v0.3.0): el rayo se corta con la superficie del .ply mediante
impact.intersect_surface, la misma función de los láseres fijos y del DOE; el plano y = 0
queda solo para el caso de prueba sin nube. El tiempo de llegada incluye el salto entre
taladros: time_s = i·(t_dwell + t_salto).
"""

import argparse
from pathlib import Path
import numpy as np
from g04_simul.contrato import DATA, OUT, PARAMS_REF, load_params, write_json
from g04_simul.impact import intersect_surface
from drillproj_common.frames import (
    T_from_list,
    invert_T,
    apply_T,
    pan_tilt_from_direction,
    direction_from_pan_tilt,
    ray_plane_intersection,
)


def donde_choca(origen_F, direccion_F, nube=None):
    """Dónde choca el rayo con la roca: superficie del .ply, o plano y = 0 si no hay nube."""
    if nube is not None:
        return intersect_surface(origen_F, direccion_F, nube)
    return ray_plane_intersection(
        origen_F, direccion_F, plane_point=[0, 0, 0], plane_normal=[0, 1, 0]
    )


def periodo_refresco_s(n_puntos, params):
    """Tiempo para redibujar la malla: N·(t_dwell + t_salto)."""
    g = params["galvo"]
    return n_puntos * (g["t_dwell_s"]["value"] + g["t_salto_s"]["value"])


def simular_galvo(pattern, pose, params, seed, nube=None, face_id=None):
    """Devuelve el diccionario projection_result para la arquitectura galvo."""
    sigma = params["galvo"]["sigma_espejo_deg"]["value"]
    paso_t = params["galvo"]["t_dwell_s"]["value"] + params["galvo"]["t_salto_s"]["value"]

    T_F_D = T_from_list(pose["T_F_D"])
    T_D_F = invert_T(T_F_D)
    origen_F, R_F_D = T_F_D[:3, 3], T_F_D[:3, :3]
    rng = np.random.default_rng(seed)

    puntos, errores = [], []
    for i, h in enumerate(pattern["holes"]):
        objetivo_F = np.array([h["x_mm"], h["y_mm"], h["z_mm"]], dtype=float)

        # a) ángulo ideal → espejos (mitad)
        pan, tilt = pan_tilt_from_direction(apply_T(T_D_F, objetivo_F))
        espejo_x = pan / 2 + rng.normal(0, sigma)  # b) error del espejo
        espejo_y = tilt / 2 + rng.normal(0, sigma)
        pan_real, tilt_real = 2 * espejo_x, 2 * espejo_y  # se duplica en el rayo

        # c) disparar y d) medir
        choque_F = donde_choca(origen_F, R_F_D @ direction_from_pan_tilt(pan_real, tilt_real), nube)
        error = float(np.linalg.norm(choque_F - objetivo_F))
        errores.append(error)

        puntos.append(
            {
                "hole_id": h["id"],
                "target_mm": [round(float(v), 3) for v in objetivo_F],
                "projected_mm": [round(float(v), 3) for v in choque_F],
                "error_3d_mm": round(error, 3),
                "pan_deg": round(pan_real, 4),  # ángulo óptico real del rayo (eje X)
                "tilt_deg": round(tilt_real, 4),  # ángulo óptico real del rayo (eje Y)
                "time_s": round(i * paso_t, 6),  # momento en que el rayo llega a este punto
            }
        )

    e = np.array(errores)
    resultado = {
        "schema_version": "1.0",
        "run_id": f"G04_GALVO_{pattern['pattern_id']}_{pose['pose_id']}_S{seed}",
        "architecture": "simultaneous",
        "pattern_id": pattern["pattern_id"],
        "pose_id": pose["pose_id"],
        "random_seed": seed,
        "params_ref": PARAMS_REF,
        "points": puntos,
        "summary": {
            "mae_mm": round(float(e.mean()), 3),
            "rmse_mm": round(float(np.sqrt(np.mean(e**2))), 3),
            "max_mm": round(float(e.max()), 3),
            "p95_mm": round(float(np.percentile(e, 95)), 3),
        },
    }
    if face_id:
        resultado["face_id"] = face_id
    return resultado


def main():
    from g04_simul.run import load_inputs

    ap = argparse.ArgumentParser(description="Simulador galvo G04")
    ap.add_argument("--pattern", default=DATA / "pattern_sample.json")
    ap.add_argument("--face", default=DATA / "face_synthetic_sample.ply")
    ap.add_argument("--pose", default=DATA / "device_pose_sample.json")
    ap.add_argument("--out", default=OUT / "proj_sim_galvo.json")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    pattern, pose, nube, face_id = load_inputs(args.pattern, args.face, args.pose)
    resultado = simular_galvo(pattern, pose, load_params(), args.seed, nube, face_id)
    salida = write_json(resultado, Path(args.out))

    s = resultado["summary"]
    print(f"Guardado en {salida}")
    print(
        f"MAE {s['mae_mm']} mm | RMSE {s['rmse_mm']} mm | máx {s['max_mm']} mm | p95 {s['p95_mm']} mm"
    )
    print(
        f"Refresco con N = {len(pattern['holes'])}: "
        f"{1 / periodo_refresco_s(len(pattern['holes']), load_params()):.1f} Hz"
    )


if __name__ == "__main__":
    main()
