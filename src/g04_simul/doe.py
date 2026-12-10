"""DOE (Marco): elemento óptico difractivo que genera una rejilla 2D fija de haces.

Código reconstruido a partir del módulo base G04, porque la entrega de Marco trajo el JSON y la
figura pero no el código. Mismo modelo que su bitácora (días 5 a 7):

1. Órdenes de la rejilla cruzada con incidencia normal, d·sin θm = mλ: los cosenos directores
   del orden (m, n) son α = m·s y β = n·s con s = λ/Λ, y γ = √(1 − α² − β²).
2. La rejilla es fija de fábrica. Se ajusta a la malla con cuatro grados de libertad: giro del
   DOE sobre su eje, escala de un zoom afocal (multiplica tan θ) y apuntamiento (pan0, tilt0).
3. Cada taladro queda marcado por el orden más cercano. La distancia, sobre la superficie,
   entre el punto de ese orden y el objetivo, sin tolerancias, es el error de representación.
   Con una malla de prueba alineada con la rejilla (make_test_grid) ese error es casi nulo.
El objetivo de cada taladro es donde su eje corta la superficie (contrato v1.0.1) y la
   representación se mide sobre la superficie.
4. Con tolerancias (apuntamiento y giro del proyector con --seed; error de cada orden con la
   semilla de fabricación) se corta cada haz con la superficie y se mide el error 3D.

Uso: python doe.py   (escribe out/proj_sim_doe.json y out/doe_error.csv)
"""

from __future__ import annotations

import numpy as np
from scipy.optimize import minimize

from g04_simul import comun
from g04_simul.contrato import DATA, OUT, load_params, write_json
from drillproj_common.frames import (T_from_list, T_from_pos_yaw_pitch_roll, apply_T, invert_T,
                                     pan_tilt_from_direction, rot_y)  # fmt: skip
from g04_simul.impact import intersect_plane_y


def pval(params: dict, name: str, section: str = "doe"):
    return params[section][name]["value"]


def order_directions(max_order: int, wavelength_nm: float, period_um: float):
    """Índices (m, n) y direcciones unitarias [α, γ, β] de los órdenes (marco del DOE)."""
    o = np.arange(-max_order, max_order + 1)
    mm, nn = np.meshgrid(o, o, indexing="ij")
    mn = np.column_stack([mm.ravel(), nn.ravel()])
    s = wavelength_nm * 1e-3 / period_um
    a, b = mn[:, 0] * s, mn[:, 1] * s
    g2 = 1.0 - a**2 - b**2
    if np.any(g2 <= 0):
        raise ValueError("Hay órdenes evanescentes: reducir max_order o aumentar el periodo")
    return mn, np.column_stack([a, np.sqrt(g2), b])


def first_order_angle_deg(wavelength_nm: float, period_um: float) -> float:
    """Ángulo del primer orden por la ecuación de la rejilla, sin θ1 = λ/Λ."""
    return float(np.degrees(np.arcsin(wavelength_nm * 1e-3 / period_um)))


def transform_grid(base: np.ndarray, roll_deg: float, scale: float, pan0: float, tilt0: float):
    """Escala tan θ por el zoom, gira la rejilla sobre su eje y la apunta (pan0, tilt0)."""
    u = base[:, 0] / base[:, 1] * scale
    v = base[:, 2] / base[:, 1] * scale
    d = np.column_stack([u, np.ones_like(u), v])
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    R = T_from_pos_yaw_pitch_roll([0, 0, 0], pan0, tilt0, 0.0)[:3, :3] @ rot_y(np.radians(roll_deg))
    return d @ R.T


def nearest_order(grid: np.ndarray, targets: np.ndarray):
    """Orden más cercano a cada objetivo y su distancia angular (rad)."""
    cosang = np.clip(targets @ grid.T, -1.0, 1.0)
    j = np.argmax(cosang, axis=1)
    return j, np.arccos(cosang[np.arange(len(j)), j])


