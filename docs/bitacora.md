# Bitácora del módulo G04 (Proyección simultánea)

Esta bitácora tiene dos partes:

- **Parte A. Registro día por día**, ordenado según los 15 días del plan de la ficha G04.
- **Parte B. Detalle por integrante**, con el texto que entregó cada uno (secciones 1 a 7).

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
| s. f. | Marco | Lectura de la ficha y del paquete; instalación de dependencias | Sección 2, día 1 | Python 3.12.3 en lugar de 3.11 |

**Siguiente paso:** modelar los láseres fijos (A) y los ángulos de la rejilla (B), y preparar la incidencia (C).

### Día 2. Núcleo: placa y ángulos

| Fecha | Integrante | Hecho | Evidencia |
|---|---|---|---|
| 2026-11-25 | Gabriel | Ángulos ópticos por taladro; giro de espejo = óptico / 2; H001: −0.859° y 1.145°; rango ±8.87° mecánicos | `paso2_angulos.py` (entrega de Gabriel) |
| 2026-11-26 | David | Ecuaciones de incidencia, mancha d(z) = d0 + θ·z, alargamiento 1/cos α y uniformidad | Sección 4 |
| 2026-11-28 | Abraham | Placa de 4 × 6 con paso de 30 mm, centrada; se quitan dos esquinas opuestas → 22 puntos simétricos con y = 0 | `plate.py` |

**Siguiente paso:** pruebas de la placa y superficie de la roca.

### Día 3. Núcleo: pruebas de la placa y superficie

| Fecha | Integrante | Hecho | Evidencia |
|---|---|---|---|
| 2026-11-26 | Gabriel | Análisis del `.ply`: el punto más cercano da 31.9 mm de error medio; se elige la interpolación (1.86 mm de error de profundidad) | Sección 3, día 3 |
| 2026-11-29 | Abraham | Pruebas de simetría respecto al origen y de número de puntos: pasan | `tests/test_plate.py` |

**Siguiente paso:** apuntado de los láseres y disparo del galvo con error.

### Día 4. Núcleo: apuntado y disparo con error

| Fecha | Integrante | Hecho | Evidencia |
|---|---|---|---|
| 2026-11-27 | Gabriel | Error de espejo σ = 0.01°, semilla 42: MAE 1.88 mm sobre un plano; con σ = 0 el error es 0 | `paso3_disparo.py` (entrega de Gabriel) |
| 2026-11-28 | David | Módulo `optics_perspective.py`: incidencia, mancha, alargamiento y uniformidad | `perspectiva.py`, `tests/test_perspectiva.py` |
| 2026-11-30 | Abraham | `aiming.py`: dirección objetivo − origen; tilt = asin(d_z), pan = atan2(d_x, d_y); despeje en papel; H001 a mano: pan −1.72°, tilt 2.29° (igual que la muestra); prueba de ida y vuelta con 100 objetivos | `aiming.py`, `tests/test_aiming.py`, `docs/anexo_despeje_pan_tilt.tex` |

**Siguiente paso:** primera salida en el formato del contrato.

### Día 5. Entrega 1: salidas del contrato

| Fecha | Integrante | Hecho | Evidencia |
|---|---|---|---|
| 2026-11-30 | Gabriel | `galvo.py` con los argumentos de la interfaz y `params_G04.json`; `proj_sim_galvo.json` APROBADO; dos corridas idénticas | `galvo.py` |
| 2026-11-30 | David | Estructura de `matriz_decision.csv` con 6 criterios y pesos que suman 1; revisión de la norma IEC 60825-1 | `docs/matriz_decision.csv` |
| 2026-12-01 | Abraham | `impact.py`: corte con un plano y = constante y con la superficie (media de 8 vecinos, tolerancia 0.01 mm) | `impact.py`, `tests/test_impact.py` |
| s. f. | Marco | Órdenes de difracción 2D (α = m·s, β = n·s, s = λ/Λ) | Sección 2, días 5 a 7 |

