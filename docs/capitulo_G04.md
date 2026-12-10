# Capítulo 4. Proyección simultánea de la malla de perforación

## 1. Objetivo y alcance

Este capítulo describe el módulo G04, que simula tres arquitecturas ópticas para proyectar a la vez, o casi a la vez, los taladros de una malla de perforación sobre un frente de roca irregular: láseres fijos, un elemento óptico difractivo (DOE) y un par de espejos galvanométricos (galvo). El trabajo es solo de software: no se construye ni se mide hardware. Las entradas son las muestras sintéticas del paquete de contrato: el patrón de 22 taladros, la nube de 3000 puntos del frente y la pose del dispositivo. La salida de cada arquitectura es un archivo `projection_result` 1.0 con el punto proyectado, el error 3D de cada taladro y el resumen MAE, RMSE, máximo y percentil 95.

Se comparan con las mismas reglas: el mismo objetivo, la misma superficie y una matriz de decisión con puntajes calculados. Las longitudes están en milímetros y los ángulos en grados. Reparto: Abraham, láseres fijos; Marco, DOE; Gabriel, galvo; David, perspectiva, uniformidad, matriz e integración.

## 2. Fundamentos y supuestos

Los puntos se expresan en el marco F del frente (origen en el centro de la base, X a la derecha, Y hacia la roca, Z hacia arriba) o en el marco D del dispositivo (origen en el cruce de los ejes pan y tilt). La matriz T_F_D pasa puntos de D a F. En la pose de muestra el origen de D está en (0, −5000, 1500) mm y la rotación es la identidad. La dirección de un haz sigue la convención del contrato, d = (sin(pan)·cos(tilt), cos(pan)·cos(tilt), sin(tilt)), y el paso inverso es tilt = arcsin(d_z) y pan = atan2(d_x, d_y).

**Láseres fijos.** Cada taladro tiene un láser propio, con pan y tilt fijados en el montaje. Todos los haces se encienden a la vez.

**DOE.** Un DOE divide un haz en una rejilla 2D de órdenes de difracción. Con incidencia normal, la ecuación de la rejilla d(sin θm − sin θi) = mλ da los cosenos directores α = m·λ/Λ y β = n·λ/Λ para el orden (m, n). La rejilla es fija de fábrica, por lo que solo puede ajustarse con giro, escala y apuntamiento.

**Galvo.** Dos espejos desvían un único haz. Si un espejo gira θ, el haz gira 2θ (Hecht, 2017): el giro mecánico es la mitad del ángulo óptico y el error del espejo se duplica en el haz. El haz visita los N taladros uno tras otro y la malla se redibuja con frecuencia f = 1/(N·(t_dwell + t_salto)). Se percibe simultánea solo si f supera el umbral de parpadeo de 50 a 90 Hz (Mańkowska et al., 2021).

**Perspectiva.** El diámetro de la mancha crece con la distancia, d(z) = d0 + θ·z (Saleh y Teich, 2019), y sobre una superficie inclinada un ángulo α respecto a la normal local se alarga en 1/cos α.

Supuestos comunes y por arquitectura (valores y fuentes en `configs/params_G04.json`):

- S1. El objetivo de cada taladro es el punto donde su eje de diseño corta la superficie del frente (contrato v1.0.1), de modo que el relieve no cuenta como error.
- S2. La superficie es la del contrato, igual para las tres arquitecturas: un plano local por mínimos cuadrados de los 30 vecinos más cercanos de la nube.
- S3. No se incluye el error de la pose del dispositivo.
- S4. Láseres fijos: error de montaje de 0.05° por eje (`mount_tilt_error_deg` del contrato) y de posición de 0.5 mm por eje (supuesto propio), con semilla fija de fabricación 2026.
- S5. DOE: λ = 532 nm, periodo de 17.7 µm, órdenes −12 a 12 por eje (625), eficiencia de 73 % (Edmund Optics, s. f.-b), error de 0.03 mrad por orden (HOLO/OR, 2025) y apuntamiento y giro de 0.05°.
- S6. Galvo: error de 0.01° por espejo (supuesto), t_dwell = 1 ms y t_salto = 350 µs, la respuesta a salto pequeño más lenta del datasheet, medida para un paso de 0.1° (Cambridge Technology, 2019).
- S7. Divergencia de 1 mrad y diámetro inicial de 2 mm para las tres arquitecturas.

![Figura 1. Esquema de perfil de las tres arquitecturas frente a un frente con relieve. Fuente: elaboración propia.](../figures/G04_fig01_esquema_arquitecturas.png)

## 3. Diseño e implementación

