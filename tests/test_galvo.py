"""Pruebas del simulador galvo (G04), contrato v1.0.1."""

import copy
import json
import math

import pytest
from jsonschema import Draft202012Validator

from g04_simul.contrato import DATA, SCHEMAS, load_params, read_json
from g04_simul.galvo import periodo_refresco_s, simular_galvo
from g04_simul.impact import read_ply

PATTERN = read_json(DATA / "pattern_sample.json")
POSE = read_json(DATA / "device_pose_sample.json")
PARAMS = load_params()
NUBE = read_ply(DATA / "face_synthetic_sample.ply")


def simular(params=PARAMS, seed=42):
    return simular_galvo(PATTERN, POSE, params, seed, NUBE)


def con(**cambios):
    p = copy.deepcopy(PARAMS)
    for k, v in cambios.items():
        p["galvo"][k]["value"] = v
    return p


def test_angulo_espejo_h001():
    """El espejo gira la mitad que el rayo; cálculo a mano desde (0, -5000, 1500)."""
    h = simular(con(sigma_espejo_deg=0.0))["points"][0]
    x, y, z = h["target_mm"]
    pan = math.degrees(math.atan2(x, y + 5000.0))
    tilt = math.degrees(math.atan2(z - 1500.0, math.hypot(x, y + 5000.0)))
    assert h["pan_deg"] / 2 == pytest.approx(pan / 2, abs=5e-4)
    assert h["tilt_deg"] / 2 == pytest.approx(tilt / 2, abs=5e-4)


def test_sin_error_cae_exacto():
    assert simular(con(sigma_espejo_deg=0.0))["summary"]["max_mm"] < 0.01


def test_el_error_crece_con_sigma():
    chico = simular(con(sigma_espejo_deg=0.005))["summary"]["rmse_mm"]
    grande = simular(con(sigma_espejo_deg=0.02))["summary"]["rmse_mm"]
    assert grande > 2 * chico


@pytest.mark.parametrize("seed", [7, 32])
def test_semillas_donde_el_metodo_comun_oscila(seed):
    assert simular(seed=seed)["summary"]["max_mm"] < 15


def test_misma_semilla_mismo_resultado():
    def texto(r):
        return json.dumps(r, sort_keys=True)

    assert texto(simular()) == texto(simular())
    assert texto(simular()) != texto(simular(seed=7))


def test_salida_cumple_contrato():
    r = simular()
    esquema = read_json(SCHEMAS / "projection_result.schema.json")
    assert list(Draft202012Validator(esquema).iter_errors(r)) == []
    assert r["architecture"] == "simultaneous"
    assert PARAMS["galvo"]["quasi_simultaneous"] is True


def test_refresco_incluye_salto():
    """f = 1/(N·(t_dwell + t_salto)): 22 puntos, 1 ms y 350 µs dan 33.7 Hz."""
    r = simular()
    assert periodo_refresco_s(22, PARAMS) == pytest.approx(22 * 0.00135)
    assert r["scan"]["refresh_hz"] == pytest.approx(33.67, abs=0.01)
    assert r["points"][1]["time_s"] == pytest.approx(0.00135)


def test_velocidad_de_barrido_requerida():
    """Velocidad que exige el mayor salto si se hace en t_salto."""
    s = simular()["scan"]
    assert s["required_speed_deg_s"] == pytest.approx(s["max_jump_mechanical_deg"] / 0.00035, rel=1e-3)
    assert s["max_jump_mechanical_deg"] > 0.1  # mayor que el paso del datasheet


def test_un_solo_punto_no_salta():
    assert periodo_refresco_s(1, PARAMS) == pytest.approx(0.001)
