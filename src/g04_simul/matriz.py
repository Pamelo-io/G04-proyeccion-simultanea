"""Matriz de decisión (David) calculada con las salidas de la simulación.

Pesos de David (suman 1). Cada puntaje va de 1 a 5 y sale de una magnitud calculada, con una
regla fija anclada a un valor físico:

- exactitud: RMSE frente al radio del taladro (22.5 mm, diámetro 45 mm en pattern.json):
  5 − 4·min(RMSE / r, 1).
- flexibilidad: si la malla se cambia por software. Galvo 5 (los ángulos se recalculan).
  DOE: 5 − 4·min(RMSE de representación / r, 1), porque la rejilla es fija. Láseres fijos 1
  (cada malla nueva obliga a reorientar 22 láseres).
- complejidad: parámetros que hay que alinear o calibrar: 5 − 4·n / 44. Fijos 44 (pan y tilt
  de 22 láseres), DOE 4 (giro, escala, pan0, tilt0), galvo 4 (offset y ganancia de 2 espejos)
  y 1 punto menos por el control en lazo cerrado de los espejos.
- tiempo: frecuencia de refresco frente al umbral de parpadeo de 90 Hz: 1 + 4·min(f / 90, 1).
  Fijos y DOE son simultáneos (f infinita).
- visibilidad: potencia media por punto frente al límite de Clase 2 (1 mW) por la uniformidad
  mín/máx del índice de David: 1 + 4·min(P / 1 mW, 1)·U.
- seguridad_laser: potencia máxima accesible ante una falla simple (DOE roto: haz de entrada;
  espejo trabado: haz estacionario): 5 − 4·min((P − 1 mW) / 4 mW, 1).

Uso: python matriz.py   (escribe docs/matriz_decision.csv y out/decision_G04.json)
"""

from __future__ import annotations

import numpy as np

from g04_simul.contrato import OUT, ROOT, load_params, read_json, write_json
from drillproj_common.frames import T_from_list
from g04_simul.galvo import periodo_refresco_s
from g04_simul.impact import read_ply
from g04_simul.perspectiva import evaluate_result

WEIGHTS = {"exactitud": 0.25, "flexibilidad": 0.15, "complejidad": 0.15, "tiempo": 0.15,
           "visibilidad": 0.15, "seguridad_laser": 0.15}  # fmt: skip
ARCHS = {"fixed_lasers": "proj_sim_fixed.json", "doe": "proj_sim_doe.json",
         "galvo": "proj_sim_galvo.json"}  # fmt: skip
CALIBRATION_PARAMS = {"fixed_lasers": 44, "doe": 4, "galvo": 4}


def clip01(x: float) -> float:
    return float(min(max(x, 0.0), 1.0))


def metrics(params: dict) -> dict:
    """Magnitudes de cada arquitectura a partir de out/ y de los parámetros."""
    pattern = read_json(ROOT / "data" / "pattern_sample.json")
    pose = read_json(ROOT / "data" / "device_pose_sample.json")
    cloud = read_ply(ROOT / "data" / "face_synthetic_sample.ply")
    origin = T_from_list(pose["T_F_D"])[:3, 3]
    c = params["common"]
    n = len(pattern["holes"])
    radius = float(np.mean([h["diameter_mm"] for h in pattern["holes"]])) / 2
    t_frame = periodo_refresco_s(n, params)
    p_galvo = params["galvo"]["potencia_mw"]["value"]
    power = {  # potencia media por punto (mW) y potencia accesible ante una falla simple
        "fixed_lasers": (params["fixed_lasers"]["power_per_beam_mw"]["value"],) * 2,
        "doe": (None, params["doe"]["input_power_mw"]["value"]),
        "galvo": (p_galvo * params["galvo"]["t_dwell_s"]["value"] / t_frame, p_galvo),
    }
    out = {}
    for arch, name in ARCHS.items():
        res = read_json(OUT / name)
        spots = evaluate_result(res, origin, cloud, c["beam_d0_mm"]["value"],
                                c["beam_divergence_mrad"]["value"] * 1e-3)  # fmt: skip
        u = [s.uniformity_index for s in spots]
        p_mean, p_fault = power[arch]
        if p_mean is None:
            p_mean = res["summary"]["power_per_order_mw"]
        out[arch] = {
            "rmse_mm": res["summary"]["rmse_mm"],
            "representation_rmse_mm": res["summary"].get("representation_rmse_mm"),
            "refresh_hz": None if arch != "galvo" else 1.0 / t_frame,
            "power_mean_mw": p_mean,
            "power_fault_mw": p_fault,
            "uniformity_min_max": min(u) / max(u),
            "incidence_max_deg": max(s.incidence_angle_deg for s in spots),
            "spot_mean_mm": float(np.mean([s.spot_diameter_mm for s in spots])),
            "spot_elongated_max_mm": max(s.elongated_diameter_mm for s in spots),
            "hole_radius_mm": radius,
        }
    return out


