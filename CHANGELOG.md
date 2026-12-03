# Changelog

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
