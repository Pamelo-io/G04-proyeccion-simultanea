"""Figuras del capítulo (1800 × 1000 px: 9 × 5 pulgadas a 200 dpi, sin bbox_inches="tight").

fig01 error por taladro de las tres arquitecturas (David)
fig02 error del DOE: representación y 3D por taladro, y barrido de órdenes (Marco)
fig03 refresco del galvo contra N, con el tiempo de salto (Gabriel)
fig04 perspectiva: incidencia y mancha alargada por taladro (David)
fig05 matriz de decisión (David)

Paleta Okabe-Ito (Okabe e Ito, 2008). Requiere out/ generado (python run.py all).
"""

from __future__ import annotations

import csv

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from contrato import OUT, ROOT, load_params, read_json  # noqa: E402

FIG = ROOT / "figures"
COLORS = {"fixed_lasers": "#0072B2", "doe": "#E69F00", "galvo": "#009E73"}
LABELS = {"fixed_lasers": "Láseres fijos", "doe": "DOE", "galvo": "Galvo"}
FILES = {"fixed_lasers": "proj_sim_fixed.json", "doe": "proj_sim_doe.json",
         "galvo": "proj_sim_galvo.json"}  # fmt: skip


def _new(ncols: int = 1):
    return plt.subplots(1, ncols, figsize=(9, 5), dpi=200)


def _save(fig, name: str):
    FIG.mkdir(exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIG / name, dpi=200)
    plt.close(fig)
    print("figures/" + name)


