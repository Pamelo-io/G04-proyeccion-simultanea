# Seguridad láser (IEC 60825-1:2014): tabla informativa

Tabla informativa. Las clases y los límites se verifican en el texto de la norma; aquí solo se registran los límites de emisión continua (CW) visibles citados en fuentes secundarias verificables. Las celdas "ver norma" no se asumen.

| Clase | Límite CW visible | Fuente | Uso en el módulo |
|---|---|---|---|
| 1 | ver tabla de LEA de la norma | IEC 60825-1:2014 | — |
| 2 | 1 mW | Schulmeister (2017) | Potencia por haz de los láseres fijos y del galvo |
| 3R | 5 mW | Schulmeister (2017) | Láser de entrada supuesto del DOE |
| 3B | ver norma (hasta 500 mW) | IEC 60825-1:2014; LBNL EHS (s. f.) | — |
| 4 | ver norma (más de 500 mW) | IEC 60825-1:2014; LBNL EHS (s. f.) | — |

| Arquitectura | Potencia accesible ante falla simple | Clase prevista | Comentario |
|---|---|---|---|
| Láseres fijos | 1 mW (un haz) | 2 | 22 haces independientes; cada uno se evalúa por separado (pendiente de verificar en la norma si varios haces se suman en el ojo) |
| DOE | 5 mW (orden cero si el DOE se rompe o se retira) | 3R | La falla deja pasar el haz de entrada completo |
| Galvo | 1 mW | 2 | Si un espejo se traba el haz queda fijo; se clasifica como haz estacionario (Schulmeister, 2025) |

Estas potencias son supuestos de diseño (`configs/params_G04.json`). Antes de cualquier uso real se debe clasificar el equipo según la norma.
