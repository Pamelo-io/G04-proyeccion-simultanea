"""Día 7: salida JSON de los láseres fijos con los campos de projection_result.

Une los días 2 a 6: cada láser i de la placa apunta al taladro i del patrón, se le suman sus
errores de fabricación y se calcula dónde cae su haz sobre la superficie del .ply. El objetivo
es la posición del taladro en el patrón. Todos los haces se encienden a la vez (time_s = 0).

Uso: python output.py   (escribe out/proj_sim_fixed.json con las muestras de data/)
"""

from __future__ import annotations

import numpy as np

from g04_simul.aiming import aim_pan_tilt
from g04_simul.contrato import OUT, PARAMS_REF, write_json
from drillproj_common.frames import T_from_list, apply_T, invert_T
from g04_simul.impact import intersect_surface
from g04_simul.plate import plate_points
from g04_simul.tolerances import FABRICATION_SEED, apply_errors, fabrication_errors


def summarize(errors) -> dict:
    """MAE, RMSE, máximo y percentil 95 de los errores 3D (mm)."""
    e = np.asarray(errors, dtype=float)
    return {
        "mae_mm": float(np.mean(e)),
        "rmse_mm": float(np.sqrt(np.mean(e**2))),
        "max_mm": float(np.max(e)),
        "p95_mm": float(np.percentile(e, 95)),
    }


def build_result(pattern: dict, pose: dict, cloud: np.ndarray, face_id: str | None = None,
                 seed: int = FABRICATION_SEED) -> dict:  # fmt: skip
    """Calcula el resultado de la proyección de los láseres fijos."""
    T_F_D = T_from_list(pose["T_F_D"])
    T_D_F = invert_T(T_F_D)
    plate = plate_points()
    holes = pattern["holes"]
    d_pan, d_tilt, d_pos = fabrication_errors(len(holes), seed)

    points = []
    for i, hole in enumerate(holes):
        target_F = np.array([hole["x_mm"], hole["y_mm"], hole["z_mm"]], dtype=float)
        pan, tilt = aim_pan_tilt(apply_T(T_D_F, target_F), plate[i])
        origin_D, dir_D = apply_errors(plate[i], pan, tilt, d_pan[i], d_tilt[i], d_pos[i])
        # el rayo pasa del marco D al marco F para cortarlo con la superficie
        hit_F = intersect_surface(apply_T(T_F_D, origin_D), T_F_D[:3, :3] @ dir_D, cloud)
        points.append(
            {
                "hole_id": hole["id"],
                "target_mm": target_F.tolist(),
                "projected_mm": hit_F.tolist(),
                "error_3d_mm": float(np.linalg.norm(hit_F - target_F)),
                "pan_deg": pan,
                "tilt_deg": tilt,
                "time_s": 0.0,
            }
        )

    result = {
        "schema_version": "1.0",
        "run_id": f"RUN_G04_FIXED_{pattern['pattern_id']}_S{seed}",
        "architecture": "simultaneous",
        "pattern_id": pattern["pattern_id"],
        "pose_id": pose["pose_id"],
        "random_seed": seed,
        "params_ref": PARAMS_REF,
        "points": points,
        "summary": summarize([p["error_3d_mm"] for p in points]),
    }
    if face_id:
        result["face_id"] = face_id
    return result


if __name__ == "__main__":
    from g04_simul.run import load_inputs

    result = build_result(*load_inputs())
    out = write_json(result, OUT / "proj_sim_fixed.json")
    print(f"{out.name}: RMSE = {result['summary']['rmse_mm']:.3f} mm")
