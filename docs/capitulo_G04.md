# Capítulo 4. Proyección simultánea de la malla de perforación

## 1. Objetivo y alcance

Este capítulo describe el módulo G04, que simula tres arquitecturas ópticas para proyectar a la vez, o casi a la vez, los taladros de una malla de perforación sobre un frente de roca irregular: láseres fijos, un elemento óptico difractivo (DOE) y un par de espejos galvanométricos (galvo). El trabajo es solo de software: no se construye ni se mide hardware. Las entradas son las muestras sintéticas del paquete de contrato: el patrón de 22 taladros, la nube de 3000 puntos del frente y la pose del dispositivo. La salida de cada arquitectura es un archivo `projection_result` 1.0 con el punto proyectado, el error 3D de cada taladro y el resumen MAE, RMSE, máximo y percentil 95.

El objetivo es comparar las tres arquitecturas con las mismas reglas: el mismo objetivo para cada taladro, la misma función de impacto con la superficie y una matriz de decisión cuyos puntajes salen de la simulación. Las longitudes están en milímetros y los ángulos en grados. El reparto del trabajo fue: Abraham, láseres fijos; Marco, DOE; Gabriel, galvo; David, perspectiva, uniformidad, matriz de decisión e integración.

## 2. Fundamentos y supuestos

Los puntos se expresan en el marco F del frente (origen en el centro de la base, X a la derecha, Y hacia la roca, Z hacia arriba) o en el marco D del dispositivo (origen en el cruce de los ejes pan y tilt). La matriz T_F_D pasa puntos de D a F. En la pose de muestra el origen de D está en (0, −5000, 1500) mm y la rotación es la identidad. La dirección de un haz sigue la convención del contrato, d = (sin(pan)·cos(tilt), cos(pan)·cos(tilt), sin(tilt)), y el paso inverso es tilt = arcsin(d_z) y pan = atan2(d_x, d_y).

**Láseres fijos.** Cada taladro tiene un láser propio, con pan y tilt fijados en el montaje. Todos los haces se encienden a la vez.

**DOE.** Un DOE divide un haz en una rejilla 2D de órdenes de difracción. Con incidencia normal, la ecuación de la rejilla d(sin θm − sin θi) = mλ da los cosenos directores α = m·λ/Λ y β = n·λ/Λ para el orden (m, n). La rejilla es fija de fábrica, por lo que solo puede ajustarse con giro, escala y apuntamiento.

**Galvo.** Dos espejos desvían un único haz. Si un espejo gira θ, el haz gira 2θ (Hecht, 2017): el giro mecánico es la mitad del ángulo óptico y el error del espejo se duplica en el haz. El haz visita los N taladros uno tras otro y la malla se redibuja con frecuencia f = 1/(N·(t_dwell + t_salto)). Se percibe simultánea solo si f supera el umbral de parpadeo de 50 a 90 Hz (Mańkowska et al., 2021).

**Perspectiva.** El diámetro de la mancha crece con la distancia, d(z) = d0 + θ·z (Saleh y Teich, 2019), y sobre una superficie inclinada un ángulo α respecto a la normal local se alarga en 1/cos α.

Supuestos comunes y por arquitectura (valores y fuentes en `configs/params_G04.json`):

- S1. El objetivo de cada taladro es su posición en el patrón (y = 0), igual que en la muestra de resultado del contrato. El relieve del frente, de ±15 mm, produce error aunque el haz no tenga error.
- S2. El impacto se calcula con la misma función para las tres arquitecturas: profundidad media de los 8 vecinos más cercanos de la nube, iterada hasta 0.01 mm.
- S3. No se incluye el error de la pose del dispositivo.
- S4. Láseres fijos: error de montaje de 0.05° por eje (`mount_tilt_error_deg` del contrato) y de posición de 0.5 mm por eje (supuesto propio), con semilla fija de fabricación 2026.
- S5. DOE: λ = 532 nm, periodo de 17.7 µm, órdenes −12 a 12 por eje (625), eficiencia de 73 % (Edmund Optics, s. f.-b), error de 0.03 mrad por orden (HOLO/OR, 2025) y apuntamiento y giro de 0.05°.
- S6. Galvo: error de 0.01° por espejo (supuesto), t_dwell = 1 ms y t_salto = 350 µs, la respuesta a salto pequeño más lenta del datasheet (Cambridge Technology, s. f.).
- S7. Divergencia de 1 mrad y diámetro inicial de 2 mm para las tres arquitecturas.

![Figura 1. Esquema de perfil de las tres arquitecturas frente a un frente con relieve. Fuente: elaboración propia.](../figures/G04_fig01_esquema_arquitecturas.png)

## 3. Diseño e implementación