def _coarse_starts(tgt: np.ndarray, sin_pitch: float, s_min: float, s_max: float, keep: int = 12):
    """Búsqueda gruesa de (giro, escala, pan0, tilt0).

    Para cada giro y escala, los objetivos se llevan a cosenos directores en unidades de λ/Λ,
    donde los órdenes son enteros; la mejor traslación es la media circular de las partes
    fraccionarias. Devuelve los mejores puntos de partida para el ajuste fino.
    """
    uv = np.column_stack([tgt[:, 0] / tgt[:, 1], tgt[:, 2] / tgt[:, 1]])
    cands = []
    for roll in np.arange(-45.0, 45.0, 0.5):  # la rejilla cuadrada se repite cada 90 grados
        c, s_ = np.cos(np.radians(roll)), np.sin(np.radians(roll))
        q0 = uv @ np.array([[c, -s_], [s_, c]]).T
        for s in np.linspace(s_min, s_max, 91):
            w = q0 / s
            q = w / np.sqrt(1.0 + np.sum(w**2, axis=1, keepdims=True)) / sin_pitch
            f = q - np.round(q)
            ang = 2 * np.pi * f
            tau = np.arctan2(np.sin(ang).mean(axis=0), np.cos(ang).mean(axis=0)) / (2 * np.pi)
            r = f - tau
            r -= np.round(r)
            cands.append((float(np.sum(r**2)) * (s * sin_pitch) ** 2, roll, s, tau))
    cands.sort(key=lambda x: x[0])
    starts = []
    for _, roll, s, tau in cands[:keep]:
        c, s_ = np.cos(np.radians(roll)), np.sin(np.radians(roll))
        T = np.array([[c, s_], [-s_, c]]) @ (s * sin_pitch * tau)
        pan0 = np.degrees(np.arctan(T[0]))
        starts.append(
            np.array([roll, s, pan0, np.degrees(np.arctan(T[1] * np.cos(np.radians(pan0))))])
        )
    return starts


def fit_grid(aim_D: np.ndarray, params: dict) -> dict:
    """Ajusta giro, escala y apuntamiento minimizando la suma de cuadrados de la distancia
    angular de cada taladro a su orden más cercano (búsqueda gruesa + Nelder-Mead)."""
    lam = pval(params, "wavelength_nm", "common")
    mn, base = order_directions(int(pval(params, "max_order")), lam, pval(params, "period_um"))
    tgt = aim_D / np.linalg.norm(aim_D, axis=1, keepdims=True)
    s_min, s_max = pval(params, "scale_min"), pval(params, "scale_max")
    pitch = first_order_angle_deg(lam, pval(params, "period_um"))

    def cost(x):
        s_c = min(max(x[1], s_min), s_max)
        _, ang = nearest_order(transform_grid(base, x[0], s_c, x[2], x[3]), tgt)
        return float(np.sum(ang**2)) + 1e3 * (x[1] - s_c) ** 2

    starts = _coarse_starts(tgt, np.sin(np.radians(pitch)), s_min, s_max)
    ranked = sorted(starts, key=cost)
    # variantes corridas un orden: la rejilla no es uniforme en ángulo y puede convenir otro orden
    for x in ranked[:3]:
        for dp in (-pitch, 0.0, pitch):
            for dt in (-pitch, 0.0, pitch):
                if dp or dt:
                    starts.append(x + np.array([0.0, 0.0, dp * x[1], dt * x[1]]))
    best = min((minimize(cost, x0, method="Nelder-Mead",
                         options={"xatol": 1e-5, "fatol": 1e-12}) for x0 in starts),
               key=lambda r: r.fun)  # fmt: skip
    roll, s, p0, t0 = best.x
    s = min(max(s, s_min), s_max)
    j, ang = nearest_order(transform_grid(base, roll, s, p0, t0), tgt)
    return {"roll_deg": float(roll), "scale": float(s), "pan0_deg": float(p0),
            "tilt0_deg": float(t0), "order_index": j, "mn": mn, "base": base}  # fmt: skip


