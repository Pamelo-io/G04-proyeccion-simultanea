"""Barrido de semillas: cuánto cambia el RMSE de cada arquitectura con el azar.

Láseres fijos: semilla de fabricación (otra unidad construida). DOE y galvo: semilla de la
corrida (otro montaje o disparo). Escribe out/semillas_G04.csv.

Uso: python -m g04_simul.semillas
"""

from __future__ import annotations

import numpy as np

from g04_simul.contrato import OUT, load_params
from g04_simul.doe import fit_grid, simulate_doe
from g04_simul.galvo import simular_galvo
from g04_simul.output import build_result
from g04_simul.run import load_inputs
from g04_simul import comun
from drillproj_common.frames import T_from_list, apply_T, invert_T


def barrido(n: int = 200) -> dict:
    """RMSE 3D (mm) de cada arquitectura para las semillas 0 a n−1."""
    pattern, pose, cloud, face_id = load_inputs()
    params = load_params()
    targets, _ = comun.targets(pattern["holes"], comun.FaceSurface(cloud))
    T_D_F = invert_T(T_from_list(pose["T_F_D"]))
    fit = fit_grid(np.array([apply_T(T_D_F, t) for t in targets]), params)  # no depende de la semilla
    runs = {
        "fixed_lasers": lambda s: build_result(pattern, pose, cloud, face_id, s),
        "doe": lambda s: simulate_doe(pattern, pose, cloud, params, s, face_id, fit),
        "galvo": lambda s: simular_galvo(pattern, pose, params, s, cloud, face_id),
    }
    return {a: [f(s)["summary"]["rmse_mm"] for s in range(n)] for a, f in runs.items()}


def resumen(valores: dict) -> list[dict]:
    return [
        {"arquitectura": a, "semillas": len(v), "rmse_min_mm": round(float(np.min(v)), 3),
         "rmse_mediana_mm": round(float(np.median(v)), 3),
         "rmse_max_mm": round(float(np.max(v)), 3)}  # fmt: skip
        for a, v in valores.items()
    ]


def main(n: int = 200, path=OUT / "semillas_G04.csv") -> list[dict]:
    rows = resumen(barrido(n))
    lines = [",".join(rows[0])] + [",".join(str(v) for v in r.values()) for r in rows]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return rows


if __name__ == "__main__":
    main()