El paquete `g04_simul` (carpeta `src/`) tiene un archivo por tarea, con la estructura de la parte de láseres fijos: `plate.py`, `aiming.py`, `impact.py`, `tolerances.py` y `output.py`. A esa base se agregaron `doe.py`, `galvo.py`, `perspectiva.py`, `matriz.py`, `figuras.py` y `run.py`, que es la interfaz común. Las funciones de marcos se toman de `frames.py` del contrato sin modificarlo.

**Láseres fijos.** La placa tiene 4 filas y 6 columnas con paso de 30 mm, centradas en el origen. Para dejar 22 posiciones se retiraron dos esquinas opuestas, de modo que la placa sigue simétrica respecto al centro. Para cada láser se calcula la dirección normalizada desde su posición en la placa hasta el taladro asignado, en el marco D, y de esa dirección se obtienen pan y tilt. El láser i apunta al taladro i. Los errores de fabricación salen de un generador aleatorio separado del resto del programa y se suman a pan, tilt y posición antes de calcular el impacto.

**Impacto.** El rayo se corta primero con un plano y = constante, con t = (y − o_y)/d_y. Después se toma la profundidad media de los 8 puntos de la nube más cercanos en (x, z) y se vuelve a cortar el rayo con el plano a esa profundidad, hasta que el cambio es menor que 0.01 mm. Promediar 8 puntos suaviza el ruido de 2 mm de la nube.

**DOE.** `doe.py` calcula las direcciones de los 625 órdenes y ajusta la rejilla a la malla con cuatro grados de libertad: giro del DOE, escala de un zoom afocal que multiplica tan θ y apuntamiento en pan y tilt. El ajuste combina una búsqueda gruesa, en la que los órdenes son enteros en unidades de λ/Λ, con un refinamiento de Nelder-Mead que minimiza la suma de cuadrados de la distancia angular de cada taladro a su orden más cercano. El error de representación es la distancia, en el plano del patrón y sin tolerancias, entre cada taladro y el punto del orden asignado. Para cuantificarlo se usa además una malla de prueba de 20 taladros colocados exactamente sobre órdenes de la rejilla. Con tolerancias se suma el apuntamiento y el giro del proyector, que cambian con la semilla de cada corrida, y un error por orden que es fijo para un DOE ya fabricado.

**Galvo.** `galvo.py` obtiene los ángulos ópticos de cada taladro en el marco D, calcula el giro de los espejos como su mitad, suma el error de cada espejo, duplica el ángulo resultante, corta el haz con la superficie y mide la distancia al objetivo. El tiempo de llegada es i·(t_dwell + t_salto). En la entrega individual el haz se cortaba con un plano provisional en y = 0; en la integración se cambió por la función común de impacto, que era el método acordado.

**Perspectiva y matriz.** `perspectiva.py` estima la normal local con un plano de mínimos cuadrados de los 8 vecinos y calcula para cada punto el ángulo de incidencia, el diámetro de la mancha, su alargamiento y un índice de uniformidad igual a cos α por un factor de divergencia. `matriz.py` lee las tres salidas y calcula cada puntaje de 1 a 5 con una regla anclada a un valor físico: el radio del taladro para la exactitud, 90 Hz para el tiempo y 1 mW, el límite de Clase 2 (Schulmeister, 2017), para la visibilidad y la seguridad.

## 4. Verificación y resultados

Se ejecutan 37 pruebas con `pytest`. Las de láseres fijos cubren la geometría de la placa, la ida y vuelta entre dirección y ángulos con 100 objetivos aleatorios, el impacto en plano y en superficie, la lectura del PLY y la reproducibilidad con la misma semilla. Las del DOE verifican la ecuación de la rejilla, los órdenes evanescentes, la reproducibilidad, la malla de prueba y que sin tolerancias, sobre un frente plano, el error 3D coincide con el de representación. Las del galvo verifican el giro de espejo de H001 contra el cálculo manual (−0.859° y 1.145°), el impacto exacto sin error sobre un plano, la repetibilidad, el orden temporal y el tiempo de salto. Las de integración comprueban que los tres archivos cumplen el esquema, que usan el mismo objetivo, que los parámetros del JSON coinciden con los del código y que dos corridas de la interfaz con la misma semilla dan archivos idénticos. Los archivos de `out/` y las seis figuras pasan el validador del contrato.

| Arquitectura | MAE (mm) | RMSE (mm) | Máximo (mm) | P95 (mm) |
|---|---|---|---|---|
| Láseres fijos | 8.29 | 9.05 | 15.95 | 14.50 |
| DOE | 24.38 | 26.08 | 40.89 | 40.20 |
| Galvo | 6.33 | 7.35 | 14.45 | 13.94 |