def simulate_doe(pattern: dict, pose: dict, cloud: np.ndarray, params: dict, seed: int = 42,
                 face_id: str | None = None, fit: dict | None = None) -> dict:  # fmt: skip
    """Resultado projection_result del DOE con tolerancias de instalación y fabricación."""
    T_F_D = T_from_list(pose["T_F_D"])
    T_D_F = invert_T(T_F_D)
    R, origin_F = T_F_D[:3, :3], T_F_D[:3, 3]
    holes = pattern["holes"]
    surface = comun.FaceSurface(cloud)
    targets_F, normals = comun.targets(holes, surface)
    aim_D = np.array([apply_T(T_D_F, t) for t in targets_F])
    fit = fit or fit_grid(aim_D, params)
    base, j, mn = fit["base"], fit["order_index"], fit["mn"]

    rng = np.random.default_rng(seed)  # instalación: cambia en cada montaje
    rng_fab = np.random.default_rng(int(pval(params, "fabrication_seed", "common")))
    sig_p, sig_r = pval(params, "pointing_sigma_deg"), pval(params, "roll_sigma_deg")
    d_roll, (d_pan, d_tilt) = rng.normal(0.0, sig_r), rng.normal(0.0, sig_p, 2)
    # un error por orden (no por taladro), fijo para un DOE ya fabricado
    order_err = rng_fab.normal(0.0, pval(params, "order_angle_sigma_mrad") * 1e-3, (len(base), 3))

    nominal = transform_grid(base, fit["roll_deg"], fit["scale"], fit["pan0_deg"], fit["tilt0_deg"])
    real = transform_grid(base, fit["roll_deg"] + d_roll, fit["scale"],
                          fit["pan0_deg"] + d_pan, fit["tilt0_deg"] + d_tilt) + order_err  # fmt: skip
    real /= np.linalg.norm(real, axis=1, keepdims=True)

    points, rep, ideal = [], [], []
    for i, h in enumerate(holes):
        hit = comun.intersect(surface, origin_F, R @ real[j[i]])
        # representación: el orden nominal (sin tolerancias) sobre la misma superficie
        hit_nom = comun.intersect(surface, origin_F, R @ nominal[j[i]])
        ideal.append(hit_nom)
        rep.append(float(np.linalg.norm(hit_nom - targets_F[i])))
        pan, tilt = pan_tilt_from_direction(nominal[j[i]])
        record = comun.point_record(h["id"], targets_F[i], hit, normals[i], pan, tilt, 0.0)
        record.update(order_m=int(mn[j[i], 0]), order_n=int(mn[j[i], 1]),
                      representation_error_mm=round(rep[-1], 3))  # fmt: skip
        points.append(record)

    n_orders = len(base)
    result = comun.make_result(
        f"RUN_G04_DOE_{pattern['pattern_id']}_S{seed}",
        pattern, pose, seed, points, comun.rmse(ideal, targets_F), face_id,
    )  # fmt: skip
    result["summary"].update({
        "representation_rmse_mm": round(float(np.sqrt(np.mean(np.square(rep)))), 3),
        "representation_max_mm": round(float(np.max(rep)), 3),
        "fit_roll_deg": fit["roll_deg"],
        "fit_scale": fit["scale"],
        "fit_pan0_deg": fit["pan0_deg"],
        "fit_tilt0_deg": fit["tilt0_deg"],
        "n_orders": int(n_orders),
        "n_orders_used": int(len(np.unique(j))),
        "first_order_angle_deg": first_order_angle_deg(pval(params, "wavelength_nm", "common"),
                                                       pval(params, "period_um")),
        "power_per_order_mw": pval(params, "input_power_mw") * pval(params, "efficiency") / n_orders,
    })  # fmt: skip
    return result