El paquete `g04_simul` (carpeta `src/`) tiene un archivo por tarea, con la estructura de la parte de láseres fijos: `plate.py`, `aiming.py`, `impact.py`, `tolerances.py` y `output.py`. A esa base se agregaron `doe.py`, `galvo.py`, `perspectiva.py`, `matriz.py`, `figuras.py` y `run.py`, que es la interfaz común. Las funciones de marcos, lectura PLY y superficie se toman de `drillproj_common` del contrato sin modificarlo.

**Láseres fijos.** La placa tiene 4 filas y 6 columnas con paso de 30 mm, centradas en el origen. Para dejar 22 posiciones se retiraron dos esquinas opuestas, de modo que la placa sigue simétrica respecto al centro. Para cada láser se calcula la dirección normalizada desde su posición en la placa hasta el taladro asignado, en el marco D, y de esa dirección se obtienen pan y tilt. El láser i apunta al taladro i. Los errores de fabricación salen de un generador aleatorio separado del resto del programa y se suman a pan, tilt y posición antes de calcular el impacto.

**Impacto y error.** `comun.py` aplica las mismas reglas a las tres arquitecturas. El haz se corta con el plano local de la superficie y se repite con los vecinos del nuevo punto hasta que el conjunto no cambia. Si en el borde de la nube el método alterna entre dos puntos, separados unas décimas de milímetro, se toma el punto medio. El error se separa en una parte tangencial, sobre la roca, que es la que ve el perforista, y una parte normal.

**DOE.** `doe.py` calcula las direcciones de los 625 órdenes y ajusta la rejilla a la malla con cuatro grados de libertad: giro del DOE, escala de un zoom afocal que multiplica tan θ y apuntamiento en pan y tilt. El ajuste combina una búsqueda gruesa, en la que los órdenes son enteros en unidades de λ/Λ, con un refinamiento de Nelder-Mead que minimiza la suma de cuadrados de la distancia angular de cada taladro a su orden más cercano. El error de representación es la distancia, sobre la superficie y sin tolerancias, entre cada objetivo y el punto del orden asignado. Para cuantificarlo se usa además una malla de prueba de 20 taladros colocados donde los órdenes de la rejilla tocan la superficie. Con tolerancias se suma el apuntamiento y el giro del proyector, que cambian con la semilla de cada corrida, y un error por orden que es fijo para un DOE ya fabricado.

**Galvo.** `galvo.py` obtiene los ángulos ópticos de cada taladro en el marco D, calcula el giro de los espejos como su mitad, suma el error de cada espejo, duplica el ángulo resultante, corta el haz con la superficie y mide el error. El tiempo de llegada es i·(t_dwell + t_salto). También informa el mayor salto entre taladros y la velocidad de barrido que exigiría.

**Perspectiva y matriz.** `perspectiva.py` toma la normal local de la superficie del contrato y calcula para cada punto el ángulo de incidencia, el diámetro de la mancha, su alargamiento y un índice de uniformidad igual a cos α por un factor de divergencia. `matriz.py` lee las tres salidas y calcula cada puntaje de 1 a 5 con una regla anclada a un valor físico: el radio del taladro para la exactitud, 90 Hz para el tiempo y 1 mW, el límite de Clase 2 (Schulmeister, 2017), para la visibilidad y la seguridad.

## 4. Verificación y resultados

Se ejecutan 51 pruebas con `pytest`, con una cobertura de 92 %. Cubren la geometría de la placa, la ida y vuelta entre dirección y ángulos, el impacto, la lectura PLY, la ecuación de la rejilla, la malla de prueba, el giro de espejo de H001 contra el cálculo manual (−0.858° y 1.144°), el tiempo de salto, el cumplimiento del esquema, el objetivo común y la repetibilidad con la misma semilla. Los archivos de `out/` y las figuras pasan el validador del contrato.

| Arquitectura | MAE (mm) | RMSE (mm) | Máximo (mm) | P95 (mm) | RMSE tangencial (mm) |
|---|---|---|---|---|---|
| Láseres fijos | 4.87 | 5.38 | 10.32 | 8.31 | 5.38 |
| DOE | 23.31 | 25.27 | 40.66 | 39.35 | 25.27 |
| Galvo | 1.88 | 2.04 | 4.11 | 3.75 | 2.04 |

Sin tolerancias, los láseres fijos y el galvo dan una línea base de 0.00 mm: todo su error viene de las tolerancias. La línea base del DOE es 24.71 mm, porque incluye el error de representación, propio de la rejilla. El error es casi todo tangencial, ya que los haces llegan casi de frente.