Sin tolerancias, los láseres fijos dan un RMSE de 7.18 mm y el galvo de 7.18 mm. Ese error común viene de S1: el objetivo está en y = 0 y la superficie tiene relieve, de modo que el haz, que llega con pan de hasta 17.5° y tilt de hasta 17.9°, cae desplazado. Las tolerancias suman cerca de 2 mm en los láseres fijos y unos 0.2 mm en el galvo.

En el DOE domina el error de representación: 24.66 mm de RMSE con 625 órdenes, frente a 26.08 mm con tolerancias. Con la malla de prueba alineada, el ajuste recupera la rejilla y el error de representación es 0.000 mm. El barrido del número de órdenes muestra que el error no baja de forma monótona: 47.8 mm con M = 10, 25.6 mm con M = 12, 37.2 mm con M = 15 y 22.4 mm con M = 20. Una rejilla fija no reproduce una malla arbitraria; solo coincide cuando los taladros caen sobre órdenes de la rejilla, como en la malla de prueba.

![Figura 2. Error de representación y error 3D del DOE por taladro, y RMSE en función del número de órdenes por eje. Fuente: elaboración propia.](../figures/G04_fig02_error_doe.png)

Con 22 taladros, t_dwell = 1 ms y t_salto = 350 µs, el galvo redibuja la malla a 33.7 Hz, por debajo del umbral de parpadeo. Sin el tiempo de salto la cifra era 45 Hz.

![Figura 3. Frecuencia de refresco del galvo contra el número de puntos, con umbrales de parpadeo. Fuente: elaboración propia; umbrales de Mańkowska et al. (2021) y Miller et al. (2023).](../figures/G04_fig03_refresco_vs_n.png)

![Figura 4. Error 3D por taladro de las tres arquitecturas. Fuente: elaboración propia con `out/proj_sim_*.json`.](../figures/G04_fig04_comparacion_error.png)

La incidencia máxima es de unos 23° en las tres arquitecturas, la mancha media mide 7.17 mm y la mayor alcanza 8.02 mm por el alargamiento. La uniformidad mín/máx del índice es 0.92 en los tres casos, porque todas proyectan desde casi el mismo punto.

![Figura 5. Mancha alargada e índice de uniformidad contra el ángulo de incidencia. Fuente: elaboración propia.](../figures/G04_fig05_perspectiva.png)

| Criterio | Peso | Fijos | DOE | Galvo |
|---|---|---|---|---|
| Exactitud | 0.25 | 3.39 | 1.00 | 3.69 |
| Flexibilidad | 0.15 | 1.00 | 1.00 | 5.00 |
| Complejidad | 0.15 | 1.00 | 4.64 | 3.64 |
| Tiempo | 0.15 | 5.00 | 5.00 | 2.50 |
| Visibilidad | 0.15 | 4.67 | 1.02 | 1.12 |
| Seguridad láser | 0.15 | 5.00 | 1.00 | 5.00 |
| Total | 1.00 | 3.35 | 2.15 | 3.51 |

![Figura 6. Puntajes de la matriz de decisión. Fuente: elaboración propia con `docs/matriz_decision.csv`.](../figures/G04_fig06_matriz_decision.png)

| Clase (IEC 60825-1) | Límite CW visible | Fuente | Arquitectura |
|---|---|---|---|
| 2 | 1 mW | Schulmeister (2017) | Láseres fijos (por haz) y galvo |
| 3R | 5 mW | Schulmeister (2017) | Entrada del DOE (orden cero ante falla) |
| 1, 3B y 4 | ver norma | IEC 60825-1:2014 | — |

El galvo obtiene el mayor total por exactitud, flexibilidad y seguridad, pero pierde en tiempo y visibilidad: su punto está encendido 1/29.7 del tiempo y parpadea. Los láseres fijos son simultáneos y brillantes, pero cada malla nueva obliga a reorientar 22 láseres. El DOE queda último porque su rejilla fija no representa la malla de muestra y reparte 3.65 mW entre 625 órdenes. La diferencia entre galvo y láseres fijos es de 0.16 puntos. Si se pasan 0.10 del peso de flexibilidad a visibilidad, los láseres fijos suben a 3.72 y el galvo baja a 3.12, así que la decisión depende de si se prioriza la flexibilidad o la visibilidad.

## 5. Limitaciones e incertidumbre