def scores(m: dict, params: dict) -> dict:
    c = params["common"]
    f_lim, p_lim = c["flicker_threshold_hz"]["value"], c["class2_limit_mw"]["value"]
    s = {}
    for arch, v in m.items():
        r = v["hole_radius_mm"]
        flex = {"fixed_lasers": 1.0, "galvo": 5.0}.get(arch)
        if flex is None:
            flex = 5 - 4 * clip01(v["representation_rmse_mm"] / r)
        f = v["refresh_hz"]
        s[arch] = {
            "exactitud": 5 - 4 * clip01(v["rmse_mm"] / r),
            "flexibilidad": flex,
            "complejidad": 5 - 4 * CALIBRATION_PARAMS[arch] / 44 - (1 if arch == "galvo" else 0),
            "tiempo": 5.0 if f is None else 1 + 4 * clip01(f / f_lim),
            "visibilidad": 1 + 4 * clip01(v["power_mean_mw"] / p_lim) * v["uniformity_min_max"],
            "seguridad_laser": 5 - 4 * clip01((v["power_fault_mw"] - p_lim) / (4 * p_lim)),
        }
        s[arch] = {k: round(x, 2) for k, x in s[arch].items()}
        s[arch]["total"] = round(sum(WEIGHTS[k] * s[arch][k] for k in WEIGHTS), 2)
    return s


JUSTIFICATION = {
    "exactitud": "peso mayor porque marcar bien es el fin del equipo. Puntaje: 5 - 4*min(RMSE 3D/r;1) con r = 22.5 mm",
    "flexibilidad": "peso igual a los demás: la malla cambia de frente a frente. Puntaje: cambio por software; DOE por su error de representación",
    "complejidad": "peso igual a los demás: afecta montaje y calibración. Puntaje: parámetros a calibrar (44 / 4 / 4) y lazo cerrado del galvo",
    "tiempo": "peso igual a los demás: la malla debe verse a la vez. Puntaje: refresco frente a 90 Hz; fijos y DOE simultáneos",
    "visibilidad": "peso igual a los demás: el operador debe ver el punto. Puntaje: potencia media por punto / 1 mW por uniformidad",
    "seguridad_laser": "peso igual a los demás: condiciona el uso. Puntaje: potencia accesible ante falla simple frente a 1 mW",
}


def main() -> dict:
    params = load_params()
    m = metrics(params)
    s = scores(m, params)
    lines = ["criterio,peso,puntaje_fixed,puntaje_doe,puntaje_galvo,justificacion"]
    for k, w in WEIGHTS.items():
        lines.append(f"{k},{w},{s['fixed_lasers'][k]},{s['doe'][k]},{s['galvo'][k]},"
                     f"{JUSTIFICATION[k]}")  # fmt: skip
    lines.append(f"total,1.0,{s['fixed_lasers']['total']},{s['doe']['total']},"
                 f"{s['galvo']['total']},suma ponderada (escala 1 a 5)")  # fmt: skip
    csv = ROOT / "docs" / "matriz_decision.csv"
    csv.parent.mkdir(exist_ok=True)
    csv.write_text("\n".join(lines) + "\n", encoding="utf-8")
    write_json({"metrics": m, "scores": s, "weights": WEIGHTS}, OUT / "decision_G04.json")
    for arch in s:
        print(f"{arch:13s} total {s[arch]['total']:.2f}")
    return {"metrics": m, "scores": s}


if __name__ == "__main__":
    main()