La tabla usa la semilla 42, que no es un caso típico. Con 200 semillas (`out/semillas_G04.csv`) el RMSE tiene una mediana de 6.27 mm en los láseres fijos (de 4.55 a 8.22 mm), 25.30 mm en el DOE (de 24.71 a 28.94 mm) y 2.48 mm en el galvo (de 1.84 a 3.23 mm). El orden se mantiene. En los láseres fijos la semilla representa otra unidad fabricada; en el DOE y el galvo, otro montaje o disparo.

En el DOE domina el error de representación: 24.71 mm de RMSE con 625 órdenes, frente a 25.27 mm con tolerancias. Con la malla de prueba alineada, el error de representación es 0.000 mm y quedan 5.64 mm por las tolerancias. El barrido muestra que el error no baja de forma monótona: 47.3 mm con M = 10, 24.7 mm con M = 12, 36.0 mm con M = 15 y 21.4 mm con M = 20. Una rejilla fija no reproduce una malla arbitraria.

![Figura 2. Error de representación y error 3D del DOE por taladro, y RMSE en función del número de órdenes por eje. Fuente: elaboración propia.](../figures/G04_fig02_error_doe.png)

Con 22 taladros, t_dwell = 1 ms y t_salto = 350 µs, el galvo redibuja la malla a 33.7 Hz, por debajo del umbral de parpadeo. La cifra es optimista: el mayor salto de la malla supera con mucho el paso de 0.1° del datasheet, y hacerlo en 350 µs exigiría la velocidad de barrido que informa el campo `required_speed_deg_s`, que no está respaldada por la fuente.

![Figura 3. Frecuencia de refresco del galvo contra el número de puntos, con umbrales de parpadeo. Fuente: elaboración propia; umbrales de Mańkowska et al. (2021) y Miller et al. (2023).](../figures/G04_fig03_refresco_vs_n.png)

![Figura 4. Error 3D por taladro de las tres arquitecturas. Fuente: elaboración propia con `out/proj_sim_*.json`.](../figures/G04_fig04_comparacion_error.png)

La incidencia máxima es de unos 22° en las tres arquitecturas, la mancha media mide 7.17 mm y la mayor alcanza 7.96 mm por el alargamiento. La uniformidad mín/máx del índice es de 0.92 a 0.93, porque todas proyectan desde casi el mismo punto.

![Figura 5. Mancha alargada e índice de uniformidad contra el ángulo de incidencia. Fuente: elaboración propia.](../figures/G04_fig05_perspectiva.png)

| Criterio | Peso | Fijos | DOE | Galvo |
|---|---|---|---|---|
| Exactitud | 0.25 | 4.04 | 1.00 | 4.64 |
| Flexibilidad | 0.15 | 1.00 | 1.00 | 5.00 |
| Complejidad | 0.15 | 1.00 | 4.64 | 3.64 |
| Tiempo | 0.15 | 5.00 | 5.00 | 2.50 |
| Visibilidad | 0.15 | 4.70 | 1.02 | 1.12 |
| Seguridad láser | 0.15 | 5.00 | 1.00 | 5.00 |
| Total | 1.00 | 3.52 | 2.15 | 3.75 |

![Figura 6. Puntajes de la matriz de decisión. Fuente: elaboración propia con `docs/matriz_decision.csv`.](../figures/G04_fig06_matriz_decision.png)

| Clase (IEC 60825-1) | Límite CW visible | Fuente | Arquitectura |
|---|---|---|---|
| 2 | 1 mW | Schulmeister (2017) | Láseres fijos (por haz) y galvo |
| 3R | 5 mW | Schulmeister (2017) | Entrada del DOE (orden cero ante falla) |
| 1, 3B y 4 | ver norma | IEC 60825-1:2014 | — |

El galvo obtiene el mayor total por exactitud y flexibilidad, pero pierde en tiempo y visibilidad: su punto está encendido 1/29.7 del tiempo y parpadea. Los láseres fijos son simultáneos y brillantes, pero cada malla nueva obliga a reorientar 22 láseres. El DOE queda último porque su rejilla fija no representa la malla de muestra y reparte 3.65 mW entre 625 órdenes. La diferencia entre galvo y láseres fijos es de 0.23 puntos. Si se pasan 0.10 del peso de flexibilidad a visibilidad, los láseres fijos suben a 3.89 y el galvo baja a 3.36, así que la decisión depende de si se prioriza la flexibilidad o la visibilidad.

## 5. Limitaciones e incertidumbre

