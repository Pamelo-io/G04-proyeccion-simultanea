# G04 — Proyección simultánea de la malla de perforación

**Versión 0.3.0 · Avance del 3 de diciembre de 2026 · Exposición final: 10 de diciembre de 2026**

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
- **DOE** queda último: su rejilla es fija y no coincide con la malla de muestra. Solo por eso hay 25.6 mm de error (error de representación), y la potencia se reparte entre 625 puntos.
- Unos 7 mm del error de las tres arquitecturas vienen del relieve de la roca: el objetivo está en el plano del patrón (y = 0) y el haz cae sobre la superficie real.
- La diferencia entre galvo y láseres fijos es pequeña (0.16 puntos). Si se le da más peso a la visibilidad que a la flexibilidad, ganan los láseres fijos.

| Figura | Contenido |
|---|---|
| `G04_fig01_error_por_taladro.png` | Error 3D de cada taladro en las tres arquitecturas |
| `G04_fig02_error_doe.png` | Error del DOE por taladro y según el número de órdenes |
| `G04_fig03_refresco_vs_n.png` | Frecuencia de refresco del galvo contra el número de puntos |
| `G04_fig04_perspectiva.png` | Tamaño de mancha y uniformidad según el ángulo de incidencia |
| `G04_fig05_matriz_decision.png` | Puntajes de la matriz de decisión |

## Estado del avance

| Parte | Estado | Qué falta |
|---|---|---|
| Láseres fijos (Abraham) | Completa: días 0 a 7, 11 pruebas, salida aprobada | Despeje de pan y tilt en papel (anexo) |
| DOE (Marco) | Código integrado; salida y figura aprobadas | Días 2 a 4 de la bitácora, fila de uso de IA, página de Palmer |
| Galvo (Gabriel) | Integrado con la superficie real y el tiempo de salto; salida y figura aprobadas | Horas de la bitácora, página de Hecht, nota al pie del datasheet |
| Perspectiva y matriz (David) | Integradas; la matriz se calcula con la simulación | Fila de uso de IA |
| Integración del módulo | Completa: 33 pruebas, ZIP aprobado por el validador | — |
| Capítulo `docs/capitulo_G04.md` | Aprobado por el validador (7 secciones, 2107 palabras) | Revisión final del grupo |

**Para la versión final (10/12):** Monte Carlo para separar el sesgo de fabricación de la repetibilidad, incluir el error de la pose del dispositivo y probar el objetivo sobre la superficie 3D.

## Cómo correrlo

Requiere Python 3.11.

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows  |  source .venv/bin/activate (Linux y macOS)
pip install -r requirements.txt
```

El código usa `drillproj_common` del paquete del contrato, que no viene en este repositorio. El programa busca una carpeta `paquete_contrato_v1.0` en esta carpeta o en una superior. Si está en otro lugar, indique la ruta en la variable `DRILLPROJ_PKG`:

```bash
set DRILLPROJ_PKG=C:\ruta\paquete_contrato_v1.0      # Windows  |  export DRILLPROJ_PKG=...
```

```bash
python run.py all          # las tres arquitecturas, la matriz y las figuras (unos 30 s)
pytest -q                  # 33 pruebas
python run.py --arch fixed_lasers --pattern data/pattern_sample.json --face data/face_synthetic_sample.ply --pose data/device_pose_sample.json --out out/proj_sim_fixed.json --seed 42
```

Con `--arch doe` o `--arch galvo` se corren las otras dos arquitecturas, con los mismos argumentos. Cada parte también corre sola: `python output.py`, `python doe.py`, `python galvo.py`, `python matriz.py`, `python figuras.py`.

**Semillas:** `--seed` controla el azar de cada corrida (apuntamiento del DOE, espejos del galvo). Los errores de fabricación usan la semilla fija 2026, así una misma unidad conserva siempre el mismo sesgo.

**Validación** (desde la carpeta del paquete del contrato):

```bash
python tools/validate_contract.py zip G04_modulo_v0.3.0.zip
python tools/validate_contract.py file out/proj_sim_fixed.json
```

## Estructura

| Archivo | Parte | Qué hace |
|---|---|---|
| `plate.py`, `aiming.py`, `impact.py`, `tolerances.py`, `output.py` | Abraham | Placa de 22 láseres, apuntado, impacto con la superficie, tolerancias y salida |
| `doe.py` | Marco | Ecuación de la rejilla, ajuste de la rejilla a la malla, error de representación y barrido |
| `galvo.py` | Gabriel | Espejos (giro mecánico = ángulo óptico / 2), error de espejo y refresco |
| `perspectiva.py`, `matriz.py`, `figuras.py` | David | Incidencia, mancha y uniformidad; matriz de decisión; figuras |
| `run.py`, `contrato.py` | Grupo | Interfaz común y rutas |
| `configs/params_G04.json` | Grupo | Todos los parámetros con su fuente (los marcados "supuesto" no son mediciones) |
| `data/` | Contrato | Muestras de entrada |
| `out/` | — | `proj_sim_fixed.json`, `proj_sim_doe.json`, `proj_sim_galvo.json`, `doe_error.csv`, `decision_G04.json` |
| `docs/` | — | `capitulo_G04.md`, `bitacora.md`, `uso_ia.md`, `fuentes.md`, `matriz_decision.csv` |
| `figures/` | — | Cinco figuras de 1800 × 1000 px |
| `tests/` | — | 33 pruebas con pytest |

## Grupo

Abraham (láseres fijos) · Marco (DOE) · Gabriel (galvo) · David (perspectiva, uniformidad y matriz de decisión)