**Entrega 1:** versión 0.1.0, las entregas individuales (ver CHANGELOG).

### Día 6. Tolerancias, pruebas y figura de refresco

| Fecha | Integrante | Hecho | Evidencia |
|---|---|---|---|
| 2026-12-01 | Gabriel | 5 pruebas del galvo y `pytest.ini`; fig03 de 1800 × 1000 px APROBADA | `tests/test_galvo.py`, `figures/G04_fig03_refresco_vs_n.png` |
| 2026-12-02 | Abraham | `tolerances.py`: 0.05° en pan y tilt, 0.5 mm de posición, generador de fabricación con semilla 2026; prueba de reproducibilidad | `tolerances.py`, `tests/test_tolerances.py` |
| s. f. | Marco | Ajuste de la rejilla fija a la malla (giro, escala y orientación) con semilla 42 | Sección 2 |

### Día 7. Salidas completas, fuentes y borradores

| Fecha | Integrante | Hecho | Evidencia |
|---|---|---|---|
| 2026-12-02 | Abraham | `output.py`: láser i → taladro i, errores de fabricación e impacto sobre el `.ply`; `proj_sim_fixed.json` APROBADO (RMSE 9.05 mm); 11 pruebas | `output.py`, `out/proj_sim_fixed.json` |
| 2026-12-02 | Gabriel | 5 fuentes verificadas en el original; con t_dwell = 1 ms, f = 45 Hz | `docs/fuentes.md` |
| 2026-12-02 | David | Borrador del capítulo y de `fuentes.md`; plan de las figuras | Sección 4 |
| s. f. | Marco | `proj_sim_doe.json` con M = 12: RMSE de representación 24.6 mm y RMSE 3D 26.6 mm; APROBADO | Sección 2 |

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
| 2026-12-10 | Grupo | Demostración de las tres arquitecturas con el mismo patrón y comparación en vivo | Pendiente: se registra después de la exposición |

**Pendientes de cada integrante:** Marco, fechas de sus días y fila de uso de IA; Gabriel, horas, página de Hecht y nota al pie del datasheet; David, fila de uso de IA.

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
**Responsable:** Marco Antonio Miranda Luna (rol B: DOE y error de representación)
**Horas de trabajo:** 5 horas

---

### Día 1. Preparación

  - Lectura de la ficha G04 y del paquete de contrato (esquemas, `frames.py`, `validate_contract.py`).
  - Instalación de dependencias (numpy, scipy, matplotlib, jsonschema, pytest, black).
- **Bloqueos:** la ficha pide Python 3.11 y el entorno usa 3.12.3. Pendiente confirmar la compatibilidad.

---

### Días 5 a 7. Modelo DOE

  - Implementación de las órdenes de difracción 2D de la rejilla ($s = \lambda/\Lambda$, con $\alpha = m\,s$ y $\beta = n\,s$).
  - Ajuste de la rejilla fija a la malla (orientación, giro y escala) con semilla 42.
  - Cálculo del error de representación por taladro y del error 3D con la pose del dispositivo.
  - Generación de `out/proj_sim_doe.json` con el caso nominal (M = 12).
- **Resultados (muestra sintética, M = 12):** RMSE de representación 24.6 mm; RMSE 3D 26.6 mm.
- **Evidencia:** `validate_contract.py file out/proj_sim_doe.json` aprobado. El error 3D recalculado coincide con el del archivo.
- **Pendiente para el día 8:**
  - Alinear el CSV con el JSON (en el caso nominal difieren en el cuarto decimal del RMSE).
  - Definir si el periodo (17.7 µm) es fijo o ajustado, y citar la fuente si es fijo.
  - Aclarar cómo se aplica el factor de zoom (0.9465) en el mapeo de órdenes y en el ángulo del primer orden.
  - Incluir el código de esta versión en el ZIP.

> Pendiente de Marco: registrar los días 2 a 4.

---

