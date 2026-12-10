# Bitácora del módulo G04 (Proyección simultánea)

Esta bitácora tiene dos partes:

- **Parte A. Registro día por día**, ordenado según los 15 días del plan de la ficha G04.
- **Parte B. Detalle por integrante**, día por día con la fecha real (secciones 1 a 4), y las etapas del grupo (secciones 5 a 9).

Cómo se armó la Parte A: cada entrada sale de la bitácora de un integrante, de un archivo del módulo o de un commit del repositorio. La fecha es la de esa evidencia. Varios días del plan se hicieron el mismo día real; por ejemplo, Gabriel hizo sus días 2 a 7 entre el 25-11 y el 02-12, y la integración cubrió los días 8 a 10 el 02-12. Entre el 04-12 y el 08-12 no hay actividad registrada.

| Integrante | Rol en la ficha | Sección de detalle |
|---|---|---|
| Abraham | A: láseres fijos | 1 |
| Marco | B: DOE y error de representación | 2 |
| Gabriel | A: galvo | 3 |
| David | C: perspectiva, uniformidad, matriz de decisión e integración | 4 |

---

## Parte A. Registro día por día

### Día 1. Lectura, instalación y fuentes

| Fecha | Integrante | Hecho | Evidencia | Bloqueos |
|---|---|---|---|---|
| 2026-11-24 | Gabriel | Lectura de la ficha y del manual; reparto de roles; instalación de dependencias; pruebas del paquete 6/6 | `pytest tests/test_frames.py` | Paquete con carpeta doble; `ModuleNotFoundError: drillproj_common` |
| 2026-11-25 | David | Revisión de la ficha G04; alcance de las tres arquitecturas, unidades y roles | Sección 4 | Ninguno |
| 2026-11-26 | Abraham | Python 3.11.9 con `.venv`; numpy 2.2.6, scipy 1.15.3, pytest 8.4.1; `leer_patron.py` (7 claves del patrón) | `src/g04_simul/leer_patron.py` | Script ejecutado desde otra carpeta; error de sintaxis en `__name__` (corregidos) |
| 2026-11-27 | Abraham | Lectura de los 4 archivos del contrato; tabla de campos con unidad y marco; preguntas 1 a 3 | Sección 1, día 1 | El contrato no define el marco de `target_mm` |
| 2026-11-25 | Marco | Lectura de la ficha y del paquete; instalación de dependencias | Sección 2, día 1 | Python 3.12.3 en lugar de 3.11 |

**Siguiente paso:** modelar los láseres fijos (A) y los ángulos de la rejilla (B), y preparar la incidencia (C).

### Día 2. Núcleo: placa y ángulos

| Fecha | Integrante | Hecho | Evidencia |
|---|---|---|---|
| 2026-11-25 | Gabriel | Ángulos ópticos por taladro; giro de espejo = óptico / 2; H001: −0.859° y 1.145°; rango ±8.87° mecánicos | `paso2_angulos.py` (entrega de Gabriel) |
| 2026-11-26 | David | Ecuaciones de incidencia, mancha d(z) = d0 + θ·z, alargamiento 1/cos α y uniformidad | Sección 4 |
| 2026-11-28 | Abraham | Placa de 4 × 6 con paso de 30 mm, centrada; se quitan dos esquinas opuestas → 22 puntos simétricos con y = 0 | `plate.py` |
| 2026-11-26 | Marco | Ecuación de la rejilla d·sin θ = m·λ; cosenos α = m·s y β = n·s con s = λ/Λ; láser de 532 nm | Sección 2, día 2 |

**Siguiente paso:** pruebas de la placa y superficie de la roca.

### Día 3. Núcleo: pruebas de la placa y superficie

| Fecha | Integrante | Hecho | Evidencia |
|---|---|---|---|
| 2026-11-26 | Gabriel | Análisis del `.ply`: el punto más cercano da 31.9 mm de error medio; se elige la interpolación (1.86 mm de error de profundidad) | Sección 3, día 3 |
| 2026-11-29 | Abraham | Pruebas de simetría respecto al origen y de número de puntos: pasan | `tests/test_plate.py` |
| 2026-11-27 | Marco | Periodo Λ = 17.7 µm: 1.72° entre órdenes (≈ 150 mm a 5 m); órdenes −12 a 12 → 625 haces | Sección 2, día 3 |

**Siguiente paso:** apuntado de los láseres y disparo del galvo con error.

### Día 4. Núcleo: apuntado y disparo con error

