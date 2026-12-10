# Fuentes del grupo G04

Formato APA 7. Cada fuente indica el dato usado. "PENDIENTE" = falta verificarlo en el original.

## Láseres fijos (Abraham)

1. International Electrotechnical Commission. (2014). *Safety of laser products – Part 1: Equipment classification and requirements* (IEC 60825-1:2014). https://webstore.iec.ch/publication/3587
   - Uso: marco de la clasificación láser; potencia de 1 mW por haz (Clase 2).
2. Schulmeister, K. (2017). *The new edition of the international laser product safety standard IEC 60825-1* [Informe técnico, versión 1d]. Seibersdorf Labor GmbH. https://www.seibersdorf-laboratories.at/fileadmin/user_upload/docs/le/las/publ/whitepaper_iec-60825-1_v1d.pdf
   - Uso: límites CW visibles de Clase 2 (1 mW) y 3R (5 mW), usados en la matriz.
3. Paquete de contrato v1.0, `samples/error_budget_inputs.json`.
   - Uso: `mount_tilt_error_deg` = 0.05° (tolerancia de montaje de cada láser).

4. Lawrence Berkeley National Laboratory EHS. (s. f.). *Laser classification explanation*. Recuperado el 2 de diciembre de 2026, de https://ehs.lbl.gov/resource/laser-classification-explanation/
   - Uso: límites de las clases 3B y 4 en la tabla informativa de seguridad.

## DOE (Marco)

1. Edmund Optics. (s. f.-b). *532nm, 25.4mm dia., 9x9 spot matrix, diffractive beamsplitter* [Ficha de producto]. Recuperado el 2 de diciembre de 2026, de https://www.edmundoptics.com/p/532nm-254mm-dia-9x9-spot-matrix-diffractive-beamsplitter/42912/
   - Uso: eficiencia de 73 % y uniformidad < 13 % a 532 nm.
2. HOLO/OR. (2025). *Beam splitting / multispot: Diffractive optics* [Hoja de datos]. Laser Components. https://www.lasercomponents.com/fileadmin/user_upload/home/Datasheets/holo-or/diffractive-beam-splitters.pdf
   - Uso: error del ángulo de separación < 0.03 mrad.
3. Palmer, C. (s. f.). *Diffraction grating handbook* (8.ª ed.). MKS Instruments, Richardson Gratings. https://www.edmundoptics.co.uk/ViewDocument/MKS%20Diffraction%20Grating%20Handbook%20(8th%20edition).pdf
   - Uso: ecuación de la rejilla d(sin θm − sin θi) = mλ.
   - PENDIENTE (Marco): confirmar capítulo y página.

## Galvo (Gabriel)

1. Cambridge Technology. (2019). *62xxH series galvanometer scanners* \[Datasheet].
https://camtechfiles.s3-us-west-2.amazonaws.com/s3fs-public/Datasheet%20-%20Galvos-62xxH%20Series-DS00003\_R1\_v4\_1\_1.pdf

   * Tabla "Product Specifications": ángulo máximo de barrido 40°; respuesta a salto pequeño 100 µs (6210H, espejo Y de 3 mm), 200 µs (6220H, 5 mm), 250 µs (6230H, 10 mm), 350 µs (6240H, 15 mm).
   * p. 8, nota 1: la respuesta a salto pequeño es para un paso de 0,1° asentado al 99 %.
   * p. 2: repetibilidad a corto plazo de 8 µrad. No indica si los 40° son mecánicos ni da velocidad máxima.
   * Uso: justificar t\_dwell = 1 ms (mayor que el asentamiento) y el rango necesario (±8,9° mecánicos).
2. Mańkowska, N. D., Marcinkowska, A. B., Waśkow, M., Sharma, R. I., Kot, J., \& Winklewski, P. J. (2021). Critical flicker fusion frequency: A narrative review. *Medicina, 57*(10), 1096. https://doi.org/10.3390/medicina57101096

   * Resumen: el ojo detecta parpadeo a 50–90 Hz; algunos estudios reportan discriminación hasta 500 Hz.
   * Uso: franja de umbral de parpadeo en la fig03.