## 3. Gabriel (galvo)
Aporte de la arquitectura galvo a `docs/bitacora.md` del grupo, ordenado según los días del plan (ficha G04 y calendario A3). Las etapas de los días 1 a 7 del plan se ejecutaron en una sesión de trabajo intensiva el 2026-12-02; por eso todas las filas llevan esa fecha. La evidencia son los archivos del paquete (todavía no hay repositorio git).

### Registro

| Fecha | Día del plan | Hecho (con evidencia: archivo) | Bloqueos | Siguiente paso | Horas |
|---|---|---|---|---|---|
| 2026-11-24 | 1. Lectura, instalación y fuentes | Lectura de la ficha G04 y del manual; reparto de roles (galvo: Gabriel). Instalación de numpy, jsonschema, pytest y scipy; `pytest tests/test_frames.py` 6/6 pasan. Estudio de marcos F y D, del rayo como origen + dirección y del error por imprecisión angular. | Paquete con carpeta doble; VS Code abierto en `Downloads` (`ModuleNotFoundError: drillproj_common`) | Calcular los ángulos de los espejos | [completar] |
| 2026-11-25 | 2. Núcleo: geometría | `paso2_angulos.py`: ángulos ópticos por taladro y giro de espejo = óptico / 2. H001: espejo X = −0,859°, Y = +1,145°, igual al cálculo manual. Rango necesario: ±8,35° (X) y ±8,87° (Y) mecánicos. | Ninguno | Analizar cómo choca el rayo con la roca irregular | [completar] |
| 2026-11-26 | 3. Núcleo: superficie de la roca | Análisis del `.ply` (3000 puntos, relieve −18 a +18 mm). Punto más cercano: error medio 31,9 mm, máx. 102 mm (5000 rayos). Interpolación: error de profundidad medio 1,86 mm → 0,1 a 1 mm lateral. Se elige interpolación como método común. | Ruido de 2 mm de la muestra (`face_meta_sample.json`) | Roca plana provisional en `donde_choca()` | [completar] |
| 2026-11-27 | 4. Núcleo: disparo con error | `paso3_disparo.py`: σ = 0,01° (supuesto), semilla 42, error duplicado en el haz. MAE 1,88 mm; RMSE 2,04 mm; máx. 4,10 mm; p95 3,75 mm. Control: σ = 0 → 0,00 mm. | Ninguno | Llevar la salida al formato del contrato | [completar] |
| 2026-11-30 | 5. Entrega 1: salida del contrato | `galvo.py` con los argumentos de la interfaz; `configs/params_G04.json` con supuestos etiquetados y `quasi_simultaneous: true`; `out/proj_sim_galvo.json` → `validate_contract.py file`: APROBADO. Dos corridas con semilla 42: idénticas (mismo hash SHA-256). | `--face` aún no se usa (roca plana) | Pruebas automáticas y figura de refresco | [completar] |
| 2026-12-01 | 6. Pruebas y figura | `tests/test_galvo.py`: 5 pruebas; `pytest.ini`; 11/11 pasan. fig03: `figures/G04_fig03_refresco_vs_n.png`, 1800 × 1000 px → `validate_contract.py figure`: APROBADO. | La primera versión de la fig03 no cumplía nombre ni tamaño | Buscar y verificar fuentes | [completar] |
| 2026-12-02 | 7. Fuentes y verificación | Fuentes buscadas (Perplexity) y verificadas en los originales; corregidos autor, año, ubicación y modelos mal atribuidos. `docs/fuentes.md` con 5 fuentes. fig03 con umbrales 50–90 Hz y 500–1000 Hz: con t_dwell = 1 ms, f = 45 Hz y máx. 11 taladros sin parpadeo. Consulta al docente: bitácora en el ZIP; avance el 3/12 y exposición el 10/12. | Pendientes: página de Hecht; nota al pie ¹ del datasheet | Borrador del capítulo; entrega del avance | [completar] |

### Narración del trabajo

