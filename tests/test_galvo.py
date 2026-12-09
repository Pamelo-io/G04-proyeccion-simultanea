"""Pruebas del simulador galvo (G04).

Correr desde la carpeta del módulo: pytest -q
"""

import copy
import json
from pathlib import Path

from jsonschema import Draft202012Validator

from g04_simul.contrato import SCHEMAS
from g04_simul.galvo import periodo_refresco_s, simular_galvo
from g04_simul.impact import read_ply

RAIZ = Path(__file__).resolve().parent.parent


def leer(ruta):
    with open(RAIZ / ruta, encoding="utf-8") as f:
        return json.load(f)


PATTERN = leer("data/pattern_sample.json")
POSE = leer("data/device_pose_sample.json")
PARAMS = leer("configs/params_G04.json")
NUBE = read_ply(RAIZ / "data" / "face_synthetic_sample.ply")


def params_sin_error():
    """Copia de los parámetros con el error del espejo en cero."""
    p = copy.deepcopy(PARAMS)
    p["galvo"]["sigma_espejo_deg"]["value"] = 0.0
    return p


def test_angulo_espejo_h001():
    """Regla del espejo: el espejo gira la MITAD que el rayo. Valor calculado a mano para H001."""
    r = simular_galvo(PATTERN, POSE, params_sin_error(), seed=42)
    h001 = r["points"][0]
    assert h001["hole_id"] == "H001"
    assert abs(h001["pan_deg"] / 2 - (-0.859)) < 0.001  # espejo X
    assert abs(h001["tilt_deg"] / 2 - 1.145) < 0.001  # espejo Y


def test_sin_error_cae_exacto():
    """Si el espejo no tiene error, el rayo tiene que caer exactamente en el taladro."""
    r = simular_galvo(PATTERN, POSE, params_sin_error(), seed=42)
    assert all(p["error_3d_mm"] < 1e-6 for p in r["points"])
    assert r["summary"]["max_mm"] < 1e-6


def test_misma_semilla_mismo_resultado():
    """Requisito de aceptación: misma semilla → salida idéntica. Otra semilla → otra salida."""
    a = simular_galvo(PATTERN, POSE, PARAMS, seed=42)
    b = simular_galvo(PATTERN, POSE, PARAMS, seed=42)
    c = simular_galvo(PATTERN, POSE, PARAMS, seed=7)
    assert a == b
    assert a["points"] != c["points"]


def test_salida_cumple_contrato():
    """La salida cumple el esquema projection_result y es 'simultaneous' (galvo casi simultáneo)."""
    r = simular_galvo(PATTERN, POSE, PARAMS, seed=42)
    esquema = leer(SCHEMAS / "projection_result.schema.json")
    errores = list(Draft202012Validator(esquema).iter_errors(r))
    assert errores == [], errores
    assert r["architecture"] == "simultaneous"
    assert PARAMS["galvo"]["quasi_simultaneous"] is True
    assert len(r["points"]) == len(PATTERN["holes"])


def test_tiempos_en_orden():
    """El galvo visita los puntos uno tras otro: cada time_s es mayor que el anterior."""
    r = simular_galvo(PATTERN, POSE, PARAMS, seed=42)
    tiempos = [p["time_s"] for p in r["points"]]
    assert tiempos == sorted(tiempos) and len(set(tiempos)) == len(tiempos)


def test_superficie_real_sin_error():
    """Con la nube y sin error de espejo, el error es solo el corrimiento por el relieve: el
    objetivo está en y = 0 y el haz cae sobre la roca, que tiene ±15 mm de relieve."""
    r = simular_galvo(PATTERN, POSE, params_sin_error(), seed=42, nube=NUBE)
    for p in r["points"]:
        assert abs(p["projected_mm"][1]) < 25.0  # el impacto está sobre la roca
    assert 0.0 < r["summary"]["max_mm"] < 20.0


def test_refresco_incluye_salto():
    """f = 1/(N·(t_dwell + t_salto)): con 22 puntos, 1 ms y 350 µs da 33.7 Hz."""
    f = 1 / periodo_refresco_s(22, PARAMS)
    assert abs(f - 1 / (22 * 0.00135)) < 1e-9
    r = simular_galvo(PATTERN, POSE, PARAMS, seed=42)
    assert abs(r["points"][1]["time_s"] - 0.00135) < 1e-9
