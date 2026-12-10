"""Pruebas de la integración: parámetros coherentes, salidas del contrato y matriz."""

import csv

import pytest
from jsonschema import Draft202012Validator

from g04_simul import plate
from g04_simul import tolerances
from g04_simul.contrato import OUT, ROOT, SCHEMAS, load_params, read_json
from g04_simul.run import ARCHS, load_inputs, simulate

PARAMS = load_params()


def test_parametros_de_abraham_coinciden_con_el_json():
    fx = PARAMS["fixed_lasers"]
    assert fx["mount_sigma_deg"]["value"] == pytest.approx(tolerances.ANGLE_SIGMA_DEG)
    assert fx["origin_sigma_mm"]["value"] == pytest.approx(tolerances.POSITION_SIGMA_MM)
    assert fx["plate_pitch_mm"]["value"] == pytest.approx(plate.PITCH_MM)
    assert PARAMS["common"]["fabrication_seed"]["value"] == tolerances.FABRICATION_SEED
    assert PARAMS["galvo"]["quasi_simultaneous"] is True


@pytest.fixture(scope="module")
def results():
    inputs = load_inputs()
    return {a: simulate(a, *inputs, 42) for a in ARCHS}


def test_tres_salidas_cumplen_el_esquema(results):
    v = Draft202012Validator(read_json(SCHEMAS / "projection_result.schema.json"))
    for arch, r in results.items():
        assert list(v.iter_errors(r)) == [], arch
        assert r["architecture"] == "simultaneous"
        assert [p["hole_id"] for p in r["points"]] == [
            p["hole_id"] for p in results["fixed_lasers"]["points"]
        ]


def test_mismo_objetivo_en_las_tres(results):
    t = [p["target_mm"] for p in results["fixed_lasers"]["points"]]
    for r in results.values():
        assert [p["target_mm"] for p in r["points"]] == [pytest.approx(x, abs=1e-3) for x in t]


def test_matriz_pesos_y_escala():
    rows = list(csv.DictReader((ROOT / "docs" / "matriz_decision.csv").open(encoding="utf-8")))
    crit = [r for r in rows if r["criterio"] != "total"]
    assert len(crit) == 6
    assert abs(sum(float(r["peso"]) for r in crit) - 1.0) < 1e-9
    for r in crit:
        for k in ("puntaje_fixed", "puntaje_doe", "puntaje_galvo"):
            assert 1.0 <= float(r[k]) <= 5.0


def test_out_coincide_con_la_simulacion(results):
    # los JSON de out/ son los que produce el código actual (python run.py all)
    for arch, name in (("fixed_lasers", "proj_sim_fixed.json"), ("galvo", "proj_sim_galvo.json")):
        assert read_json(OUT / name)["summary"] == pytest.approx(results[arch]["summary"])
