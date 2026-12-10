# G04 — Proyección simultánea de la malla de perforación

**Versión 1.0.2 · Contrato v1.0.1 y feedback del docente (día 15) · Exposición: 10 de diciembre de 2026**

## De qué trata

En una mina, antes de perforar, hay que marcar en el frente de roca dónde va cada taladro. Este proyecto simula un dispositivo que **proyecta con láser todos los puntos de la malla a la vez** (o tan rápido que parecen simultáneos) sobre un frente irregular, para que el operador vea dónde perforar.

Se comparan tres formas de hacerlo:

| Arquitectura | Idea | Responsable |
|---|---|---|
| **Láseres fijos** | Un láser por taladro, cada uno orientado en el montaje. Todos encendidos a la vez. | Abraham |
| **DOE** (elemento óptico difractivo) | Un solo láser atraviesa una rejilla que lo divide en una cuadrícula fija de puntos. | Marco |
| **Galvo** (espejos galvanométricos) | Un solo láser y dos espejos que lo mueven de taladro en taladro muy rápido. | Gabriel |

David se encargó de la perspectiva (tamaño y deformación de la mancha sobre la roca), la uniformidad, la matriz de decisión y la integración del capítulo.

Todo es simulación: no se construye hardware. Las entradas son las muestras del paquete de contrato: un patrón de 22 taladros, una nube de 3000 puntos del frente con relieve de ±15 mm y la pose del dispositivo, a 5 m del frente. Para cada arquitectura se calcula dónde cae realmente cada haz y cuánto se aleja del taladro (error 3D). La salida sigue el esquema `projection_result` 1.0 del contrato.

## Resultados

| Arquitectura | RMSE 3D | RMSE tangencial | Error máximo | Puntaje (1 a 5) |
|---|---|---|---|---|
| Láseres fijos | 5.38 mm | 5.38 mm | 10.32 mm | 3.52 |
| DOE | 25.27 mm | 25.27 mm | 40.66 mm | 2.15 |
| Galvo | 2.04 mm | 2.04 mm | 4.11 mm | **3.75** |

Qué significan:

- El objetivo de cada taladro es donde su eje corta la roca; el relieve ya no cuenta como error.
- **Galvo** es el más exacto y cambia la malla por software, pero redibuja a 33.7 Hz (cifra optimista), por debajo del umbral de parpadeo.
- **Láseres fijos** son simultáneos y brillantes, pero cada malla nueva obliga a reorientar 22 láseres.
- **DOE** queda último: su rejilla es fija (24.7 mm de error de representación; 0 mm con una malla alineada).
- La semilla 42 es favorable: con 200 semillas la mediana del RMSE es 6.27 mm (fijos), 25.30 mm (DOE) y 2.48 mm (galvo).
- La ventaja del galvo depende de los pesos: dando más peso a la visibilidad ganan los láseres fijos.

| Figura | Contenido |
|---|---|
| `G04_fig01_esquema_arquitecturas.png` | Esquema de las tres arquitecturas frente a la roca |
| `G04_fig02_error_doe.png` | Error de representación del DOE por taladro y según el número de órdenes |
| `G04_fig03_refresco_vs_n.png` | Frecuencia de refresco del galvo contra el número de puntos |
| `G04_fig04_comparacion_error.png` | Error 3D por taladro de las tres arquitecturas |
| `G04_fig05_perspectiva.png` | Mancha alargada y uniformidad contra la incidencia |
| `G04_fig06_matriz_decision.png` | Puntajes de la matriz de decisión |

## Estado: versión 1.0.2

| Pedido del docente | Estado |
|---|---|
| Estructura `src/g04_simul/` y `python -m g04_simul run` | Sí |
| Objetivo sobre superficie y error tangencial en las tres | Sí |
| Sin comparaciones de floats con `==` | Sí |
| PLY ASCII y binario | Sí |
| Cobertura | 92 % (51 pruebas) |
| `drillproj_common/` v1.0.1 sin modificar y ZIP con `pack_zip.py` | Sí |

La línea base (error sin tolerancias) es 0 mm en láseres fijos y galvo. En el DOE es 24.7 mm porque su error de representación es propio de la rejilla.