def make_test_grid(params: dict, pose: dict, cloud=None, orders_x=(-4, -2, 0, 2, 4),
                   orders_z=(-3, -1, 1, 3)) -> dict:  # fmt: skip
    """Malla de prueba alineada con la rejilla: cada taladro está donde cae un orden (m, n) del
    DOE sin giro, escala 1 y sin apuntamiento. Con `cloud`, el (x, z) del collar es el del
    punto donde ese orden toca la superficie, para que el objetivo quede sobre el haz. Sirve para comprobar que el
    ajuste recupera la rejilla y que el error de representación es casi nulo."""
    lam = pval(params, "wavelength_nm", "common")
    mn, base = order_directions(int(pval(params, "max_order")), lam, pval(params, "period_um"))
    T_F_D = T_from_list(pose["T_F_D"])
    surface = None if cloud is None else comun.FaceSurface(cloud)
    holes = []
    for m in orders_x:
        for n in orders_z:
            k = int(np.where((mn[:, 0] == m) & (mn[:, 1] == n))[0][0])
            o, d = T_F_D[:3, 3], T_F_D[:3, :3] @ base[k]
            p = intersect_plane_y(o, d, 0.0) if surface is None else comun.intersect(surface, o, d)
            holes.append({"id": f"H{len(holes) + 1:03d}", "role": "ayuda",
                          "x_mm": round(float(p[0]), 3), "y_mm": 0.0,
                          "z_mm": round(float(p[2]), 3), "azimuth_deg": 0.0,
                          "inclination_deg": 0.0, "length_mm": 2400, "diameter_mm": 45})  # fmt: skip
    return {
        "schema_version": "1.0",
        "pattern_id": "PAT_G04_TESTGRID_0001",
        "frame": "F",
        "units": {"length": "mm", "angle": "deg"},
        "generator": {"model": "g04_doe_test_grid", "version": "1.0.0",
                      "equation_source": "malla de prueba alineada con la rejilla del DOE",
                      "equation_status": "no_aplica"},  # fmt: skip
        "section": {"type": "rectangular", "width_mm": 3500, "height_mm": 3500},
        "holes": holes,
    }


def sweep_orders(pattern, pose, cloud, params, orders=(5, 7, 10, 12, 15, 20), seed: int = 42):
    """Error del DOE contra el número de órdenes por eje. El periodo crece con M para que el
    campo cubierto sea el mismo (Λ = 17.7 µm · M / 12)."""
    rows = []
    for m in orders:
        p = {**params, "doe": {**params["doe"]}}
        p["doe"]["max_order"] = {"value": m}
        p["doe"]["period_um"] = {"value": params["doe"]["period_um"]["value"] * m / 12}
        s = simulate_doe(pattern, pose, cloud, p, seed)["summary"]
        rows.append({"max_order": m, "n_orders": s["n_orders"],
                     "period_um": round(p["doe"]["period_um"]["value"], 3),
                     "representation_rmse_mm": round(s["representation_rmse_mm"], 3),
                     "rmse_mm": round(s["rmse_mm"], 3), "max_mm": round(s["max_mm"], 3),
                     "power_per_order_mw": round(s["power_per_order_mw"], 6)})  # fmt: skip
    return rows


def write_sweep_csv(rows, path=OUT / "doe_error.csv"):
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [",".join(rows[0])] + [",".join(str(v) for v in r.values()) for r in rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


if __name__ == "__main__":
    from g04_simul.run import load_inputs

    inputs = load_inputs()
    params = load_params()
    res = simulate_doe(*inputs[:3], params, 42, inputs[3])
    write_json(res, OUT / "proj_sim_doe.json")
    s = res["summary"]
    print(
        f"proj_sim_doe.json: RMSE {s['rmse_mm']:.3f} mm | representación "
        f"{s['representation_rmse_mm']:.3f} mm"
    )
    print(write_sweep_csv(sweep_orders(*inputs[:3], params)))
    grid = make_test_grid(params, inputs[1], inputs[2])
    write_json(grid, DATA / "pattern_test_grid.json")
    rt = simulate_doe(grid, inputs[1], inputs[2], params, 42, inputs[3])
    write_json(rt, OUT / "proj_sim_doe_testgrid.json")
    print(f"malla de prueba: representación {rt['summary']['representation_rmse_mm']:.3f} mm")