def fig01(results):
    fig, ax = _new()
    ids = [p["hole_id"] for p in results["fixed_lasers"]["points"]]
    x = np.arange(len(ids))
    for k, arch in enumerate(FILES):
        e = [p["error_3d_mm"] for p in results[arch]["points"]]
        rmse = results[arch]["summary"]["rmse_mm"]
        ax.bar(x + (k - 1) * 0.27, e, 0.27, color=COLORS[arch],
               label=f"{LABELS[arch]} (RMSE {rmse:.1f} mm)")  # fmt: skip
    ax.axhline(22.5, ls="--", color="gray", lw=1, label="radio del taladro (22.5 mm)")
    ax.set_xticks(x, ids, rotation=90, fontsize=7)
    ax.set_ylabel("Error 3D [mm]")
    ax.set_title("Error de proyección por taladro (muestras del contrato)")
    ax.legend(fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    _save(fig, "G04_fig01_error_por_taladro.png")


def fig02(results):
    fig, (a1, a2) = _new(2)
    pts = results["doe"]["points"]
    x = np.arange(len(pts))
    a1.bar(x - 0.2, [p["representation_error_mm"] for p in pts], 0.4, color="#E69F00",
           label="representación (sin tolerancias)")  # fmt: skip
    a1.bar(x + 0.2, [p["error_3d_mm"] for p in pts], 0.4, color="#D55E00", label="3D (con tolerancias)")
    a1.set_xticks(x, [p["hole_id"] for p in pts], rotation=90, fontsize=6)
    a1.set_ylabel("Error [mm]")
    a1.set_title("DOE, M = 12 (625 órdenes)", fontsize=10)
    a1.legend(fontsize=7, loc="upper left")
    a1.grid(axis="y", alpha=0.3)
    rows = list(csv.DictReader((OUT / "doe_error.csv").open(encoding="utf-8")))
    m = [int(r["max_order"]) for r in rows]
    a2.plot(m, [float(r["representation_rmse_mm"]) for r in rows], "o-", color="#E69F00",
            label="RMSE de representación")  # fmt: skip
    a2.plot(m, [float(r["rmse_mm"]) for r in rows], "s--", color="#D55E00", label="RMSE 3D")
    a2.set_xlabel("Órdenes por eje M (periodo proporcional a M)")
    a2.set_ylabel("RMSE [mm]")
    a2.set_title("Barrido del número de órdenes", fontsize=10)
    a2.legend(fontsize=7)
    a2.grid(alpha=0.3)
    _save(fig, "G04_fig02_error_doe.png")


def fig03(params):
    """Gabriel: f = 1/(N·(t_dwell + t_salto)). Umbrales en docs/fuentes.md."""
    fig, ax = _new()
    n = np.arange(1, 201)
    t_salto = params["galvo"]["t_salto_s"]["value"]
    for t_ms in (0.5, 1.0, 2.0):  # t_dwell supuestos
        ax.plot(n, 1 / (n * (t_ms / 1000 + t_salto)),
                label=f"t_dwell = {t_ms} ms + salto {t_salto * 1e6:.0f} µs")  # fmt: skip
        ax.plot(n, 1 / (n * t_ms / 1000), ls=":", lw=0.8, color=ax.lines[-1].get_color())
    ax.axhspan(50, 90, color="gray", alpha=0.25,
               label="Parpadeo, luz uniforme: 50–90 Hz (Mańkowska et al., 2021)")  # fmt: skip
    ax.axhspan(500, 1000, color="red", alpha=0.12,
               label="Phantom array: 500–1000 Hz (Miller et al., 2023)")  # fmt: skip
    ax.axvline(22, ls=":", color="gray", label="malla de muestra (N = 22)")
    ax.set_yscale("log")
    ax.set_xlabel("Número de puntos N")
    ax.set_ylabel("Frecuencia de refresco f [Hz]")
    ax.set_title("Refresco del galvo (punteado: sin tiempo de salto)", fontsize=10)
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(fontsize=7, loc="upper right")
    _save(fig, "G04_fig03_refresco_vs_n.png")


def fig04(results, decision):
    from drillproj_common.frames import T_from_list
    from impact import read_ply
    from perspectiva import evaluate_result

    params = load_params()["common"]
    pose = read_json(ROOT / "data" / "device_pose_sample.json")
    cloud = read_ply(ROOT / "data" / "face_synthetic_sample.ply")
    origin = T_from_list(pose["T_F_D"])[:3, 3]
    fig, (a1, a2) = _new(2)
    for arch in FILES:
        sp = evaluate_result(results[arch], origin, cloud, params["beam_d0_mm"]["value"],
                             params["beam_divergence_mrad"]["value"] * 1e-3)  # fmt: skip
        inc = [s.incidence_angle_deg for s in sp]
        a1.plot(inc, [s.elongated_diameter_mm for s in sp], "o", color=COLORS[arch],
                label=LABELS[arch], alpha=0.8)  # fmt: skip
        a2.plot(inc, [s.uniformity_index for s in sp], "o", color=COLORS[arch],
                label=f"{LABELS[arch]} (U mín/máx {decision['metrics'][arch]['uniformity_min_max']:.2f})",
                alpha=0.8)  # fmt: skip
    a1.set_xlabel("Ángulo de incidencia α [°]")
    a1.set_ylabel("Eje mayor de la mancha d/cos α [mm]")
    a1.set_title("Mancha: d = d0 + θz, alargada 1/cos α", fontsize=10)
    a2.set_xlabel("Ángulo de incidencia α [°]")
    a2.set_ylabel("Índice de uniformidad")
    a2.set_title("Uniformidad: cos α · factor de divergencia", fontsize=10)
    for a in (a1, a2):
        a.grid(alpha=0.3)
        a.legend(fontsize=7)
    _save(fig, "G04_fig04_perspectiva.png")


def fig05(decision):
    s = decision["scores"]
    crit = [k for k in decision["weights"]]
    fig, ax = _new()
    x = np.arange(len(crit) + 1)
    for k, arch in enumerate(FILES):
        vals = [s[arch][c] for c in crit] + [s[arch]["total"]]
        ax.bar(x + (k - 1) * 0.27, vals, 0.27, color=COLORS[arch], label=LABELS[arch])
    names = [f"{c}\n(peso {decision['weights'][c]})" for c in crit] + ["TOTAL\nponderado"]
    ax.set_xticks(x, names, fontsize=7)
    ax.set_ylim(0, 5.5)
    ax.set_ylabel("Puntaje (1 a 5)")
    ax.set_title("Matriz de decisión calculada con la simulación", fontsize=10)
    ax.legend(fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    _save(fig, "G04_fig05_matriz_decision.png")


def main():
    results = {a: read_json(OUT / f) for a, f in FILES.items()}
    decision = read_json(OUT / "decision_G04.json")
    fig01(results)
    fig02(results)
    fig03(load_params())
    fig04(results, decision)
    fig05(decision)


if __name__ == "__main__":
    main()