| Fecha | Integrante | Hecho | Evidencia |
|---|---|---|---|
| 2026-11-27 | Gabriel | Error de espejo σ = 0.01°, semilla 42: MAE 1.88 mm sobre un plano; con σ = 0 el error es 0 | `paso3_disparo.py` (entrega de Gabriel) |
| 2026-11-28 | David | Módulo `optics_perspective.py`: incidencia, mancha, alargamiento y uniformidad | `perspectiva.py`, `tests/test_perspectiva.py` |
| 2026-11-30 | Abraham | `aiming.py`: dirección objetivo − origen; tilt = asin(d_z), pan = atan2(d_x, d_y); despeje en papel; H001 a mano: pan −1.72°, tilt 2.29° (igual que la muestra); prueba de ida y vuelta con 100 objetivos | `aiming.py`, `tests/test_aiming.py`, `docs/anexo_despeje_pan_tilt.tex` |
| 2026-11-28 | Marco | Ajuste de la rejilla fija con 4 grados de libertad (giro, escala, pan0, tilt0) | Sección 2, día 4 |

**Siguiente paso:** primera salida en el formato del contrato.

### Día 5. Entrega 1: salidas del contrato

| Fecha | Integrante | Hecho | Evidencia |
|---|---|---|---|
| 2026-11-30 | Gabriel | `galvo.py` con los argumentos de la interfaz y `params_G04.json`; `proj_sim_galvo.json` APROBADO; dos corridas idénticas | `galvo.py` |
| 2026-11-30 | David | Estructura de `matriz_decision.csv` con 6 criterios y pesos que suman 1; revisión de la norma IEC 60825-1 | `docs/matriz_decision.csv` |
| 2026-12-01 | Abraham | `impact.py`: corte con un plano y = constante y con la superficie (media de 8 vecinos, tolerancia 0.01 mm) | `impact.py`, `tests/test_impact.py` |
| 2026-11-30 | Marco | Código de las órdenes 2D, orden más cercano y ajuste (búsqueda gruesa + Nelder-Mead, semilla 42) | Sección 2, día 5 |

**Entrega 1:** versión 0.1.0, las entregas individuales (ver CHANGELOG).

### Día 6. Tolerancias, pruebas y figura de refresco

| Fecha | Integrante | Hecho | Evidencia |
|---|---|---|---|
| 2026-12-01 | Gabriel | 5 pruebas del galvo y `pytest.ini`; fig03 de 1800 × 1000 px APROBADA | `tests/test_galvo.py`, `figures/G04_fig03_refresco_vs_n.png` |
| 2026-12-02 | Abraham | `tolerances.py`: 0.05° en pan y tilt, 0.5 mm de posición, generador de fabricación con semilla 2026; prueba de reproducibilidad | `tolerances.py`, `tests/test_tolerances.py` |
| 2026-12-01 | Marco | Error de representación por taladro; tolerancias del proyector y de cada orden (0.03 mrad) | Sección 2, día 6 |

### Día 7. Salidas completas, fuentes y borradores

| Fecha | Integrante | Hecho | Evidencia |
|---|---|---|---|
| 2026-12-02 | Abraham | `output.py`: láser i → taladro i, errores de fabricación e impacto sobre el `.ply`; `proj_sim_fixed.json` APROBADO (RMSE 9.05 mm); 11 pruebas | `output.py`, `out/proj_sim_fixed.json` |
| 2026-12-02 | Gabriel | 5 fuentes verificadas en el original; con t_dwell = 1 ms, f = 45 Hz | `docs/fuentes.md` |
| 2026-12-02 | David | Borrador del capítulo y de `fuentes.md`; plan de las figuras | Sección 4 |
| 2026-12-02 | Marco | `proj_sim_doe.json` con M = 12: RMSE de representación 24.6 mm y RMSE 3D 26.6 mm; APROBADO | Sección 2, día 7 |

**Bloqueos del día:** Marco no entregó código; el galvo usaba un plano provisional; el capítulo de David no pasaba el validador.

### Día 8. DOE e integración del galvo

| Fecha | Integrante | Hecho | Evidencia |
|---|---|---|---|
| 2026-12-02 | Grupo | `doe.py` reconstruido desde el módulo base G04 con el modelo de la bitácora de Marco: RMSE 26.08 mm | `doe.py`, `tests/test_doe.py` |
| 2026-12-02 | Grupo | El galvo corta el haz con la superficie común (`impact.intersect_surface`): RMSE de 2.04 a 7.35 mm. Se agrega el tiempo de salto (350 µs): f de 45 a 33.7 Hz | `galvo.py`, `configs/params_G04.json` |

### Días 9 y 10. Entrega 2: tres salidas validadas

