# G04 — Proyección simultánea, v0.3.0

Simulador de tres arquitecturas para proyectar a la vez la malla de perforación sobre un frente irregular: **láseres fijos** (Abraham), **DOE** (Marco) y **galvo** (Gabriel). David hizo la perspectiva, la uniformidad, la matriz de decisión y la integración. La salida usa el esquema `projection_result` 1.0 del contrato.

> Las entradas son muestras sintéticas. Los valores con fuente "supuesto" en `configs/params_G04.json` no son mediciones.

## Instalación (Python 3.11)

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows  |  source .venv/bin/activate (Linux y macOS)
pip install -r requirements.txt
```

El código usa `drillproj_common` del paquete del contrato, que no se copia al módulo. Se busca una carpeta `paquete_contrato_v1.0` en esta carpeta o en una superior, o en la variable `DRILLPROJ_PKG`:

```bash
set DRILLPROJ_PKG=C:\ruta\paquete_contrato_v1.0      # Windows  |  export DRILLPROJ_PKG=...
```

## Uso

```bash
python run.py all                  # tres arquitecturas, matriz y figuras (unos 30 s)
python run.py --arch fixed_lasers --pattern data/pattern_sample.json --face data/face_synthetic_sample.ply --pose data/device_pose_sample.json --out out/proj_sim_fixed.json --seed 42
python run.py --arch doe   ...     # mismos argumentos
python run.py --arch galvo ...
pytest -q                          # 33 pruebas
```

Cada parte también corre sola: `python output.py`, `python doe.py`, `python galvo.py`, `python matriz.py`, `python figuras.py`.

Semillas: `--seed` controla el azar de cada corrida (apuntamiento del DOE, espejos del galvo). Los errores de fabricación usan la semilla fija 2026; los láseres fijos solo tienen error de fabricación.

## Estructura

| Archivo | Parte | Qué hace |
|---|---|---|
| `plate.py`, `aiming.py`, `impact.py`, `tolerances.py`, `output.py` | Abraham | Placa, apuntado, impacto con la superficie, tolerancias y salida de los láseres fijos |
| `doe.py` | Marco | Ecuación de la rejilla, ajuste de la rejilla a la malla, error de representación y barrido |
| `galvo.py` | Gabriel | Espejos (ángulo mecánico = óptico / 2), error de espejo y refresco |
| `perspectiva.py`, `matriz.py`, `figuras.py` | David | Incidencia, mancha y uniformidad; matriz de decisión; figuras |
| `run.py`, `contrato.py` | Grupo | Interfaz común y rutas |
| `configs/params_G04.json` | Grupo | Parámetros con su fuente |
| `data/` | Contrato | Muestras de entrada |
| `out/` | — | `proj_sim_fixed.json`, `proj_sim_doe.json`, `proj_sim_galvo.json`, `doe_error.csv`, `decision_G04.json` |
| `docs/` | — | `capitulo_G04.md`, `bitacora.md`, `uso_ia.md`, `fuentes.md`, `matriz_decision.csv` |
| `figures/` | — | Cinco figuras de 1800 × 1000 px |

## Resultados (muestras del contrato)

| Arquitectura | RMSE (mm) | Máximo (mm) | Total matriz (1 a 5) |
|---|---|---|---|
| Láseres fijos | 9.05 | 15.95 | 3.35 |
| DOE | 26.08 | 40.89 | 2.15 |
| Galvo | 7.35 | 14.45 | 3.51 |

El DOE tiene 25.56 mm de error de representación: una rejilla fija no reproduce la malla de muestra. El galvo refresca a 33.7 Hz con 22 taladros, por debajo del umbral de parpadeo.

## Puerta de calidad (desde el paquete del contrato)

```bash
python tools/validate_contract.py zip G04_modulo_v0.3.0.zip
python tools/validate_contract.py file out/proj_sim_fixed.json
```