3. Miller, N. J., Rodriguez-Feo Bermudez, E., Irvin, L., \& Tan, J. (2023). Phantom array and stroboscopic effect visibility under combinations of TLM parameters. *Lighting Research \& Technology*. https://doi.org/10.1177/14771535231169904

   * Resumen: el efecto estroboscópico alcanza su visibilidad máxima a 90–120 Hz y el phantom array a 500–1000 Hz; el phantom array es visible para participantes sensibles a 6000 Hz. Copia de archivo publicada en línea el 8 de junio de 2023.
   * Uso: franja de phantom array en la fig03 (punto pequeño que se mueve respecto al ojo).
4. Schulmeister, K. (2025). *Extended source AEL analysis of scanned laser emission for IEC 60825-1* (Edition 2) \[White paper]. Seibersdorf Labor GmbH. https://www.seibersdorf-laboratories.at/fileadmin/user\_upload/docs/le/las/publ/whitepaper\_scanned-laser-emission.pdf

   * p. 6: con un espejo de barrido y acomodación al infinito, la imagen retiniana se desplaza sobre la retina con la misma velocidad angular que el haz; la IEC 60825-1:2014 no detalla cómo analizar imágenes retinianas variables en el tiempo.
   * p. 7: es válido clasificar un escáner como haz estacionario (análisis más simple y más restrictivo, sin requerir salvaguarda ante falla del barrido).
   * Uso: criterio de seguridad láser de la matriz de decisión.
5. Hecht, E. (2017). *Optics* (5th ed., Global ed.). Pearson. ISBN 978-1-292-09693-4.

   * Un espejo que gira un ángulo θ desvía el haz reflejado 2θ (ángulo óptico = 2 × ángulo mecánico).
   * PENDIENTE: página exacta, en el libro de la biblioteca.

## Perspectiva, uniformidad y matriz (David)

1. Gentec-EO. (11 de julio de 2023). *Quick guide on laser beam divergence measurement*. https://www.gentec-eo.com/blog/laser-beam-divergence-measurement (Consultado el 2 de diciembre de 2026).
   - **Aporte al módulo:** Sustenta la definición de divergencia angular del haz láser y la validez de la aproximación lineal del crecimiento del diámetro del haz en función de la distancia en campo lejano.

2. International Electrotechnical Commission. (2014). *IEC 60825-1:2014: Safety of laser products — Part 1: Equipment classification and requirements*. IEC. https://webstore.iec.ch/en/publication/3587 (Consultado el 2 de diciembre de 2026).
   - **Aporte al módulo:** Marco normativo oficial de referencia para la clasificación de productos láser (180 nm a 1 mm) y requisitos de seguridad óptica, evitando asumir potencias o límites sin verificación directa en la norma.

3. Saleh, B. E. A., & Teich, M. C. (2019). *Fundamentals of photonics* (3.ª ed.). Wiley. https://www.wiley.com/en-us/shop/general-physics/fundamentals-of-photonics-2-volume-set-3rd-edition-p-9781119506874 (Consultado el 2 de diciembre de 2026).
   - **Aporte al módulo:** Fundamenta la propagación espacial de haces láser, la cintura del haz, la divergencia angular y la formulación del diámetro de mancha $d(z) = d_0 + \theta \cdot z$ (en mm).

> Se quitó la fuente Zhang, Zhu y Ni (2026): estaba incompleta (sin título completo ni revista) y trata de remoción de material con láser, no de proyección.

## Figuras

- Okabe, M., & Ito, K. (2008). *Color universal design (CUD): How to make figures and presentations that are friendly to colorblind people*. J*Fly. https://jfly.uni-koeln.de/color/ (paleta de las figuras).