| Fecha | Integrante | Hecho | Evidencia |
|---|---|---|---|
| 2026-12-02 | Grupo | Parámetros unificados; las tres salidas con el mismo objetivo (y = 0) y validadas; interfaz común `run.py`; 33 pruebas | `out/`, `tests/test_integracion.py` |
| 2026-12-02 | Grupo | Repositorio git y primer commit (`0b25fe8`) | Historial de GitHub |
| 2026-12-03 | Grupo | Avance presentado con la versión 0.3.0; README con resumen y estado de cada parte (`f5340d0`) | `README.md`, CHANGELOG |

**Entrega 2:** versión 0.3.0, presentada como avance el 03-12. No se generó la versión 0.2.0.

### Días 11 a 13. Perspectiva, uniformidad y matriz de decisión

| Fecha | Integrante | Hecho | Evidencia |
|---|---|---|---|
| 2026-12-02 | Grupo | Normal local de la nube y `evaluate_result` para las tres salidas: incidencia máxima de unos 23°, mancha media de 7.17 mm, uniformidad mín/máx de 0.92 | `perspectiva.py`, `figures/G04_fig05_perspectiva.png` |
| 2026-12-02 | Grupo | Matriz calculada con la simulación, escala 1 a 5, con los pesos de David: galvo 3.51, láseres fijos 3.35, DOE 2.15 | `matriz.py`, `docs/matriz_decision.csv` |
| 2026-12-09 | Grupo | Malla de prueba del DOE: error de representación de 0.000 mm frente a 24.66 mm con la malla de muestra | `data/pattern_test_grid.json`, `out/proj_sim_doe_testgrid.json` |
| 2026-12-09 | Grupo | Tabla informativa de seguridad láser IEC 60825-1 | `docs/seguridad_laser.md` |

### Día 14. Capítulo y puerta de calidad

| Fecha | Integrante | Hecho | Evidencia |
|---|---|---|---|
| 2026-12-02 | Grupo | Capítulo armado con el texto de cada parte; APROBADO (2107 palabras) | `docs/capitulo_G04.md` |
| 2026-12-09 | Grupo | Capítulo actualizado (6 figuras con fuente, tabla de seguridad, referencias con fecha de consulta): APROBADO, 2185 palabras | `docs/capitulo_G04.md` |
| 2026-12-09 | Grupo | Paquete `src/g04_simul` con `python -m g04_simul run`; código con black; prueba de salida idéntica; 37 pruebas; `validate_contract.py zip`: APROBADO | `tests/test_reproducibilidad.py`, `G04_modulo_v1.0.0.zip` |

### Día 15. Entrega final y demostración

| Fecha | Integrante | Hecho | Evidencia |
|---|---|---|---|
| 2026-12-09 | Grupo | Versión 1.0.0 publicada (etiqueta `v1.0.0`); modo `python -m g04_simul demo` preparado | Repositorio, CHANGELOG |
| 2026-12-09 | Gabriel y grupo | Versión 1.0.1: contrato v1.0.1 (objetivo sobre la superficie, error tangencial y normal), PLY binario, 200 semillas, 51 pruebas | CHANGELOG, `out/semillas_G04.csv` |
| 2026-12-09 | Grupo | Versión 1.0.2: bitácoras completas, uso de IA, ZIP con el nombre de la ficha y presentación corregida | CHANGELOG, `G04_modulo_v1.0.2.zip` |
| 2026-12-10 | Grupo | Demostración de las tres arquitecturas con el mismo patrón y comparación en vivo | Se registra después de la exposición |

---

## Parte B. Detalle por integrante

## 1. Abraham (láseres fijos)
### Día 0 (26-11-2026):
En el día 0 instalé la versión de Python que pide el proyecto, la 3.11. Mi primera instalación era la 3.12, así que puse la 3.11.9 con winget y creé el entorno nuevo con esa versión. El entorno de 3.12 no lo borré: quedó guardado como .venv312 por si hace falta.
Creamos la carpeta parte_pamelo, donde guardamos todos los archivos y avances, incluida esta bitácora.
Instalamos las librerías con las versiones que pide el proyecto: numpy 2.2.6, scipy 1.15.3 y pytest 8.4.1.
Escribí leer_patron.py, que abre pattern_sample.json y muestra qué tipo es la raíz y cuáles son sus claves. Salió un dict con 7 claves: schema_version, pattern_id, frame, units, generator, section y holes.
Tuve dos problemas: ejecuté el script desde la carpeta equivocada y a una línea le faltaba el punto antes de __name__. Los dos quedaron corregidos.

