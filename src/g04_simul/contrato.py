"""Rutas comunes del módulo: paquete del contrato, datos de entrada y parámetros.

El paquete del contrato (drillproj_common, schemas, tools) no se copia al módulo. Se busca en
la variable de entorno DRILLPROJ_PKG o en una carpeta paquete_contrato_v1.0 (o
trabajo/paquete_contrato_v1.0) en esta carpeta o en alguna carpeta superior.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # carpeta del módulo (contiene src/, data/, out/)
DATA = ROOT / "data"
OUT = ROOT / "out"
PARAMS_PATH = ROOT / "configs" / "params_G04.json"
PARAMS_REF = "configs/params_G04.json"


def _find_package() -> Path:
    if os.environ.get("DRILLPROJ_PKG"):
        return Path(os.environ["DRILLPROJ_PKG"]).resolve()
    for folder in (ROOT, *ROOT.parents):
        for cand in (
            folder / "paquete_contrato_v1.0",
            folder / "trabajo" / "paquete_contrato_v1.0",
        ):
            if (cand / "drillproj_common").is_dir():
                return cand
    raise FileNotFoundError(
        "No se encontró paquete_contrato_v1.0. Defina DRILLPROJ_PKG con la ruta del paquete."
    )


PACKAGE = _find_package()
SCHEMAS = PACKAGE / "schemas"
if str(PACKAGE) not in sys.path:
    sys.path.insert(0, str(PACKAGE))


def read_json(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_params() -> dict:
    return read_json(PARAMS_PATH)


def write_json(data: dict, path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path