Bitácora completa día por día para los cuatro integrantes (`docs/bitacora.md`). Uso de IA declarado: 60 %, concentrado en el código (`docs/uso_ia.md`).

## Material de la exposición

`material_exposicion/` tiene la presentación (`G04_presentacion.pptx`) y la guía de estudio del grupo (`G04_guia_estudio.docx`). No va dentro del ZIP del módulo.

## Demostración (día 15)

```bash
python -m g04_simul demo --pattern data/pattern_sample.json --seed 42
python -m g04_simul demo --pattern data/pattern_test_grid.json --seed 42
```

Corre las tres arquitecturas con el mismo patrón y muestra MAE, RMSE, máximo y p95 de cada una. El segundo patrón muestra que el DOE solo acierta cuando la malla coincide con su rejilla.

## Cómo correrlo

Requiere Python 3.11 (las versiones fijadas en `requirements.txt` son para 3.11; con 3.14 las pruebas se ejecutaron con numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2 y pytest 9.2.0).

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows  |  source .venv/bin/activate (Linux y macOS)
pip install -r requirements.txt
pip install -e .                  # instala g04_simul (o: set PYTHONPATH=src)
```

`drillproj_common/` y `schemas/` (contrato v1.0.1, sin modificar) van incluidos en la raíz del módulo.

```bash
python -m g04_simul.semillas   # barrido de 200 semillas
python -m g04_simul all        # tres arquitecturas, malla de prueba, matriz y figuras (unos 40 s)
pytest -q                      # 51 pruebas
python -m g04_simul run --arch fixed_lasers --pattern data/pattern_sample.json --face data/face_synthetic_sample.ply --pose data/device_pose_sample.json --out out/proj_sim_fixed.json --seed 42
```

Con `--arch doe` o `--arch galvo` se corren las otras dos arquitecturas, con los mismos argumentos.

**Semillas:** `--seed` controla el azar de cada corrida (apuntamiento del DOE, espejos del galvo). Los errores de fabricación usan la semilla fija 2026, así una misma unidad conserva siempre el mismo sesgo.

**Validación** (desde la carpeta del paquete del contrato):

```bash
python tools/validate_contract.py zip G04_modulo_v1.0.2.zip
python tools/validate_contract.py file out/proj_sim_fixed.json
```

## Estructura

| Archivo | Parte | Qué hace |
|---|---|---|
| `src/g04_simul/plate.py`, `aiming.py`, `impact.py`, `tolerances.py`, `output.py` | Abraham | Placa de 22 láseres, apuntado, impacto con la superficie, tolerancias y salida |
| `src/g04_simul/doe.py` | Marco | Ecuación de la rejilla, ajuste a la malla, error de representación, malla de prueba y barrido |
| `src/g04_simul/galvo.py` | Gabriel | Espejos (giro mecánico = ángulo óptico / 2), error de espejo y refresco |
| `src/g04_simul/perspectiva.py`, `matriz.py`, `figuras.py` | David | Incidencia, mancha y uniformidad; matriz de decisión; figuras |
| `src/g04_simul/run.py`, `contrato.py`, `__main__.py` | Grupo | Interfaz común y rutas |
| `configs/params_G04.json` | Grupo | Todos los parámetros con su fuente (los marcados "supuesto" no son mediciones) |
| `data/` | Contrato y grupo | Muestras de entrada y `pattern_test_grid.json` |
| `out/` | — | Tres salidas, salida de la malla de prueba, `doe_error.csv`, `decision_G04.json` |
| `docs/` | — | `capitulo_G04.md`, `bitacora.md`, `uso_ia.md`, `fuentes.md`, `matriz_decision.csv`, `seguridad_laser.md`, `anexo_despeje_pan_tilt.tex` |
| `figures/` | — | Seis figuras de 1800 × 1000 px |
| `tests/` | — | 51 pruebas con pytest |

## Grupo

Abraham (láseres fijos) · Marco (DOE) · Gabriel (galvo) · David (perspectiva, uniformidad y matriz de decisión)