### Día 1 (27-11-2026):
Leí los cuatro archivos del contrato: pattern_sample.json, device_pose_sample.json, projection_result_sample.json y la cabecera de face_synthetic_sample.ply.
Anoté en notas.md la tabla de campos, con su unidad y su marco (F o D). El contrato no define el marco de target_mm ni de projected_mm, así que los dejé marcados como no especificados.
Revisé el esquema projection_result y vi que architecture solo permite "sequential" y "simultaneous". Nuestro capítulo usa "simultaneous" y la muestra usa "sequential", así que hay que preguntarlo al grupo.

**Pregunta 1 (diferencia entre F y D):** el marco F tiene su origen en el centro de la base del frente, con X a la derecha, Y hacia la roca y Z hacia arriba. El marco D tiene su origen en la intersección de los ejes pan y tilt; con pan 0 y tilt 0 el haz sale por +Y. La matriz T_F_D pasa puntos de D a F (p_F = T_F_D @ p_D) y viene guardada por filas, en 16 números.

**Pregunta 2 (qué representa device_pose):** en device_pose_sample.json la traslación de T_F_D es (0, −5000, 1500) mm. Eso quiere decir que el origen de D está a 5 m delante del frente, sobre el eje Y negativo, y a 1.5 m de altura. En la muestra la parte de rotación es la identidad, así que el dispositivo mira directo al frente. La posición tiene una incertidumbre de 5 mm por eje y la orientación de 0.05° por eje. Esos dos valores son los que usamos después como error de pose, así que la matriz nos ubica el dispositivo, pero no con exactitud.

**Pregunta 3 (qué debe calcular la arquitectura):** para cada punto, la arquitectura toma el patrón (taladros en F) y la pose, y devuelve projected_mm, que es donde cae el haz real sobre el frente, y también pan_deg y tilt_deg, los ángulos con los que se apunta. Después compara projected_mm con target_mm y calcula error_3d_mm como la norma de la diferencia. Si cambian el patrón o la pose, cambian projected_mm, pan y tilt, y con eso cambia el error. El resumen se calcula con MAE, RMSE, máximo y percentil 95.

### Día 2 (28-11-2026):
Hice plate.py. Elegí una placa de 4 filas y 6 columnas, que da 24 posiciones, con paso de 30 mm.
Calculé el centrado de cada columna y cada fila para que el centro de la placa quede en el origen. Para quedarme con 22 puntos tenía que quitar 2 de las 24 posiciones. Quité dos esquinas opuestas (arriba a la izquierda y abajo a la derecha) porque cada una es la opuesta de la otra respecto al origen: si quitaba dos posiciones cualquiera, la placa dejaba de ser simétrica y la suma de x ya no daba 0.
La función devuelve los 22 puntos con y = 0. Verifiqué que son 22 y que la suma de x da 0.

### Día 3 (29-11-2026):
Escribí test_plate.py con la prueba de simetría respecto al origen (para cada punto, su opuesto también está en la placa) y la prueba de número de puntos. Pasan las dos.

### Día 4 (30-11-2026):
Hice aiming.py. La dirección de cada láser es el vector objetivo − origen, normalizado.
Pan y tilt los saco con la fórmula del contrato despejada, usando frames.py del paquete.
Hice el despeje en papel. El tilt sale de la tercera componente de la dirección, tilt = asin(d_z), y el pan sale de dividir la primera entre la segunda, pan = atan2(d_x, d_y). Lo probé a mano con H001 y me dio pan = −1.72° y tilt = 2.29°, que son los mismos valores de projection_result_sample.json.
La prueba de ida y vuelta (test_aiming.py) pasa con 100 objetivos al azar: de pan y tilt vuelvo a la misma dirección.

### Día 5 (1-12-2026):
Hice impact.py. Primero la intersección del rayo con un plano y = constante, despejando t = (y_plano − o_y) / d_y. Si el rayo es paralelo o el plano queda detrás, no hay impacto.
Después la superficie del .ply: corto el rayo con un plano, tomo la profundidad media de los 8 puntos más cercanos de la nube y vuelvo a cortar, hasta que el cambio sea menor que 0.01 mm.
Usé 8 puntos porque la nube tiene ruido (2 mm según face_meta_sample.json): con un solo punto el resultado dependería del ruido de ese punto, y promediando varios se suaviza. Puse 0.01 mm de tolerancia porque es mucho más chico que los errores que estamos midiendo, que son de varios milímetros.
Las pruebas están en test_impact.py; con una superficie plana el resultado coincide con el plano.

### Día 6 (2-12-2026):
Hice tolerances.py con errores de 0.05° en pan y en tilt y de 0.5 mm de posición por eje.
Los errores los sortea un generador solo para fabricación, con semilla fija. Elegí 2026 por el año; el número en sí no importa, lo que importa es que sea siempre el mismo para que salgan los mismos errores en cada corrida.
En test_tolerances.py probé que con la misma semilla salen los mismos errores y con otra semilla salen distintos.