- No se incluye el error de la pose del dispositivo (5 mm y 0.05° por eje en la muestra), que afectaría por igual a las tres arquitecturas.
- Se apunta y se mide sobre la misma superficie, así que el ruido del escaneo no aparece en el error.
- La superficie es un plano local, no una malla: suaviza el relieve de escala menor que la vecindad de 30 puntos.
- La asignación de láseres a taladros es por orden y no se optimizó.
- Los errores de los espejos del galvo, el tiempo de permanencia, la potencia de entrada del DOE y el error de posición de los láseres son supuestos. El error del galvo escala con σ, y no se modela la separación entre sus dos espejos.
- La matriz usa una sola semilla (42, o 2026 en los láseres fijos), favorable respecto a la mediana. El barrido de semillas no separa el sesgo de fabricación de la repetibilidad en una misma unidad.
- Las reglas de la matriz son una decisión del grupo. Los pesos y los anclajes pueden cambiar el orden entre galvo y láseres fijos.
- Si un espejo del galvo se detiene, el haz queda fijo; por eso se clasifica el escáner como haz estacionario (Schulmeister, 2025).

## 6. Interfaz de integración

- `python -m g04_simul run --arch fixed_lasers|doe|galvo --pattern P.json --face F.ply --pose POSE.json --out OUT.json --seed 42` corre una arquitectura.
- `python -m g04_simul all` genera los archivos de `out/`, la malla de prueba, la matriz `docs/matriz_decision.csv` y las seis figuras.
- `python -m g04_simul demo --pattern P.json` corre las tres arquitecturas con el mismo patrón y muestra la tabla comparativa.
- `pytest -q` ejecuta las 51 pruebas.
- Cada salida se valida con `python tools/validate_contract.py file out/proj_sim_fixed.json` desde el paquete del contrato.

Las tres salidas usan `architecture: "simultaneous"` y `params_ref: "configs/params_G04.json"`; el galvo declara `quasi_simultaneous: true` en ese archivo. Los láseres fijos usan siempre la semilla de fabricación 2026, porque no tienen error de instalación.

## 7. Referencias

Cambridge Technology. (2019). *62xxH series galvanometer scanners* (DS00003) [Datasheet]. Recuperado el 2 de diciembre de 2026, de https://camtechfiles.s3-us-west-2.amazonaws.com/s3fs-public/Datasheet%20-%20Galvos-62xxH%20Series-DS00003_R1_v4_1_1.pdf

Edmund Optics. (s. f.-b). *532nm, 25.4mm dia., 9x9 spot matrix, diffractive beamsplitter* [Ficha de producto]. Recuperado el 2 de diciembre de 2026, de https://www.edmundoptics.com/p/532nm-254mm-dia-9x9-spot-matrix-diffractive-beamsplitter/42912/

Hecht, E. (2017). *Optics* (5th ed., Global ed.). Pearson. ISBN 978-1-292-09693-4.

HOLO/OR. (2025). *Beam splitting / multispot: Diffractive optics* [Hoja de datos]. Laser Components. Recuperado el 2 de diciembre de 2026, de https://www.lasercomponents.com/fileadmin/user_upload/home/Datasheets/holo-or/diffractive-beam-splitters.pdf

International Electrotechnical Commission. (2014). *Safety of laser products – Part 1: Equipment classification and requirements* (IEC 60825-1:2014). Recuperado el 2 de diciembre de 2026, de https://webstore.iec.ch/publication/3587

Mańkowska, N. D., Marcinkowska, A. B., Waśkow, M., Sharma, R. I., Kot, J., & Winklewski, P. J. (2021). Critical flicker fusion frequency: A narrative review. *Medicina, 57*(10), 1096. https://doi.org/10.3390/medicina57101096

Miller, N. J., Rodriguez-Feo Bermudez, E., Irvin, L., & Tan, J. (2023). Phantom array and stroboscopic effect visibility under combinations of TLM parameters. *Lighting Research & Technology*. https://doi.org/10.1177/14771535231169904

Saleh, B. E. A., & Teich, M. C. (2019). *Fundamentals of photonics* (3.ª ed.). Wiley. Recuperado el 2 de diciembre de 2026, de https://www.wiley.com/en-us/shop/general-physics/fundamentals-of-photonics-2-volume-set-3rd-edition-p-9781119506874

Schulmeister, K. (2017). *The new edition of the international laser product safety standard IEC 60825-1* [Informe técnico]. Seibersdorf Labor GmbH. Recuperado el 2 de diciembre de 2026, de https://www.seibersdorf-laboratories.at/fileadmin/user_upload/docs/le/las/publ/whitepaper_iec-60825-1_v1d.pdf

Schulmeister, K. (2025). *Extended source AEL analysis of scanned laser emission for IEC 60825-1* (Edition 2) [White paper]. Seibersdorf Labor GmbH. Recuperado el 2 de diciembre de 2026, de https://www.seibersdorf-laboratories.at/fileadmin/user_upload/docs/le/las/publ/whitepaper_scanned-laser-emission.pdf
