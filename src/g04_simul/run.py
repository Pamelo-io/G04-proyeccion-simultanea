"""Interfaz común del módulo G04.

Uso:
  python -m g04_simul run --arch fixed_lasers --pattern data/pattern_sample.json
      --face data/face_synthetic_sample.ply --pose data/device_pose_sample.json
      --out out/proj_sim_fixed.json --seed 42
  python -m g04_simul all    (las tres arquitecturas, malla de prueba, matriz y figuras)
  python -m g04_simul demo --pattern P.json   (las tres con el mismo patrón y tabla comparativa)

Semillas: --seed controla el azar de cada corrida (apuntamiento del DOE, repetibilidad de los
espejos del galvo). Los errores de fabricación (montaje de cada láser fijo, error de cada orden
del DOE) usan la semilla fija de fabricación (2026), así la misma unidad conserva su sesgo.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from g04_simul.contrato import DATA, OUT, load_params, read_json, write_json
from g04_simul.impact import read_ply

ARCHS = ("fixed_lasers", "doe", "galvo")
OUT_NAMES = {"fixed_lasers": "proj_sim_fixed.json", "doe": "proj_sim_doe.json",
             "galvo": "proj_sim_galvo.json"}  # fmt: skip


def load_inputs(pattern=DATA / "pattern_sample.json", face=DATA / "face_synthetic_sample.ply",
                pose=DATA / "device_pose_sample.json"):  # fmt: skip
    """Devuelve (pattern, pose, nube de puntos, face_id)."""
    face = Path(face)
    meta = face.with_name(face.name.replace("synthetic_sample.ply", "meta_sample.json"))
    face_id = read_json(meta)["face_id"] if meta.exists() and meta != face else None
    return read_json(pattern), read_json(pose), read_ply(face), face_id


def simulate(arch: str, pattern: dict, pose: dict, cloud: np.ndarray, face_id, seed: int) -> dict:
    params = load_params()
    if arch == "fixed_lasers":
        from g04_simul.output import build_result
        from g04_simul.tolerances import FABRICATION_SEED

        # los láseres fijos solo tienen error de fabricación: su semilla es la de fabricación
        return build_result(pattern, pose, cloud, face_id, FABRICATION_SEED)
    if arch == "doe":
        from g04_simul.doe import simulate_doe

        return simulate_doe(pattern, pose, cloud, params, seed, face_id)
    if arch == "galvo":
        from g04_simul.galvo import simular_galvo

        return simular_galvo(pattern, pose, params, seed, nube=cloud, face_id=face_id)
    raise ValueError(f"Arquitectura desconocida: {arch}")


def compare(inputs, seed: int = 42, out_dir: Path | None = OUT) -> dict:
    """Corre las tres arquitecturas con el mismo patrón y muestra la tabla comparativa."""
    results = {}
    print(f"Patrón {inputs[0]['pattern_id']}: {len(inputs[0]['holes'])} taladros, semilla {seed}")
    print(f"{'arquitectura':13s} {'MAE':>8s} {'RMSE':>8s} {'máx':>8s} {'p95':>8s}  (mm)")
    for arch in ARCHS:
        results[arch] = simulate(arch, *inputs, seed)
        if out_dir is not None:
            write_json(results[arch], Path(out_dir) / OUT_NAMES[arch])
        s = results[arch]["summary"]
        print(f"{arch:13s} {s['mae_mm']:8.2f} {s['rmse_mm']:8.2f} {s['max_mm']:8.2f} "
              f"{s['p95_mm']:8.2f}")  # fmt: skip
    return results


def run_all(seed: int = 42) -> dict:
    """Corre las tres arquitecturas con las muestras, la malla de prueba, la matriz y figuras."""
    from g04_simul import doe, figuras, matriz

    inputs = load_inputs()
    results = compare(inputs, seed)
    params = load_params()
    doe.write_sweep_csv(doe.sweep_orders(*inputs[:3], params))
    grid = doe.make_test_grid(params, inputs[1], inputs[2])
    write_json(grid, DATA / "pattern_test_grid.json")
    write_json(doe.simulate_doe(grid, inputs[1], inputs[2], params, seed, inputs[3]),
               OUT / "proj_sim_doe_testgrid.json")  # fmt: skip
    matriz.main()
    figuras.main()
    return results


def main(argv=None):
    ap = argparse.ArgumentParser(description="Simulador G04 de proyección simultánea")
    ap.add_argument("mode", nargs="?", default="run", choices=["run", "all", "demo"])
    ap.add_argument("--arch", choices=ARCHS)
    ap.add_argument("--pattern", default=DATA / "pattern_sample.json")
    ap.add_argument("--face", default=DATA / "face_synthetic_sample.ply")
    ap.add_argument("--pose", default=DATA / "device_pose_sample.json")
    ap.add_argument("--out")
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args(argv)
    if a.mode == "all":
        run_all(a.seed)
        return
    if a.mode == "demo":
        out_dir = Path(a.out) if a.out else Path("out_demo")
        compare(load_inputs(a.pattern, a.face, a.pose), a.seed, out_dir)
        print(f"Salidas en {out_dir}")
        return
    if not a.arch:
        ap.error("falta --arch (o use: python -m g04_simul all)")
    res = simulate(a.arch, *load_inputs(a.pattern, a.face, a.pose), a.seed)
    out = write_json(res, a.out or OUT / OUT_NAMES[a.arch])
    print(f"{out}: RMSE = {res['summary']['rmse_mm']:.3f} mm "
          f"(tangencial {res['summary']['tangential_rmse_mm']:.3f} mm)")


if __name__ == "__main__":
    main()