### Día 7 (2-12-2026):
Hice output.py, que junta todo: cada láser de la placa apunta a su taladro del patrón, se le suman sus errores y se calcula dónde cae sobre el .ply.
Para saber qué láser va a qué taladro usé el mismo orden: el láser 1 de la placa apunta al taladro H001, el 2 al H002, y así. Es lo más simple y cada taladro tiene su láser.
Como objetivo usé la posición de cada taladro en pattern_sample.json, que es donde tiene que caer el punto.
Escribe proj_sim_fixed.json con los campos de projection_result. El campo params_ref es obligatorio y no tenemos un archivo de parámetros, así que puse tolerances.py, que es donde están los valores de 0.05° y 0.5 mm. Lo validé con validate_contract.py file y salió APROBADO.
Con la semilla 2026 el RMSE dio 9.0 mm y el máximo 16.0 mm. Las 11 pruebas pasan.

---

## 2. Marco (DOE)
### Día 1 (25-11-2026):
Leí la ficha G04 y el paquete del contrato: los esquemas, frames.py y validate_contract.py.
Instalé numpy, scipy, matplotlib, jsonschema, pytest y black. La ficha pide Python 3.11 y mi entorno tenía la 3.12.3; las pruebas del paquete pasaron igual, así que seguí con esa versión y lo anoté para revisarlo con el grupo.

### Día 2 (26-11-2026):
Estudié cómo funciona un DOE. Un solo haz atraviesa una rejilla y sale dividido en órdenes de difracción. La ecuación de la rejilla con incidencia normal es d·sin θ = m·λ.
Para una rejilla cruzada en dos ejes, el orden (m, n) sale con cosenos directores α = m·s y β = n·s, con s = λ/Λ, y la tercera componente es γ = √(1 − α² − β²).
Elegí un láser verde de 532 nm porque es el que más se ve y el que usan los DOE comerciales que encontré (Edmund Optics y HOLO/OR).

### Día 3 (27-11-2026):
Elegí el periodo de la rejilla. Quería que dos órdenes vecinos caigan separados más o menos como dos taladros de la malla, unos 150 mm a 5 m.
Con Λ = 17.7 µm y 532 nm el ángulo entre órdenes da 1.72°, y tan(1.72°) × 5000 ≈ 150 mm. Lo comprobé a mano y con el código.
Con órdenes de −12 a 12 en cada eje salen 25 × 25 = 625 haces, que cubren de sobra los 22 taladros de la muestra.

### Día 4 (28-11-2026):
Me di cuenta de que la rejilla es fija de fábrica: no se puede mover cada punto como en el galvo. Lo único que se puede ajustar en el montaje es el giro del DOE sobre su eje, un zoom afocal que cambia la escala y la dirección del proyector (pan0 y tilt0).
Planteé el ajuste como un problema de minimizar la distancia entre cada taladro y su orden más cercano, con esos cuatro grados de libertad.

### Día 5 (30-11-2026):
Programé las órdenes de difracción en 2D y la búsqueda del orden más cercano para cada taladro.
Para el ajuste hice primero una búsqueda gruesa de valores iniciales y después Nelder-Mead, con semilla 42. Probé que con giro 0 y escala 1 el orden (0, 0) sale justo hacia adelante.

### Día 6 (1-12-2026):
Calculé el error de representación: la distancia entre cada taladro y el punto de su orden, sin tolerancias. Ese error es propio de la rejilla, porque la malla de muestra no está alineada con ella.
Después sumé las tolerancias (apuntamiento y giro del proyector, error de ángulo de cada orden de 0.03 mrad según HOLO/OR) y corté cada haz con la superficie para tener el error 3D.

### Día 7 (2-12-2026):
Generé out/proj_sim_doe.json con el caso nominal (M = 12) y lo pasé por validate_contract.py file: salió APROBADO. El RMSE de representación dio 24.6 mm y el RMSE 3D 26.6 mm.
Hice la figura del error por taladro. Quedaron pendientes alinear el CSV con el JSON (diferían en el cuarto decimal), citar el periodo como supuesto de diseño y explicar el factor de zoom (0.9465).

### Día 8 (2-12-2026):
En la integración el código del DOE se pasó a doe.py dentro del módulo común, con el mismo objetivo y la misma superficie que las otras dos arquitecturas. El RMSE quedó en 26.08 mm y la figura se renombró a G04_fig02_error_doe.png.