#### Día 1. Comprender el problema antes de programar
Se leyó la ficha G04 y se repartieron los roles; el galvo quedó a cargo de Gabriel. Antes de escribir código se aclaró qué significa simular: no es una animación ni una página web, sino calcular con geometría dónde cae cada rayo y cuánto se desvía. Un rayo se representa con un origen (la posición del dispositivo, matriz `T_F_D`) y una dirección (ángulos pan y tilt). Se instalaron las dependencias y se comprobó el paquete con sus pruebas (6/6). Hubo problemas de rutas: el paquete viene dentro de una carpeta doble y VS Code estaba abierto en `Downloads`. Se resolvió abriendo la carpeta interna del paquete.

#### Día 2. Ángulos de los espejos
Para cada taladro se lleva el punto objetivo al marco del dispositivo (`invert_T` y `apply_T`) y se obtienen los ángulos ópticos con `pan_tilt_from_direction`. Por la ley de reflexión, el espejo gira la mitad del ángulo óptico. Se verificó a mano H001: el dispositivo está a 5000 mm del frente y tan(1,718°) × 5000 ≈ 150 mm, que es la coordenada x del taladro. El giro máximo de los espejos para los 22 taladros es ±8,87° mecánicos. Este valor queda como requisito para elegir un galvo comercial.

#### Día 3. Cómo choca el rayo con una roca irregular
El frente está dado como una nube de 3000 puntos sueltos, separados unos 64 mm en promedio. Se compararon dos formas de hallar el punto de impacto:
1. Tomar el punto medido más cercano: cambia la posición del impacto. Midiendo 5000 rayos al azar, el error promedio es 31,9 mm y el máximo 102 mm. Es mucho mayor que el error del galvo, así que taparía lo que se quiere medir.
2. Interpolar la superficie entre los puntos y avanzar por el rayo hasta cruzarla: el impacto queda sobre el rayo y solo se estima la profundidad. Quitando cada punto y estimándolo con sus vecinos, el error de profundidad es 1,86 mm en promedio, que se traduce en 0,1 a 1 mm de corrimiento lateral.

Se eligió la interpolación como función común para las tres arquitecturas. Mientras se implementa, el código usa provisionalmente una roca plana en y = 0.

#### Día 4. Disparo con error
A cada espejo se le suma un error aleatorio normal (σ = 0,01°, supuesto) con semilla fija 42. El error se duplica en el haz. Se dispara el rayo real, se intersecta con la roca y se mide la distancia al taladro. Resultado: MAE 1,88 mm; coincide con la estimación manual (5000 mm × 0,02° ≈ 1,75 mm por eje). Como control, con σ = 0 todos los errores son 0,00 mm. Se esperaba más error en los bordes, pero con roca plana el aumento es apenas de 5 a 10 % y la dispersión aleatoria lo tapa. El efecto fuerte de los bordes aparecerá con el relieve.

#### Día 5. Salida en el formato del contrato
El simulador se reorganizó en `galvo.py`: lee los parámetros de `configs/params_G04.json` en vez de tenerlos escritos en el código, acepta los mismos argumentos que la interfaz obligatoria y escribe `out/proj_sim_galvo.json` con `architecture: "simultaneous"`. Para cada taladro guarda objetivo, impacto, error, ángulos y tiempo de llegada (`time_s = i × t_dwell`). El archivo pasa el validador. Dos corridas con la misma semilla producen archivos idénticos, que es uno de los criterios de aceptación.

#### Día 6. Pruebas automáticas y figura de refresco
Se escribieron cinco pruebas que comprueban la regla del espejo contra el cálculo manual, el caso sin error, la repetibilidad, el esquema del contrato y el orden temporal de visita. Se agregó `pytest.ini` para que las pruebas funcionen sin variables de entorno. La fig03 muestra f = 1/(N · t_dwell) para 0,5, 1 y 2 ms. Al pasarla por el validador se detectó que el contrato exige la carpeta `figures/`, el nombre `G04_figNN_descripcion.png` y un tamaño exacto de 1800 × 1000 px, y se corrigió.

