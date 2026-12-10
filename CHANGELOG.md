# Changelog

## [1.0.2] - 2026-12-09

### Cambiado
- Bitácoras de Marco, Gabriel y David en el mismo formato día por día que la de Abraham; registro del grupo actualizado hasta la versión 1.0.2.
- `docs/uso_ia.md`: uso estimado de IA del 60 %, concentrado en el código, con justificación y filas de los cuatro integrantes.
- ZIP con el nombre de la ficha: `G04_modulo_v1.0.2.zip` (antes `G04_simul_v1.0.1.zip`).
- Presentación corregida: RMSE de las tres arquitecturas en resultados, semilla de fabricación 2026 de los láseres fijos, criterio de 0.25 (exactitud), seguridad láser dentro de la matriz, pesos del grupo y figuras fig04 y fig06.

## [1.0.1] - 2026-12-09

### Cambiado
- Contrato v1.0.1: objetivo sobre la superficie, error tangencial y normal, `target_definition` y `baseline_rmse_mm` en las tres arquitecturas (`comun.py`).
- `drillproj_common/` y `schemas/` incluidos en el módulo.
- Lectura de PLY ASCII y binario.
- Pruebas sin `==` entre floats; 51 pruebas, 92 % de cobertura.
- Matriz, figuras y capítulo recalculados; pesos de la matriz justificados.

### Agregado
- Barrido de 200 semillas (`semillas.py`, `out/semillas_G04.csv`).
- `pytest-cov` en `requirements.txt`.
- Velocidad de barrido que exige el salto del galvo (`required_speed_deg_s`).

## [1.0.0] - 2026-12-09

Entrega final (día 15).

### Agregado
- Paquete `src/g04_simul/` con la interfaz obligatoria `python -m g04_simul run --arch {fixed_lasers|doe|galvo} ... --seed 42`, y `pyproject.toml`.
- Modo `python -m g04_simul demo` para la demostración en vivo con el mismo patrón.
- Malla de prueba del DOE (`data/pattern_test_grid.json`, `out/proj_sim_doe_testgrid.json`).
- `G04_fig01_esquema_arquitecturas.png`; figuras renumeradas según la ficha (seis en total).
- `docs/seguridad_laser.md` con la tabla informativa IEC 60825-1.
- `tests/test_reproducibilidad.py`: salida idéntica en dos corridas (37 pruebas en total).
- `docs/anexo_despeje_pan_tilt.tex` (despeje de Abraham).

### Cambiado
- Error de representación del DOE medido en el plano del patrón: 24.66 mm con la malla de muestra.
- Código formateado con black (línea de 100).
- Capítulo actualizado: pies de figura con fuente, tabla de seguridad, referencias con fecha de consulta.

## [0.3.0] - 2026-12-02

Integración de las cuatro partes del grupo sobre la estructura de los láseres fijos (Abraham).

### Agregado
- `doe.py` (Marco): código reconstruido desde el módulo base G04, con barrido de órdenes (`out/doe_error.csv`).
- `run.py`: interfaz común `--arch --pattern --face --pose --out --seed` y modo `all`.
- `matriz.py`: matriz de decisión calculada con la simulación, escala 1 a 5.
- `figuras.py`: cinco figuras de 1800 × 1000 px.
- `contrato.py`: rutas del paquete del contrato, de `data/` y de los parámetros.
- Pruebas `test_doe.py`, `test_integracion.py` y dos pruebas nuevas del galvo (33 en total).

### Cambiado
- Galvo (Gabriel): impacto con la superficie común en lugar del plano y = 0; tiempo de salto en `time_s` y en el refresco (45 → 33.7 Hz).
- Perspectiva (David): normal local de la nube y `evaluate_result` para las tres salidas.
- Parámetros unificados en `configs/params_G04.json`; `params_ref` de las tres salidas apunta a ese archivo.
- DOE con el mismo objetivo que las otras arquitecturas (posición del taladro en el patrón).

### Corregido
- Nombre de la figura del DOE (`Fig02_error-doe.png` → `G04_fig02_error_doe.png`).
- Capítulo con la estructura del contrato (título, 7 encabezados, 1800 a 2200 palabras).
- Fuente incompleta retirada de `docs/fuentes.md`.

## [0.1.0] - 2026-12-02
- Entregas individuales: láseres fijos (Abraham), DOE (Marco, solo JSON y figura), galvo (Gabriel), perspectiva y matriz (David).