### Día 9 (9-12-2026):
Hice la malla de prueba: 20 taladros puestos justo sobre órdenes de la rejilla. Con esa malla el error de representación da 0.000 mm, y con la malla de muestra 24.66 mm. Eso responde la pregunta de la ficha: el DOE solo acierta cuando la malla coincide con su rejilla; con otra malla hace falta otro DOE.

---

## 3. Gabriel (galvo)
### Día 1 (24-11-2026):
Leí la ficha G04 y el manual, y en el reparto de roles me tocó el galvo.
Antes de programar aclaré qué significa simular: no es una animación, es calcular con geometría dónde cae cada rayo y cuánto se desvía. Un rayo es un origen (la posición del dispositivo, matriz T_F_D) más una dirección (pan y tilt).
Instalé numpy, jsonschema, pytest y scipy, y corrí pytest tests/test_frames.py: pasaron las 6 pruebas.
Tuve un problema de rutas: el paquete venía dentro de una carpeta doble y VS Code estaba abierto en Downloads, así que salía ModuleNotFoundError: drillproj_common. Lo resolví abriendo la carpeta interna del paquete.

### Día 2 (25-11-2026):
Hice paso2_angulos.py. Para cada taladro paso el punto objetivo al marco del dispositivo con invert_T y apply_T, y saco los ángulos ópticos con pan_tilt_from_direction.
Por la ley de reflexión el espejo gira la mitad del ángulo óptico. Para H001 me dio espejo X = −0.859° y espejo Y = +1.145°. Lo comprobé a mano: tan(1.718°) × 5000 ≈ 150 mm, que es la x del taladro.
El giro máximo para los 22 taladros es ±8.35° en X y ±8.87° en Y mecánicos; ese rango queda como requisito para elegir un galvo comercial.

### Día 3 (26-11-2026):
Analicé cómo choca el rayo con la roca. El frente es una nube de 3000 puntos sueltos, separados unos 64 mm, con relieve de −18 a +18 mm.
Comparé dos métodos con 5000 rayos al azar. Si tomo el punto medido más cercano, el error medio es 31.9 mm y el máximo 102 mm, mucho más que el error del galvo. Si interpolo la superficie y avanzo por el rayo hasta cruzarla, el error de profundidad medio es 1.86 mm, que da entre 0.1 y 1 mm de corrimiento lateral.
Elegí la interpolación como método común. Mientras tanto dejé una roca plana en y = 0 en donde_choca().

### Día 4 (27-11-2026):
Hice paso3_disparo.py. A cada espejo le sumo un error normal de σ = 0.01° (supuesto) con semilla 42; en el haz ese error se duplica.
Disparo el rayo, lo corto con la roca y mido la distancia al taladro: MAE 1.88 mm, RMSE 2.04 mm, máximo 4.10 mm y p95 3.75 mm. Coincide con mi cálculo a mano (5000 mm × 0.02° ≈ 1.75 mm por eje).
Como control, con σ = 0 todos los errores dan 0.00 mm.

### Día 5 (30-11-2026):
Pasé todo a galvo.py, que lee los parámetros de configs/params_G04.json y acepta los mismos argumentos que la interfaz obligatoria.
Escribe out/proj_sim_galvo.json con architecture "simultaneous" y, para cada taladro, objetivo, impacto, error, ángulos y tiempo de llegada (time_s = i × t_dwell). Lo validé con validate_contract.py file y salió APROBADO.
Corrí dos veces con la semilla 42 y los archivos salieron idénticos (mismo hash SHA-256).

### Día 6 (1-12-2026):
Escribí tests/test_galvo.py con cinco pruebas: regla del espejo contra el cálculo a mano, caso sin error, repetibilidad, esquema del contrato y orden de visita. Agregué pytest.ini para no depender de variables de entorno. Pasan las 11 pruebas.
Hice la fig03 con f = 1/(N · t_dwell) para 0.5, 1 y 2 ms. El validador me marcó que la figura debía ir en figures/, llamarse G04_figNN_descripcion.png y medir 1800 × 1000 px; lo corregí y salió APROBADA.

### Día 7 (2-12-2026):
Busqué fuentes con Perplexity y abrí cada una en el original. Corregí un autor mal atribuido, un año equivocado, una ubicación que no existía y modelos mezclados en la tabla del datasheet. Quedaron 5 fuentes en docs/fuentes.md.
Con 22 taladros y t_dwell = 1 ms el galvo refresca a 45 Hz, por debajo del umbral de parpadeo (50 a 90 Hz, Mańkowska et al., 2021). Como máximo puede mostrar 11 taladros sin parpadeo. En seguridad, Schulmeister (2025) indica que un escáner con el espejo trabado se evalúa como haz fijo.