#### Día 7. Fuentes verificadas y conclusión de visibilidad
Se buscaron fuentes con Perplexity y cada una se verificó en el original. Se corrigieron errores de la herramienta: un autor mal atribuido, un año equivocado, una ubicación inexistente ("Nota 3") y modelos mezclados en la tabla del datasheet. Con los umbrales verificados se completó la fig03. Con 22 taladros y t_dwell = 1 ms, el galvo refresca a 45 Hz, por debajo del umbral de parpadeo con luz uniforme (50–90 Hz; Mańkowska et al., 2021) y muy por debajo de la zona de phantom array (500–1000 Hz; Miller et al., 2023). Como máximo puede mostrar 11 taladros sin parpadeo con 1 ms por punto. En seguridad, el white paper de Schulmeister (2025) indica que un escáner puede clasificarse como haz estacionario, lo que cubre el caso de falla del barrido (espejo trabado). Ambos resultados se entregan a la matriz de decisión.

> Pendiente de Gabriel: completar las horas de la tabla.

---

## 4. David (perspectiva, uniformidad y matriz)
### 2026-11-25 — Rol C (David)
- **Actividades realizadas:** Se revisó la ficha técnica del módulo G04 y los lineamientos generales del proyecto de simulación, identificando el alcance de la proyección simultánea y casi simultánea (`fixed_lasers`, `doe` y `galvo`), las unidades en milímetros y grados, y las responsabilidades asignadas a cada rol.
- **Estado:** Lectura inicial y planificación del trabajo completadas.

### 2026-11-26 — Rol C (David)
- **Actividades realizadas:** Se definieron las ecuaciones y criterios físicos del módulo de perspectiva y superficie para el cálculo del ángulo de incidencia respecto a la normal local, el diámetro de mancha $d(z) = d_0 + \theta \cdot z$ (en mm), el alargamiento por inclinación $1/\cos\alpha$ y la uniformidad de intensidad asociada al coseno de incidencia y a la divergencia.
- **Estado:** Formulación matemática del Rol C establecida.

### 2026-11-28 — Rol C (David)
- **Actividades realizadas:** Se redactó el módulo base en Python (`optics_perspective.py`) con tipado estático, identificadores en inglés, comentarios en español y funciones limpias para evaluar incidencia, tamaño de mancha, elongación y uniformidad, respetando el uso de `drillproj_common/frames.py` sin reescribirlo.
- **Estado:** Código base del Rol C redactado.

### 2026-11-30 — Rol C (David)
- **Actividades realizadas:** Se estructuró `docs/matriz_decision.csv` con las columnas requeridas y los seis criterios obligatorios (exactitud, flexibilidad, complejidad, tiempo, visibilidad y seguridad láser) con pesos normalizados a 1.0, junto con la revisión normativa de la norma IEC 60825-1 sin asumir valores sin fuente.
- **Estado:** Matriz de decisión y base normativa preparadas.

### 2026-12-02 — Rol C (David)
- **Actividades realizadas:** Se consolidó el borrador de `docs/capitulo_G04.md` (secciones 1 a 7), se organizó `docs/fuentes.md` en formato APA 7 con fecha de consulta y se preparó la generación de las figuras `G04_fig01` y `G04_fig04` en resolución de $1800\times 1000\text{ px}$ con paleta Okabe-Ito.
- **Pendientes:** Completar los puntajes finales en `docs/matriz_decision.csv` a partir de las salidas de `fixed_lasers`, `doe` y `galvo`, integrar las secciones y fuentes del resto del equipo, y ejecutar `validate_contract.py` y `pytest -q`.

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
- Siguen pendientes de cada integrante (no se completan por ellos): Marco, días 2 a 4 y su fila de uso de IA; Gabriel, horas, página de Hecht y nota al pie del datasheet; David, su fila de uso de IA.
