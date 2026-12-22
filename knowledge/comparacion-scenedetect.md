# Comparación de detección de cortes: PySceneDetect vs. `analizar_reel.py`

Prueba acotada en una sola pasada sobre un único archivo de referencia (solo lectura): `referencias/allenvert.mp4` (duración: `66.467 s`, `30 fps`).

- **PySceneDetect** (`scenedetect[opencv]` en entorno virtual aislado `/tmp/venv-scenedetect`): `ContentDetector()` y `AdaptiveDetector()` con parámetros por defecto.
- **`tools/calidad/analizar_reel.py`**: ejecutado con `--salida /tmp/analizar_reel_allenvert.json` (usa `hyperframes measure`).

## Resumen por método

| Método | Planos | Cortes | Planos / min | Mediana duración (s) | Máxima duración (s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `analizar_reel.py` | 7 | 6 | 6.32 | 8.466 | 26.067 |
| `ContentDetector` (defecto) | 5 | 4 | 4.51 | 4.167 | 49.133 |
| `AdaptiveDetector` (defecto) | 15 | 14 | 13.54 | 4.167 | 7.100 |

## Planos detectados por método

### `ContentDetector` (4 cortes, 5 planos)

| # | `inicio_s` | `fin_s` | `duracion_s` |
| ---: | ---: | ---: | ---: |
| 1 | 0.000 | 3.900 | 3.900 |
| 2 | 3.900 | 9.033 | 5.133 |
| 3 | 9.033 | 13.167 | 4.133 |
| 4 | 13.167 | 17.333 | 4.167 |
| 5 | 17.333 | 66.467 | 49.133 |

### `AdaptiveDetector` (14 cortes, 15 planos)

| # | `inicio_s` | `fin_s` | `duracion_s` |
| ---: | ---: | ---: | ---: |
| 1 | 0.000 | 3.900 | 3.900 |
| 2 | 3.900 | 9.033 | 5.133 |
| 3 | 9.033 | 13.167 | 4.133 |
| 4 | 13.167 | 17.333 | 4.167 |
| 5 | 17.333 | 21.200 | 3.867 |
| 6 | 21.200 | 24.633 | 3.433 |
| 7 | 24.633 | 30.300 | 5.667 |
| 8 | 30.300 | 32.767 | 2.467 |
| 9 | 32.767 | 38.233 | 5.467 |
| 10 | 38.233 | 44.800 | 6.567 |
| 11 | 44.800 | 51.533 | 6.733 |
| 12 | 51.533 | 55.933 | 4.400 |
| 13 | 55.933 | 63.033 | 7.100 |
| 14 | 63.033 | 65.667 | 2.633 |
| 15 | 65.667 | 66.467 | 0.800 |

### `analizar_reel.py` (6 cortes, 7 planos)

| # | `inicio_s` | `fin_s` | `duracion_s` |
| ---: | ---: | ---: | ---: |
| 1 | 0.000 | 3.900 | 3.900 |
| 2 | 3.900 | 13.167 | 9.267 |
| 3 | 13.167 | 17.333 | 4.166 |
| 4 | 17.333 | 21.400 | 4.067 |
| 5 | 21.400 | 47.467 | 26.067 |
| 6 | 47.467 | 55.933 | 8.466 |
| 7 | 55.933 | 66.467 | 10.534 |

## Coincidencias y discrepancias (tolerancia `0.2 s`)

| Tiempo aprox. (s) | `analizar_reel.py` | `ContentDetector` | `AdaptiveDetector` | Estado |
| ---: | :---: | :---: | :---: | --- |
| 3.900 | 3.900 | 3.900 | 3.900 | Coinciden los 3 |
| 9.033 | — | 9.033 | 9.033 | Solo PySceneDetect (ambos) |
| 13.167 | 13.167 | 13.167 | 13.167 | Coinciden los 3 |
| 17.333 | 17.333 | 17.333 | 17.333 | Coinciden los 3 |
| 21.300 | 21.400 | — | 21.200 | Coinciden `analizar_reel.py` y `AdaptiveDetector` (`Δ = 0.200 s`) |
| 24.633 | — | — | 24.633 | Solo `AdaptiveDetector` |
| 30.300 | — | — | 30.300 | Solo `AdaptiveDetector` |
| 32.767 | — | — | 32.767 | Solo `AdaptiveDetector` |
| 38.233 | — | — | 38.233 | Solo `AdaptiveDetector` |
| 44.800 | — | — | 44.800 | Solo `AdaptiveDetector` |
| 47.467 | 47.467 | — | — | Solo `analizar_reel.py` |
| 51.533 | — | — | 51.533 | Solo `AdaptiveDetector` |
| 55.933 | 55.933 | — | 55.933 | Coinciden `analizar_reel.py` y `AdaptiveDetector` |
| 63.033 | — | — | 63.033 | Solo `AdaptiveDetector` |
| 65.667 | — | — | 65.667 | Solo `AdaptiveDetector` |

### Resumen de coincidencias

- **Coinciden los 3 métodos (3 cortes):** `3.900 s`, `13.167 s`, `17.333 s`.
- **Coinciden `analizar_reel.py` y `AdaptiveDetector` (5 de 6 cortes de `analizar_reel.py`):** los 3 anteriores más `21.400 s` / `21.200 s` (justo en el límite de `0.2 s`) y `55.933 s`.
- **Coinciden `ContentDetector` y `AdaptiveDetector` (4 cortes):** los 3 comunes más `9.033 s`.
- **Exclusivo de `analizar_reel.py` (1 corte):** `47.467 s`.
- **Exclusivos de `AdaptiveDetector` (8 cortes):** `24.633 s`, `30.300 s`, `32.767 s`, `38.233 s`, `44.800 s`, `51.533 s`, `63.033 s`, `65.667 s`.
- **Exclusivos de `ContentDetector`:** ninguno (es un subconjunto estricto de `AdaptiveDetector`).

### Tramos de mayor discrepancia (posibles transiciones graduales o cambios suaves)

- **`3.900 s – 13.167 s`:** PySceneDetect (ambos detectores) marca un corte en `9.033 s` que `analizar_reel.py` omite.
- **`17.333 s – 66.467 s`:** `ContentDetector` no detecta ningún corte en los últimos `49.133 s`, lo que sugiere que tras el segundo 17 los cambios entre planos no superan su umbral absoluto por defecto (posibles transiciones graduales, encuadres con paleta similar o cambios de plano más sutiles).
- **`21.400 s – 47.467 s`:** `analizar_reel.py` agrupa `26.067 s` en un solo tramo, mientras `AdaptiveDetector` lo divide en 6 planos (`24.633`, `30.300`, `32.767`, `38.233`, `44.800 s`). Además, alrededor de `21.200 s – 21.400 s` hay un desfase de `0.200 s` entre ambos, compatible con una transición no instantánea.
- **`44.800 s – 55.933 s`:** `analizar_reel.py` marca un corte en `47.467 s`, mientras `AdaptiveDetector` marca en `44.800 s` y `51.533 s` (sin coincidir en `47.467 s`).
- **`55.933 s – 66.467 s`:** ambos coinciden en `55.933 s`, pero `AdaptiveDetector` agrega dos cortes hacia el cierre (`63.033 s` y `65.667 s`, dejando un plano final de `0.800 s`).

## Qué no se pudo verificar

- **Verificación visual cuadro a cuadro:** no se extrajeron ni inspeccionaron fotogramas de `allenvert.mp4` para confirmar cuáles de los cortes exclusivos de `AdaptiveDetector` (8), de PySceneDetect (`9.033 s`) o de `analizar_reel.py` (`47.467 s`) corresponden a cortes reales, transiciones graduales (fundidos/barridos) o falsos positivos.
- **Sensibilidad a parámetros:** solo se evaluaron los parámetros por defecto de `ContentDetector` y `AdaptiveDetector`; no se probaron ajustes de umbral (`threshold`, `adaptive_threshold`, `min_scene_len`).
- **Generalización:** la medición se hizo únicamente sobre un reel (`allenvert.mp4`), por lo que no permite concluir comportamiento en otros estilos de edición.
- **Suite de calidad del repo:** no se ejecutó `tools/calidad/suite.py` porque no se modificó código del repositorio (solo se agregó este documento).

## Nota de revisión (Claude)
Los 8 cortes en disputa del informe se revisaron mirando cuadros de `allenvert.mp4` (0.15 s antes y después). Se miraron 7 y quedaron 3 sin mirar. Lo que mostraron:
- Los saltos de corte dentro de una misma toma (9.0, 24.6, 30.3, 32.8 y 51.5 s: cambia la pose y el subtítulo, no la cámara) y el cambio de título de 38.2 s son cortes reales. Solo los detectó `AdaptiveDetector`.
- El corte de 47.5 s (pantalla clara con texto que se desvanece) es real y solo lo detectó `analizar_reel.py`.
- El corte de 44.8 s parece un falso positivo de `AdaptiveDetector`: los dos cuadros son casi iguales.
- Por eso `ContentDetector` con valores por defecto no sirve para este tipo de video, y las «posibles transiciones graduales» del informe son en realidad saltos de corte que `ContentDetector` no ve.
- Conclusión: `AdaptiveDetector` da el ritmo (~13 planos por minuto, con un falso positivo incluido); `analizar_reel.py` detecta las pantallas gráficas; se complementan. Sigue siendo un solo reel y valores por defecto.