### Día 8 (2-12-2026):
En la integración el galvo dejó la roca plana y pasó a cortar el haz con la misma superficie que las otras arquitecturas. También se sumó el tiempo de salto entre taladros (350 µs, Cambridge Technology), y el refresco bajó de 45 a 33.7 Hz.

### Día 9 (9-12-2026):
Pedí aplicar el contrato v1.0.1 y el feedback del docente. El objetivo de cada taladro pasó a ser donde su eje corta la roca, así que el relieve ya no suma error. Con eso el RMSE del galvo volvió a 2.04 mm. Se agregó la velocidad de barrido que exige el salto (required_speed_deg_s) y un barrido de 200 semillas: la mediana del galvo es 2.48 mm.

---

## 4. David (perspectiva, uniformidad y matriz)
### Día 1 (25-11-2026):
Revisé la ficha G04 y los lineamientos del proyecto. Anoté el alcance de las tres arquitecturas (fixed_lasers, doe y galvo), que todo va en milímetros y grados, y qué le toca a cada rol. A mí me tocó la perspectiva, la uniformidad, la matriz de decisión y la integración del capítulo.

### Día 2 (26-11-2026):
Definí las ecuaciones de mi parte. El ángulo de incidencia α se mide entre el haz y la normal local de la roca.
El diámetro de la mancha crece con la distancia: d(z) = d0 + θ·z. Si el haz llega inclinado, la mancha se alarga en 1/cos α. La uniformidad la tomé como cos α por el factor de divergencia, porque la misma potencia se reparte en una mancha más grande.

### Día 3 (28-11-2026):
Programé optics_perspective.py con funciones para la incidencia, el tamaño de la mancha, el alargamiento y la uniformidad. Usé frames.py del paquete sin reescribirlo.
Escribí las pruebas de cada función con casos que se pueden revisar a mano, por ejemplo que con α = 0 el alargamiento es 1.

### Día 4 (30-11-2026):
Armé docs/matriz_decision.csv con los seis criterios de la ficha: exactitud, flexibilidad, complejidad, tiempo, visibilidad y seguridad láser.
Le di 0.25 a la exactitud, porque marcar bien es el fin del equipo, y 0.15 a cada uno de los otros cinco; la suma da 1. Revisé la norma IEC 60825-1 para el criterio de seguridad, sin poner valores que no tuvieran fuente.

### Día 5 (2-12-2026):
Hice el borrador del capítulo (secciones 1 a 7) y ordené docs/fuentes.md en APA 7 con fecha de consulta. Planifiqué las figuras en 1800 × 1000 px con la paleta Okabe-Ito.
En la integración se agregó a mi módulo la normal local de la nube (PCA de los 8 vecinos) y evaluate_result, para aplicarlo a las tres salidas. La incidencia máxima dio unos 23° y la uniformidad mínima frente a la máxima 0.92.

### Día 6 (9-12-2026):
Los puntajes de la matriz ahora salen de la simulación, en escala de 1 a 5. Con el contrato v1.0.1 quedaron: galvo 3.75, láseres fijos 3.52 y DOE 2.15.
Probé la sensibilidad: si paso 0.10 de peso de flexibilidad a visibilidad, los láseres fijos suben a 3.89 y el galvo baja a 3.36. El primer lugar depende de los pesos, y así lo dejé escrito en el capítulo.

---

## 5. Integración del módulo (2026-12-02)

