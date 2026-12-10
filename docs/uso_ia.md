# Uso de herramientas de IA (G04)

## Resumen

**Uso estimado de IA en el módulo: 60 %.** Se concentra en el código; las decisiones físicas, los supuestos y la verificación de resultados los hizo el grupo.

| Parte del trabajo | Uso de IA | Qué hizo la IA | Qué hizo el grupo |
|---|---|---|---|
| Código (`src/g04_simul/`, pruebas, figuras) | 80 % | Escribir y ordenar el código en Python (numpy, scipy, matplotlib), las pruebas con pytest, la lectura y escritura de JSON con el esquema del contrato y el paquete `src/` | Plantear qué calcular, las fórmulas, los supuestos y los valores; correr el código y revisar los resultados |
| Documentos (capítulo, bitácora, README, fuentes) | 50 % | Ordenar y redactar los textos, ajustar el capítulo a las reglas del validador | Contenido, resultados, conclusiones y verificación de cada fuente en el original |
| Física y decisiones de diseño | 20 % | Explicar conceptos (marcos F y D, ley de reflexión, ecuación de la rejilla) | Despejes en papel, cálculos a mano de H001, elección de parámetros y pesos de la matriz |
| **Total ponderado** | **60 %** | | |

## Justificación

1. **Tiempo.** El módulo se hizo en 15 días, en paralelo con otros cursos. Programar a mano tres simuladores, la integración, 51 pruebas y seis figuras no entraba en ese plazo. La IA se usó para escribir el código y el grupo dedicó su tiempo a entender la física y a revisar los resultados.
2. **Poca experiencia en este tipo de programación.** Ninguno de los cuatro había trabajado antes con simulación numérica en Python: matrices de transformación con numpy, optimización con scipy, esquemas JSON, pruebas automáticas con pytest ni empaquetado con `pyproject.toml`. La IA permitió llegar a un código que funciona y cumple el contrato mientras aprendíamos cómo está hecho.
3. **Control de lo generado.** Ningún resultado se aceptó solo porque lo dio la IA. Cada parte se comprobó con un cálculo a mano o con un caso de control (tabla de abajo), con `validate_contract.py` y con las pruebas.

## Detalle por integrante

| Integrante | Herramienta | Uso | Parte afectada | Verificación realizada |
|---|---|---|---|---|
| Abraham | Claude (Anthropic) | Generación del código y de las pruebas de los láseres fijos a partir del plan de los días 0 a 7 | `plate.py`, `aiming.py`, `impact.py`, `tolerances.py`, `output.py` y sus pruebas | Despeje de pan y tilt en papel; H001 a mano (pan −1.72°, tilt 2.29°, igual que la muestra del contrato); 11 pruebas; `validate_contract.py file`: APROBADO |
| Abraham | Claude (Anthropic) | Redacción de la bitácora y de su parte del capítulo | `docs/bitacora.md` (sección 1), `docs/capitulo_G04.md` | Cifras comparadas con `out/proj_sim_fixed.json` |
| Marco | Claude (Anthropic) | Generación del código del DOE: órdenes de difracción, ajuste de la rejilla con scipy, error de representación y salida JSON | `doe.py`, `out/proj_sim_doe.json`, figura del DOE | Ángulo entre órdenes a mano (tan 1.72° × 5000 ≈ 150 mm); orden (0, 0) hacia adelante con giro 0 y escala 1; `validate_contract.py file`: APROBADO |
| Marco | Claude (Anthropic) | Explicación de la ecuación de la rejilla y de los DOE comerciales | Comprensión del modelo | Datos de eficiencia y uniformidad confirmados en las hojas de Edmund Optics y HOLO/OR |
| Gabriel | Claude (Anthropic) | Explicación de conceptos: simulación de rayos, marcos F y D, regla del espejo, intersección con la roca | Comprensión del módulo | Cálculo manual de H001 (tan 1.718° × 5000 ≈ 150 mm); 5000 rayos sobre el `.ply` y validación cruzada de la interpolación |
| Gabriel | Claude (Anthropic) | Generación del código del simulador, las pruebas y la figura | `galvo.py`, `paso2_angulos.py`, `paso3_disparo.py`, `tests/test_galvo.py`, `pytest.ini`, fig03, `configs/params_G04.json` | pytest 11/11; `validate_contract.py file` y `figure`: APROBADO; σ = 0 → 0 mm; dos corridas con semilla 42 idénticas |
| Gabriel | Claude (Anthropic) | Revisión de fuentes y borradores de texto | `docs/fuentes.md`, borradores de bitácora y capítulo | Cada dato abierto y confirmado en la fuente original |
| Gabriel | Perplexity | Búsqueda de fuentes | `docs/fuentes.md` | Se abrió cada fuente; se corrigieron autor (Mańkowska et al., 2021), año (Miller et al., 2023), ubicación en el white paper (pp. 6–7) y modelos de la tabla de Cambridge 62xxH |
| David | Claude (Anthropic) | Generación del código de perspectiva y uniformidad, y del cálculo de la matriz | `perspectiva.py`, `tests/test_perspectiva.py`, `matriz.py`, `docs/matriz_decision.csv` | Alargamiento 1 con α = 0; suma de pesos igual a 1; sensibilidad de la matriz recalculada a mano |
| David | Claude (Anthropic) | Ordenar el capítulo y las fuentes en APA 7 | `docs/capitulo_G04.md`, `docs/fuentes.md` | `validate_contract.py chapter`: APROBADO; fechas de consulta revisadas |
| Grupo (integración) | Claude (Anthropic) | Unificación del módulo: `doe.py` reconstruido desde el módulo base G04, galvo con la superficie común, normal local, `matriz.py`, `figuras.py`, `run.py`, pruebas nuevas y armado del capítulo | Módulo v0.3.0 | `pytest -q`: 33 aprobadas; `validate_contract.py` sobre los JSON, las figuras, el capítulo y el ZIP: APROBADO; RMSE del DOE comparado con la entrega de Marco (26.08 frente a 26.57 mm) |
| Grupo (v1.0.0) | Claude (Anthropic) | Paquete `src/g04_simul`, malla de prueba del DOE, esquema fig01, modo demo, prueba de reproducibilidad, tabla de seguridad | Módulo v1.0.0 | `pytest -q`: 37 aprobadas; `validate_contract.py zip`: APROBADO; malla de prueba 0.000 mm |
| Grupo (v1.0.1, a pedido de Gabriel) | Claude Code (Anthropic) | Contrato v1.0.1 y feedback del docente en las tres arquitecturas, pruebas, recálculo de matriz y figuras | `src/g04_simul/`, `tests/`, `configs/`, `docs/`, `figures/`, `out/` | 51 pruebas; barrido de 200 semillas; `validate_contract.py` sobre salidas, figuras y ZIP; dos corridas idénticas |
| Grupo (v1.0.2) | Claude Code (Anthropic) | Redacción de las bitácoras de Marco, Gabriel y David a partir de sus registros, este archivo, nombre del ZIP, presentación y guía de estudio | `docs/`, presentación | Cifras de las diapositivas comparadas con `out/` y `docs/matriz_decision.csv` |
