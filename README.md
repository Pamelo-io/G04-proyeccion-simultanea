# G04 — Proyección simultánea de la malla de perforación

**Versión 1.0.0 · Entrega final (día 15) · Exposición: 10 de diciembre de 2026**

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

| Arquitectura | RMSE | Error máximo | Puntaje en la matriz (1 a 5) |
|---|---|---|---|
| Láseres fijos | 9.05 mm | 15.95 mm | 3.35 |
| DOE | 26.08 mm | 40.89 mm | 2.15 |
| Galvo | 7.35 mm | 14.45 mm | **3.51** |

Qué significan:

- **Galvo** es el más exacto y el único que cambia la malla por software. Pero con 22 taladros redibuja la malla a 33.7 Hz, por debajo del umbral de parpadeo (50 a 90 Hz), y cada punto está encendido solo 1/30 del tiempo, así que se ve más tenue.
- **Láseres fijos** son simultáneos y brillantes, pero cada malla nueva obliga a reorientar 22 láseres.
- **DOE** queda último: su rejilla es fija y no coincide con la malla de muestra. Solo por eso hay 24.7 mm de error (error de representación), y la potencia se reparte entre 625 puntos. Con una malla de prueba alineada con la rejilla, ese error es 0 mm: una rejilla fija solo reproduce mallas hechas a su medida.
- Unos 7 mm del error de las tres arquitecturas vienen del relieve de la roca: el objetivo está en el plano del patrón (y = 0) y el haz cae sobre la superficie real.
- La diferencia entre galvo y láseres fijos es pequeña (0.16 puntos). Si se le da más peso a la visibilidad que a la flexibilidad, ganan los láseres fijos.

| Figura | Contenido |
|---|---|
| `G04_fig01_esquema_arquitecturas.png` | Esquema de las tres arquitecturas frente a la roca |
| `G04_fig02_error_doe.png` | Error de representación del DOE por taladro y según el número de órdenes |
| `G04_fig03_refresco_vs_n.png` | Frecuencia de refresco del galvo contra el número de puntos |
| `G04_fig04_comparacion_error.png` ## Estado: versión final 1.0.0

Cumple los criterios de aceptación de la ficha G04:

| Criterio | Estado |
|---|---|
| Las tres salidas pasan `validate_contract.py file` | Sí (`out/proj_sim_fixed.json`, `proj_sim_doe.json`, `proj_sim_galvo.json`) |
| Error de representación del DOE cuantificado con una malla de prueba | Sí: 0.000 mm con la malla alineada, 24.66 mm con la de muestra |
| Matriz con al menos 6 criterios y pesos que suman 1 | Sí (`docs/matriz_decision.csv`) |
| Al menos 10 fuentes verificables | Sí: 16 en `docs/fuentes.md` |
| Salida idéntica en dos corridas con la misma semilla | Sí (`tests/test_reproducibilidad.py`) |
| ZIP, capítulo y figuras | `validate_contract.py zip`: APROBADO; capítulo de 2185 palabras; 6 figuras de 1800 × 1000 px |

Pendientes de cada integrante (solo ellos pueden completarlos): Marco, días 2 a 4 de la bitácora y su fila de uso de IA; Gabriel, horas de la bitácora, página de Hecht y nota al pie del datasheet; David, su fila de uso de IA.

Mejoras posibles fuera del alcance: Monte Carlo para separar el sesgo de fabricación de la repetibilidad, error de la pose del dispositivo y objetivo sobre la superficie 3D.

## Demostración (día 15)

```bash
python -m g04_simul demo --pattern data/pattern_sample.json --seed 42
python -m g04_simul demo --pattern data/pattern_test_grid.json --seed 42
```

Corre las tres arquitecturas con el mismo patrón y muestra MAE, RMSE, máximo y p95 de cada una. El segundo patrón muestra que el DOE solo acierta cuando la malla coincide con su rejilla.

## Cómo correrlo

Requiere Python 3.11.

```bash
python -m venv .venv
.venv\Scriptsctivate            # Windows  |  source .venv/bin/activate (Linux y macOS)
pip install -r requirements.txt
pip install -e .                  # instala g04_simul (o: set PYTHONPATH=src)
```

El código usa `drillproj_common` del paquete del contrato, que no viene en este repositorio. Se busca una carpeta `paquete_contrato_v1.0` en esta carpeta o en una superior; si está en otro lugar, indique la ruta en `DRILLPROJ_PKG`:

```bash
set DRILLPROJ_PKG=C:uta\paquete_contrato_v1.0      # Windows  |  export DRILLPROJ_PKG=...
```

```bash
python -m g04_simul all        # tres arquitecturas, malla de prueba, matriz y figuras (unos 40 s)
pytest -q                      # 37 pruebas
python -m g04_simul run --arch fixed_lasers --pattern data/pattern_sample.json --face data/face_synthetic_sample.ply --pose data/device_pose_sample.json --out out/proj_sim_fixed.json --seed 42
```

Con `--arch doe` o `--arch galvo` se corren las otras dos arquitecturas, con los mismos argumentos.

**Semillas:** `--seed` controla el azar de cada corrida (apuntamiento del DOE, espejos del galvo). Los errores de fabricación usan la semilla fija 2026, así una misma unidad conserva siempre el mismo sesgo.

**Validación** (desde la carpeta del paquete del contrato):

```bash
python tools/validate_contract.py zip G04_modulo_v1.0.0.zip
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
| `tests/` | — | 37 pruebas con pytest |

sv`, `decision_G04.json` |
| `docs/` | — | `capitulo_G04.md`, `bitacora.md`, `uso_ia.md`, `fuentes.md`, `matriz_decision.csv` |
| `figures/` | — | Cinco figuras de 1800 × 1000 px |
| `tests/` | — | 33 pruebas con pytest |

## Grupo

Abraham (láseres fijos) · Marco (DOE) · Gabriel (galvo) · David (perspectiva, uniformidad y matriz de decisión)
