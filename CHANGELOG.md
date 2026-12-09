# Changelog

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
