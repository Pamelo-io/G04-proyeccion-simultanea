"""Rutas comunes del módulo: paquete del contrato, datos de entrada y parámetros.

drillproj_common/ y schemas/ (contrato v1.0.1, sin modificar) van en la raíz del módulo.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # carpeta del módulo (contiene src/, data/, out/)
DATA = ROOT / "data"
OUT = ROOT / "out"
PARAMS_PATH = ROOT / "configs" / "params_G04.json"
PARAMS_REF = "configs/params_G04.json"


PACKAGE = ROOT  # drillproj_common/ va en la raíz del módulo
SCHEMAS = ROOT / "schemas"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def read_json(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_params() -> dict:
    return read_json(PARAMS_PATH)


def write_json(data: dict, path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path