- Se tomó como base la estructura de la parte de láseres fijos (archivos planos, uno por tarea) y se agregaron `doe.py`, `galvo.py`, `perspectiva.py`, `matriz.py`, `figuras.py` y `run.py`. La estructura de carpetas, el README, el CHANGELOG y los requisitos siguen el módulo base G04.
- Se unificaron los parámetros en `configs/params_G04.json` (secciones `common`, `fixed_lasers`, `doe` y `galvo`). Una prueba comprueba que los valores de `tolerances.py` y `plate.py` coinciden con el JSON.
- Objetivo común: la posición del taladro en el patrón (y = 0), como en `projection_result_sample.json`. La salida de Marco usaba el punto de la superficie; se regeneró con el objetivo común.
- Superficie común: el galvo usaba un plano provisional en y = 0, aunque la bitácora de Gabriel (día 3) eligió interpolar la superficie. Ahora usa `impact.intersect_surface`, igual que las otras dos. RMSE del galvo: de 2.04 mm (plano) a 7.35 mm (superficie).
- Refresco del galvo: se agregó el tiempo de salto (350 µs, Cambridge Technology). Con 22 taladros, f pasa de 45 Hz a 33.7 Hz. La fig03 muestra las dos curvas.
- DOE: la entrega de Marco no traía código. `doe.py` se reconstruyó del módulo base G04 con el modelo de su bitácora. Da 26.08 mm de RMSE y 25.56 mm de representación (Marco: 26.57 y 24.62 con objetivo en la superficie). La figura se rehízo con nombre válido: `G04_fig02_error_doe.png`.
- Perspectiva: a `optics_perspective.py` de David se le agregaron la normal local de la nube y `evaluate_result`, para aplicarlo a las tres salidas.
- Matriz: los puntajes ahora salen de la simulación, en escala de 1 a 5 (antes de 5 a 9, sin cálculo). Pesos de David sin cambios.
- Capítulo: se armó `capitulo_G04.md` con el texto de cada parte. Pasa el validador (título, 7 encabezados y 2107 palabras).
- Fuentes: se quitó la fuente 4 de David (Zhang et al., 2026), que estaba incompleta y trata de remoción de material, no de proyección. Se agregaron las fuentes del DOE y de los láseres fijos que usa `params_G04.json`.
- Abraham: la fecha del día 7 decía 3-12-2026, que es posterior a hoy; se corrigió a 2-12-2026.
- Verificación: `pytest -q` da 33 pruebas aprobadas; los tres JSON de `out/` y las cinco figuras pasan `validate_contract.py`.

## 6. Avance del 2026-12-03

- Presentación del avance con la versión 0.3.0. Repositorio en GitHub (Pamelo-io/G04-proyeccion-simultanea) y README con el resumen del proyecto y el estado de cada parte.

## 7. Cierre de la versión 1.0.0 (2026-12-09, días 11 a 15 del plan)

- Estructura del ZIP según la ficha: paquete `src/g04_simul/` con `python -m g04_simul run --arch ... --seed 42`, `pyproject.toml` y `pytest.ini` con `pythonpath = src`.
- DOE: el error de representación se mide en el plano del patrón (distancia de cada taladro al punto de su orden), como pide la ficha. Malla de prueba de 20 taladros alineada con la rejilla (`data/pattern_test_grid.json`): error de representación 0.000 mm. Con la malla de muestra: 24.66 mm (Marco tenía 24.62 mm).
- Figuras con la numeración de la ficha: fig01 esquema de las tres arquitecturas, fig02 error de representación del DOE, fig03 refresco, fig04 comparación de error; fig05 perspectiva y fig06 matriz. Seis figuras, el máximo permitido.
- Tabla informativa de seguridad láser (`docs/seguridad_laser.md` y capítulo): solo límites citados en fuentes; las demás clases remiten a la norma.
- Prueba de aceptación: dos corridas de la interfaz con la semilla 42 dan archivos idénticos en las tres arquitecturas.
- Modo de demostración para el día 15: `python -m g04_simul demo --pattern P.json` corre las tres arquitecturas con el mismo patrón y muestra la tabla comparativa.
- Código formateado con black (línea de 100). Despeje de pan y tilt de Abraham agregado como `docs/anexo_despeje_pan_tilt.tex`.
- Verificación: `pytest -q` con 37 pruebas aprobadas; `validate_contract.py zip G04_modulo_v1.0.0.zip`: APROBADO.

## 8. Versión 1.0.1 (2026-12-09)

- Gabriel pidió aplicar el contrato v1.0.1 y el feedback del docente a las tres arquitecturas.
- Objetivo de cada taladro: donde su eje de diseño corta la superficie (`target_definition = "surface_intersection"`). El error se separa en tangencial y normal, y cada salida trae `baseline_rmse_mm`.
- RMSE con semilla 42: láseres fijos 5.38 mm, DOE 25.27 mm y galvo 2.04 mm. Con 200 semillas la mediana es 6.27, 25.30 y 2.48 mm.
- `drillproj_common/` y `schemas/` del contrato v1.0.1 van en la raíz del módulo; lectura de PLY ASCII y binario.
- Verificación: 51 pruebas, 92 % de cobertura; `validate_contract.py` sobre salidas, figuras y ZIP: APROBADO.

## 9. Versión 1.0.2 (2026-12-09)

- Bitácoras de Marco, Gabriel y David con el mismo formato día por día que la de Abraham.
- `docs/uso_ia.md` con el porcentaje de uso de IA del grupo (60 %) y su justificación.
- ZIP con el nombre que pide la ficha: `G04_modulo_v1.0.2.zip`.
- Presentación: resultados con el RMSE de las tres arquitecturas, semilla de fabricación de los láseres fijos (2026), criterio de 0.25 nombrado, seguridad láser dentro de la matriz y figuras fig04 y fig06.