- No se incluye el error de la pose del dispositivo (5 mm y 0.05° por eje en la muestra), que afectaría por igual a las tres arquitecturas.
- El objetivo en y = 0 mezcla el error de la arquitectura con el corrimiento por relieve. Apuntar al punto 3D de la superficie eliminaría ese término común.
- El método de impacto es aproximado, porque usa la media de vecinos y no una malla. La normal local es sensible al ruido de 2 mm de la nube, lo que eleva el ángulo de incidencia estimado.
- La asignación de láseres a taladros es por orden y no se optimizó.
- Los errores de los espejos del galvo, el tiempo de permanencia, la potencia de entrada del DOE y el error de posición de los láseres son supuestos. El error del galvo escala con σ, y no se modela la separación entre sus dos espejos.
- Cada configuración se corrió con una sola semilla. No hay Monte Carlo, por lo que no se separa todavía el sesgo de fabricación de la repetibilidad de instalación.
- Las reglas de la matriz son una decisión del grupo. Los pesos y los anclajes pueden cambiar el orden entre galvo y láseres fijos.
- Si un espejo del galvo se detiene, el haz queda fijo; por eso se clasifica el escáner como haz estacionario (Schulmeister, 2025).

## 6. Interfaz de integración

- `python -m g04_simul run --arch fixed_lasers|doe|galvo --pattern P.json --face F.ply --pose POSE.json --out OUT.json --seed 42` corre una arquitectura.
- `python -m g04_simul all` genera los archivos de `out/`, la malla de prueba, la matriz `docs/matriz_decision.csv` y las seis figuras.
- `python -m g04_simul demo --pattern P.json` corre las tres arquitecturas con el mismo patrón y muestra la tabla comparativa.
- `pytest -q` ejecuta las 37 pruebas.
- Cada salida se valida con `python tools/validate_contract.py file out/proj_sim_fixed.json` desde el paquete del contrato.

Las tres salidas usan `architecture: "simultaneous"` y `params_ref: "configs/params_G04.json"`; el galvo declara `quasi_simultaneous: true` en ese archivo. Los láseres fijos usan siempre la semilla de fabricación 2026, porque no tienen error de instalación.

## 7. Referencias

Cambridge Technology. (s. f.). *62xxH series galvanometer scanners* [Datasheet]. Recuperado el 2 de diciembre de 2026, de https://camtechfiles.s3-us-west-2.amazonaws.com/s3fs-public/Datasheet%20-%20Galvos-62xxH%20Series-DS00003_R1_v4_1_1.pdf

Edmund Optics. (s. f.-b). *532nm, 25.4mm dia., 9x9 spot matrix, diffractive beamsplitter* [Ficha de producto]. Recuperado el 2 de diciembre de 2026, de https://www.edmundoptics.com/p/532nm-254mm-dia-9x9-spot-matrix-diffractive-beamsplitter/42912/

Hecht, E. (2017). *Optics* (5th ed., Global ed.). Pearson. ISBN 978-1-292-09693-4.

HOLO/OR. (2025). *Beam splitting / multispot: Diffractive optics* [Hoja de datos]. Laser Components. Recuperado el 2 de diciembre de 2026, de https://www.lasercomponents.com/fileadmin/user_upload/home/Datasheets/holo-or/diffractive-beam-splitters.pdf

International Electrotechnical Commission. (2014). *Safety of laser products – Part 1: Equipment classification and requirements* (IEC 60825-1:2014). Recuperado el 2 de diciembre de 2026, de https://webstore.iec.ch/publication/3587

Mańkowska, N. D., Marcinkowska, A. B., Waśkow, M., Sharma, R. I., Kot, J., & Winklewski, P. J. (2021). Critical flicker fusion frequency: A narrative review. *Medicina, 57*(10), 1096. https://doi.org/10.3390/medicina57101096

Miller, N. J., Rodriguez-Feo Bermudez, E., Irvin, L., & Tan, J. (2023). Phantom array and stroboscopic effect visibility under combinations of TLM parameters. *Lighting Research & Technology*. https://doi.org/10.1177/14771535231169904

Saleh, B. E. A., & Teich, M. C. (2019). *Fundamentals of photonics* (3.ª ed.). Wiley. Recuperado el 2 de diciembre de 2026, de https://www.wiley.com/en-us/shop/general-physics/fundamentals-of-photonics-2-volume-set-3rd-edition-p-9781119506874

Schulmeister, K. (2017). *The new edition of the international laser product safety standard IEC 60825-1* [Informe técnico]. Seibersdorf Labor GmbH. Recuperado el 2 de diciembre de 2026, de https://www.seibersdorf-laboratories.at/fileadmin/user_upload/docs/le/las/publ/whitepaper_iec-60825-1_v1d.pdf

Schulmeister, K. (2025). *Extended source AEL analysis of scanned laser emission for IEC 60825-1* (Edition 2) [White paper]. Seibersdorf Labor GmbH. Recuperado el 2 de diciembre de 2026, de https://www.seibersdorf-laboratories.at/fileadmin/user_upload/docs/le/las/publ/whitepaper_scanned-laser-emission.pdf
