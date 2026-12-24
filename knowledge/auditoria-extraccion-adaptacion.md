# Auditoría: por qué la extracción de piezas y la adaptación a otro video fallan, y plan por fases

Fecha: 2026-12-19. Base: lo medido con `tools/medidas.py` sobre 5 reels locales, el catálogo (`tools/estudio/catalogo.json`), el diagnóstico previo (`diagnostico-recetas.md`) y las lecturas de `lectura-repos-referentes.md`. Lo que no se pudo verificar está al final.

## 1. Causa raíz
**El catálogo es una lista de estilos fijos, no de piezas con parámetros.** De 120 opciones, solo 16 (13 %) tienen controles ajustables; de 21 estilos de subtítulo, 3. Aunque la extracción fuera perfecta, solo podría elegir el estilo más parecido; no puede reproducir el tamaño, la posición, el color ni la entrada que midió el reel. Y como la pieza no se parametriza, tampoco se adapta a otro video. Los dos fallos que ves (extraer mal y adaptar mal) comparten esta raíz, y además cada uno tiene causas propias.

## 2. Hallazgos de extracción
| # | Hallazgo | Evidencia |
|---|---|---|
| E1 | El tipo de pieza (subtítulo, título, transición, efecto) lo decide una persona o un modelo mirando cuadros. El código solo mide ritmo, colores y sonido. | `medidas.json` deja `tipo_union`, `tamano_plano` y `movimiento` como `no_medido` |
| E2 | Lo medido a ojo en las recetas no es reproducible. El conteo de cortes a mano y por código no coincide. | allenvert-camino: 20 a mano, 11 por código; samjohncreates: 55 a mano, 44 por código; pikacodes y thelondonfounder: 18 frente a ?, 17 frente a 15; @anyway.julia: 18 frente a 19 |
| E3 | Ningún conteo sirve de referencia: no hay verdad de terreno (cortes, subtítulos y títulos con su tiempo) para saber cuál método acierta. | No existe en el repo |
| E4 | Lo que sí se midió no se convierte en parámetros de una pieza. Tamaño de letra, posición, palabras por subtítulo y duración están en texto libre de `medidas`. | `recetas/index.json`, campo `medidas` |
| E5 | Si el efecto no existe en el catálogo se construye a mano (una pieza por efecto, con su ficha y su comparación). No escala. | Los efectos de @anyway.julia |
| E6 | Fallos de la herramienta de medición: `analizar_reel.py` se rompe con `pikacodes` (`ink` llega como texto, no como diccionario; también pasaba antes del refactor); Whisper no informa el idioma (`idioma: null` en los 5 reels); 0 pausas mayores de 0,30 s en los 5 reels (plausible por el corte apretado, sin verificar contra el audio). | `analizar_reel.py:34`; salidas de `medidas.py` |
| E7 | Los umbrales de `rea-video` (18 de diferencia de fondo, 1,2 de zoom) no están medidos en nuestros reels. Ya falló uno: una tarjeta que aparece sobre el fondo se leyó como cambio de posición (allenvert, 32,8 s). | `comparacion-scenedetect.md`, `medidas.json` |

## 3. Hallazgos de adaptación
| # | Hallazgo | Evidencia |
|---|---|---|
| A1 | 22 colores hexadecimales fijos en los valores del catálogo y 11 piezas con hex incrustado. La receta v2 creó el mecanismo de colores por rol, pero ninguna pieza lo usa. | `catalogo.json`; `receta_esquema.py` |
| A2 | Segundos absolutos en 5 transiciones y en el encogimiento (`escini` 3,4 s). Solo `escini` y `momentos` tienen tiempo relativo. | `catalogo.json`; `diagnostico-recetas.md` §1.4 |
| A3 | Textos largos se salen: `cta-comentario`, `cta-negro`, `kicker-serif`, `paso-serif`, `dos-lineas`, `apilado`, `texto-detras` y varios subtítulos no ajustan el ancho. | `diagnostico-recetas.md` §1.6 (no reverificado en esta auditoría) |
| A4 | Las piezas suponen estructura de CV: gancho fijo de 0,3 a 4,6 s, títulos 2 y 3 y cierre ligados al clip de CV. | `escena.js`; `diagnostico-recetas.md` §1.3 |
| A5 | La prueba de adaptación solo comprueba zona segura y encimado con 6 recetas × 3 escenarios. No prueba textos largos, 8 clips, otro formato ni la fidelidad visual. | `adaptacion_receta.mjs` |
| A6 | La zona segura se midió contra 9 % y 74 %; `ffmpeg-skill` usa 13 % arriba, 22 % abajo y 17 % a la derecha para Reels. Sin medir con una captura real. | `lectura-ffmpeg-skill.md` |

## 4. Plan: dos vías en paralelo
La vía B (adaptación) no depende de la extracción, así que no hay que esperar a la A. Cada paso es una rama propia con la suite en verde, sin `/solve-task`. Lo mecánico (etiquetado, fichas) puede ir a Antigravity en lotes pequeños.

### Vía A: extracción
**A0. Arreglos pequeños (1 sesión).** `ink` como texto en `analizar_reel.py`; idioma de Whisper (pasarlo o detectarlo); documentar que `0 pausas` en un reel cortado apretado es esperable.
*Salida:* `medidas.py` corre sobre los 7 reels sin error.

**A1. Verdad de terreno.** Para 5 reels, un `verdad.json` con los tiempos reales de cortes, subtítulos (texto, inicio, fin, posición), títulos y tipo de unión. Se pre-llena con las medidas y se corrige mirando hojas de cuadros; tú validas una muestra. Métricas definidas antes de medir: cortes con precisión y cobertura a ±0,2 s; subtítulos con diferencia de tiempo.
*Salida:* una tabla de aciertos por categoría y reel. Hoy esa tabla no existe: sin ella no sabemos si algo mejora.

**A2. Piloto vertical con subtítulos (de la medición al render).** Medir por código tamaño, posición, color, palabras por subtítulo, duración, mayúsculas y caja (texto en pantalla de hyperframes más tiempos de Whisper). Convertir los estilos de subtítulo del catálogo a piezas con esos parámetros, y elegir la pieza más cercana midiendo la distancia en el espacio de parámetros, no a ojo.
*Salida:* en los 5 reels, el subtítulo reproducido sobre gris neutro cae dentro de ±5 % del reel (`comparar.py`), o se marca como no copiable.

**A3. Extender por categoría, una por una, con su propia salida medible:** títulos (cómo entra el texto: de golpe, letra por letra o por palabra); transiciones (perfil de diferencia en los 6 a 8 cuadros alrededor del corte para separar corte seco, disuelto, empuje y destello); efectos sobre la cara (curva del tamaño de la cara a lo largo del tiempo, ya hay detector); pantallas gráficas.

**A4. Clasificación con visión solo para lo ambiguo,** con la lista cerrada y los parámetros medidos delante. El modelo (Claude o Gemini) se elige midiendo contra la verdad de terreno, no por precio.

**A5. Verificación en bucle y marca de «no copiable».** Pieza sobre gris frente al reel; si no pasa, se ajusta; si depende de ilustraciones o recortes propios, se declara y se pide el material.

### Vía B: adaptación
**B1. Pieza = plantilla + parámetros + roles (spec corta).** Define qué parámetros acepta cada categoría, con límites (por ejemplo, máximo de caracteres) y sus valores por defecto.
**B2. Colores por rol.** Pasar los 22 hex del catálogo y los de `cuadro.js` y `titulos.js` a roles (acento, fondo, texto, tinta), sin cambiar cómo se ven hoy (la prueba de conservación de la receta v2 sirve de guarda).
**B3. Tiempos relativos y ancho adaptable.** Quitar los segundos absolutos de las 5 transiciones y del encogimiento, y hacer que todo texto ajuste su ancho.
**B4. Sin suposición de CV.** El gancho, los títulos y el cierre se anclan a roles de clip (gancho, cuerpo, cierre), no al clip 3.
**B5. Prueba de adaptación ampliada:** textos largos y cortos, 1, 4 y 8 clips, un clip de pantalla, 9:16 y 16:9, y comparación visual contra la pieza original sobre gris. Es la salida de toda la vía B.

### Cierre
**C1. Rehacer las 6 recetas** con el flujo completo y compararlas con las hechas a mano. Se conserva lo mejor de cada una; nada se sobrescribe sin tu OK.

## 5. Orden recomendado
A0 → A1 → (A2 en paralelo con B1 y B2) → B3 → B4 → A3 → B5 → A4 → A5 → C1. Se empieza por la verdad de terreno porque sin ella cualquier mejora se queda en opinión. La vía B arranca ya porque ataca el segundo fallo sin esperar a la extracción.

## 6. Qué no se verificó
- No se ejecutó ningún render ni se probó ninguna pieza sobre un video real; los fallos de adaptación vienen del código y del diagnóstico previo, no de una reproducción nueva.
- Los conteos «a mano» de cortes vienen de las recetas; no se sabe con qué método se contaron ni cuál es el correcto (A1 lo resuelve).
- Falta el conteo de cortes de `pikacodes` por código (falló la herramienta, E6).
- No se midió cuánto cuesta cada fase ni cuánto consume la visión: se mide en A4.

## 7. Resultados de A1 (verdad de terreno de cortes, 2026-12-19)
Verdad de terreno de 5 reels (124 candidatos), etiquetada por Antigravity viendo hojas de cuadros (`tools/calidad/verdad_cortes.py`). Claude revisó una muestra de unos 23 candidatos (18 %): 8 de 8 correctos en una hoja de `samjohncreates`, 6 de 7 en `allenvert`, y en `allenvert2` dos casos ambiguos (12,8 s y 51,5 s en `allenvert`) donde un cambio de overlay se confunde con un corte de plano. Sin etiquetar por una persona: es una verdad aproximada.

| Detector | Precisión | Cobertura |
|---|---|---|
| `scenedetect` (AdaptiveDetector) | 79 % (73 de 92) | 85 % (73 de 86) |
| `analizar_reel.py` | 91 % (75 de 82) | 83 % (71 de 86) |
| Unión de los dos | 81 % (84 de 104) | 93 % (80 de 86) |

Por reel, la unión cubre 79 % en `allenvert`, 80 % en `allenvert2`, 100 % en `thelondonfounder`, 97 % en `samjohncreates` y 94 % en `ref-F2NiNx3RZ`. Ningún detector gana en todos: `analizar_reel` cubre más en los reels con muchos cortes y `scenedetect` en los de una sola toma con overlays.

**Hallazgos**
- Corrige E2: el conteo «a mano» de `allenvert2` (20 cortes) contaba cambios de overlay (tarjetas, logos, capturas), no cortes del plano base: el reel es una sola toma de cámara. Lo que sentimos como ritmo son los **cambios visuales**, no los cortes de plano.
- La cobertura se mide solo contra los candidatos de los detectores: un corte que ninguno vea no está en la verdad (`cortes_no_detectados` queda vacío).
- 0 candidatos dudosos fue una señal débil: el etiquetador nunca dudó, y en dos casos la etiqueta es discutible.

**Pendiente de A1:** separar «corte del plano base» de «cambio visual» (cualquier overlay, tarjeta o pantalla que entra o sale), porque el ritmo percibido es el segundo.

### A1, segunda pasada: cambios visuales (2026-12-19)
Antigravity marcó `cambio_visual` y su `capa` (plano_base, pantalla, overlay, texto_titulo) en los 124 candidatos: 119 sí, 5 no, 0 dudosos. Un 0 en dudosos sigue siendo una señal débil. Una muestra de 8 candidatos de `allenvert2` (tarjetas, logos y capturas que entran y salen sobre una misma toma) fue consistente.

| Reel | Cambios visuales | Por minuto | Capas | Cortes de plano (base + pantalla) |
|---|---|---|---|---|
| allenvert | 16 | 14 | 5 base, 9 pantalla, 2 overlay | 14 |
| allenvert2 | 21 | 24 | 5 base, 16 overlay | 5 |
| thelondonfounder | 14 | 29 | 4 base, 6 pantalla, 2 overlay, 2 título | 10 |
| samjohncreates | 45 | 55 | 7 base, 33 pantalla, 3 overlay, 2 título | 40 |
| ref-F2NiNx3RZ | 23 | 34 | 6 base, 12 pantalla, 3 overlay, 2 título | 18 |

**Confirma E2:** en `allenvert2` los 21 cambios visuales coinciden con los «20 cortes» anotados a mano; solo 5 son cortes de plano.

**Lo que `medidas.py` ve de esos cambios:** 98 de 119 (82 %), pero solo 17 de 32 (53 %) de los que son overlay o título. Son justo los cambios que no mueven el plano de fondo, y son los que `medidas.py` pierde: en `allenvert2` ve 7 de 16 overlays. Cubrirlos requiere detectar apariciones de elementos encima de un fondo estable, no cortes (una medida por diferencia local dentro del cuadro, no global).
Límite: los candidatos salen de los detectores y de ffmpeg, así que un cambio que ninguno propuso no está en este recuento; la cifra es un máximo.

## 8. Resultados de A2 (subtítulos medidos por código, 2026-12-19)
**Qué no funcionó:** medir la banda del subtítulo con diferencias entre cuadros (ni el cambio en los tiempos de palabra, ni ese cambio contra tiempos al azar). Con video en movimiento cada reel tiene varios elementos sincronizados con las palabras (títulos de gancho, subtítulos) y el método agarra el más fuerte: en `thelondonfounder` encontró el título del gancho (y=0,26, que sí estaba anotado a 27 %), y en los reels de cortes rápidos la banda salía de alto 1,0. `hyperframes measure ink` tampoco sirve: ve cualquier cuadro con imagen como «tinta».

**Qué sí funciona:** el reconocimiento de texto de macOS (Vision, `tools/calidad/textos_vision.swift`), sin descargas. Da una caja por bloque de texto en cada cuadro (a 10 por segundo); el texto reconocido sale mal con fuentes estilizadas, pero las cajas son fiables. La capa `subtitulos` de `medidas.py` elige la banda donde más segmentos de texto distintos hay, y mide altura de caja, posición, palabras por subtítulo, duración y mayúsculas.

| Reel | y centro | alto a 1080 | palabras por subtítulo | duración mediana | Contra lo medido a mano |
|---|---|---|---|---|---|
| thelondonfounder | 0,652 | 79 px | 1,01 | 0,2 s | y 0,65, ≈86 px, una palabra, 0,23 s: coincide |
| allenvert | 0,577 | 76 px | 2,51 | 0,5 s | coincide con lo visto en los cuadros; sin medida a mano |
| samjohncreates | 0,485 | 22 px | 4,3 | 0,2 s | sin verificar (22 px parece pequeño para el subtítulo) |
| ref-F2NiNx3RZ | 0,400 | 108 px | 2,1 | 0,3 s | sin verificar |

**Límites:** solo uno de los cuatro tiene una medida independiente contra la que comparar; en dos la banda elegida puede no ser el subtítulo. Resolución temporal de 0,1 s. Todavía no se mide el color del texto ni si lleva caja de fondo, y solo funciona en macOS con swift. Falta la verdad de subtítulos (texto, inicio, fin, posición) para medir precisión, y la comparación del render de la pieza elegida contra el reel (±5 %).

### A2, segunda parte: verdad de subtítulos (2026-12-19)
Antigravity etiquetó 125 subtítulos medidos (25 por reel, repartidos) y 50 instantes de control (10 por reel), viendo cada cuadro con la caja roja. Es una verdad aproximada; Juan Pablo debe confirmar una muestra.

| Reel | Medidos que son subtítulo | Cajas que cubren el texto | Controles con subtítulo no medido |
|---|---|---|---|
| allenvert | 23 de 25 (92 %) | 17 de 23 | 10 de 10 |
| allenvert2 | 23 de 25 (92 %) | 21 de 23 | 10 de 10 |
| thelondonfounder | 25 de 25 (100 %) | 23 de 25 | 9 de 10 |
| samjohncreates | 8 de 25 (32 %) | 8 de 8 | 7 de 10 |
| ref-F2NiNx3RZ | 10 de 25 (40 %) | 7 de 10 | 9 de 10 |

**Hallazgos**
1. En reels de subtítulos limpios la medida funciona (92-100 %). En reels mezclados (capturas, menús, logos) la banda elegida mezcla subtítulos con texto de la interfaz: 32-40 %.
2. **Cobertura:** en 45 de 50 instantes de control sin segmento medido había un subtítulo visible. El reconocimiento pierde cuadros, así que el conteo y las duraciones son cotas, no valores exactos.
3. **Filtro por voz:** descartar los segmentos cuyo texto no se parece a lo que se dice en ese instante (±1 s, parecido de 0,6 o más con una palabra o dos seguidas) deja 99 % de precisión (74 de 75), conserva 83 % de los subtítulos reales y descarta 35 de 36 falsos. **Calculado sobre la misma muestra etiquetada: es optimista.** Se integró en la capa `subtitulos` (usa la transcripción de Whisper); además la banda se elige por los segmentos que coinciden con la voz.
4. Una coincidencia de tiempo con el inicio de una palabra (±0,45 s) no discrimina: las palabras se dicen cada 0,2 a 0,4 s.

**Con el filtro, sobre los reels completos:** `samjohncreates` pasa de banda 0,485 con cajas de 22 px a 0,522 con 60 px; `ref-F2NiNx3RZ` queda con 10 subtítulos. Sin medida independiente que lo confirme, salvo `thelondonfounder`.
**Pendiente:** confirmación de una persona, cobertura temporal (rellenar huecos de cuadros perdidos) y color del texto.

## 9. Resultados de la vía B1: subtítulos con parámetros (2026-12-19)
**Qué cambió.** Los 20 estilos de subtítulo del catálogo aceptan ahora tres parámetros comunes, sin reescribir ninguno y con valores por defecto que no cambian lo que se ve hoy: `subN` (palabras por subtítulo, antes fijo dentro de cada estilo), `subEsc` (escala) y `subCentro` (centro vertical, de 0 a 1; antes `arco` y `cine` tenían la altura fija en el código). La escala y el centro se aplican en el `style` de `#cap`, por lo que el horneado, que lee `#cap.style.cssText`, los recibe sin cambios.

**Receta.** Un bloque opcional `parametros.sub = {palabras, alto_px, centro}` (validado en `receta_esquema.py`). `aplicarReceta` calcula la escala dividiendo `alto_px` entre `calibracion.alto_px` del estilo elegido. `receta_desde_medidas.py` rellena el bloque desde la capa `subtitulos` de `medidas.json`.

**Calibración con el mismo medidor.** `tools/calidad/calibrar_subtitulos.mjs` dibuja cada estilo en un proyecto sintético, lo captura y mide la caja con `textos_vision.swift`, el mismo lector que mide los reels: así lo pedido y lo medido usan la misma regla. Alto a 1080 de ancho: `palabra-color` 50 px, `dinamico` 56, `cine` 61, `una-palabra` 78, `tech-bold` 75, `entorno` 118, `caption-kinetic-slam` 137, `caption-editorial-emphasis` 152 (los 20 en `catalogo.json`, campo `calibracion`).

**Verificación (solo con el Estudio de prueba, sin hornear):**
| Prueba | Pedido | Medido |
|---|---|---|
| tech-bold, escala | 1,5 | 1,48 |
| una-palabra, escala | 1,5 | 1,54 |
| cine, escala | 1,5 | 1,56 |
| centro (tres estilos) | 0,65 | 0,657 a 0,664 |
| receta con `parametros.sub` (una palabra, 80 px, centro 0,65) | 80 px | 88 px (+10 %), centro 0,652, una palabra |

**Límites.**
- El alto medido depende de las letras: una palabra sin letras altas («con») mide menos que «subtitulo». La calibración usa un texto con letras altas; por eso el caso de la receta queda 10 % por encima. En un reel real, la mediana de muchos subtítulos lo compensa, pero no está probado.
- No se verificó el horneado ni el render: se supone que los recibe porque lee el mismo `style`.
- Solo subtítulos: títulos, transiciones y efectos sobre la cara siguen sin parámetros. El color del texto tampoco.
- La suite con videos (anti-parpadeo) se corre al unir a `main`, no aquí.

## 10. Ciclo completo para subtítulos (2026-12-19): medir, proponer estilo, dibujar y comparar
Herramientas: `tools/medidas.py` (capa `subtitulos`), `tools/receta_desde_medidas.py` (propone estilo y parámetros), `tools/calidad/verificar_subtitulos.py` (dibuja la receta en el Estudio de prueba y compara con lo medido en el reel; solo macOS con swift y Chrome; no hornea).

**Resultado sobre los 5 reels** (los mismos con los que se calibró: no es una prueba independiente):

| Reel | Estilo propuesto | Elegido a mano | Alto | Centro | Palabras | Color | Veredicto |
|---|---|---|---|---|---|---|---|
| allenvert | palabra-pastilla | tech-bold | -6 % | ✓ | ✓ | ✓ | parecido |
| allenvert2 | una-palabra | una-palabra | 0 % | ✓ | ✓ | ✓ | parecido |
| thelondonfounder | palabra-color | palabra-color | -5 % | ✓ | ✓ | ✗ (azul del reel, rojo del estilo) | no parecido |
| samjohncreates | cine | palabra-gigante | +3 % | ✓ | ✓ | ✗ (distancia 123, umbral 120) | no parecido |
| ref-F2NiNx3RZ | dinamico | tech-bold | +6 % | ✓ | ✓ | ✗ (el estilo dibuja la palabra clave en amarillo; el reel, blanco) | no parecido |

- **Elección de estilo:** el estilo elegido a mano sale primero en 2 de 5 reels y entre los tres primeros en 3 de 5. Confianza «baja» en 4 de 5 (varios estilos empatados). Solo mira color del texto, mayúsculas, tamaño y palabras: fuente, sombra y caja no se miden, así que dos estilos parecidos quedan empatados.
- **Geometría:** alto dentro de ±6 %, centro dentro de 0,007 y palabras iguales en los 5. Esto es en parte por construcción (la escala se calcula con el mismo medidor que se compara), así que no mide parecido visual.
- **Color:** falla en 3 de 5. En `thelondonfounder` la pieza elegida acierta pero el color pedido no se aplica: `palabra-color` tiene un control de color que la receta todavía no rellena.

**Hallazgos y descartes**
1. **El alto de la caja del lector de texto depende de las letras** (con o sin ascendentes y descendentes): ±25 % entre palabras distintas. Calibrar con una sola palabra dio errores de +54 %, +47 % y +45 % en el ciclo; medir 6 palabras y tomar la mediana (como ya se hace en los reels) los llevó a ±6 %. Tolerancia fijada en ±30 %.
2. **El fondo del proyecto de prueba importa:** con gris medio, el alto medido varió 10-20 % entre corridas; con negro es reproducible. La calibración usa negro.
3. **Se descartó medir «caja de fondo»:** la heurística (color distinto del anillo y casi uniforme) marcó caja en estilos con sombra o brillo y no vio las pastillas reales; con un umbral estricto no marcó ninguna. No separa una pastilla de una sombra.
4. **Color del texto** sí es coherente en estilos simples; con texto oscuro sobre fondo claro sale algo más claro.

**Pendiente en subtítulos:** que la receta rellene los controles de color de los estilos que los tienen (`palabra-color`, `palabra-pastilla`, `palabra-gigante`), fuente y sombra, caja de fondo, y probar con reels que no se hayan usado para calibrar.

### B2 (reencuadrado): el color medido se aplica donde el estilo lo permite (2026-12-19)
**Por qué no se pasaron los 22 colores del catálogo a «roles».** Un valor por defecto expresado como rol (acento, texto…) depende de la paleta del video (`pal: hibrida`), así que cambiaría lo que se ve hoy y rompería la regla de conservación. Además no era lo que fallaba: el ciclo de subtítulos falló en color porque la receta no aplicaba el color medido a los estilos que sí lo permiten. La migración a roles queda para cuando una receta lo pida (el mecanismo `colores` de la receta v2 sigue disponible).

**Qué se hizo.** El catálogo declara `param_color_texto` en los 3 estilos con control de color (`palabra-pastilla`: `pptexto`; `palabra-gigante`: `gcolor`; `palabra-color`: `color`). `receta_desde_medidas.py` trata el color como ajustable en esos estilos (peso 0,05 en lugar de la distancia de color) y, si el estilo propuesto lo tiene, escribe el color medido en `piezas.tlf`. La verificación lee el color calculado del propio Estudio cuando el lector de texto no lo ve (azul oscuro sobre negro).

**Resultado sobre los 5 reels:** 4 de 5 parecidos (antes 2 de 5). Elección de estilo: el elegido a mano sale primero en 2 de 5 y entre los tres primeros en 4 de 5.
| Reel | Estilo propuesto | Color pedido → dibujado | Veredicto |
|---|---|---|---|
| allenvert | palabra-pastilla | #E5E2E1 → #E5E2E1 | parecido |
| allenvert2 | una-palabra | blanco | parecido |
| thelondonfounder | palabra-color | #0523E8 → #0523E8 | parecido |
| samjohncreates | palabra-pastilla | #B2A18A → #B2A18A | parecido |
| ref-F2NiNx3RZ | dinamico | blanco → amarillo (palabra clave) | no parecido |

**Límites.** En los estilos con control de color, el color dibujado es el pedido por construcción: no mide parecido visual. En `ref-F2NiNx3RZ` el estilo `dinamico` pinta la palabra clave de amarillo y no hay forma de apagarlo con un parámetro. Los 5 reels son los mismos con los que se calibró.

## 11. Resultados de A3, primera parte: títulos medidos por código (2026-12-19)
Capa `titulos` de `medidas.py`: texto grande (3 % de la altura o más) fuera de la banda de subtítulos, en pistas de cuadros seguidos con caja parecida (a 10 cuadros por segundo, con el reconocimiento de texto de macOS). Las líneas pegadas en vertical que terminan juntas se unen en un solo título. Mide inicio, fin, líneas, alto de línea a 1080, posición y tipo de entrada: `de_golpe`, `por_lineas` (cada línea entra por separado) o `progresiva` (el texto crece dentro de la línea).

**Validación (un solo caso con medida a mano):** el gancho de `thelondonfounder`. A mano: de 0,1 a 3,9 s, apilado, cada palabra entra al decirla, arriba (y≈27 %), letra de unos 160 px. Medido: de 0,1 a 3,7 s, un título de 5 líneas, entrada progresiva, primera línea a 0,31 de altura, alto de línea de 121 a 151 px (la caja del lector es más baja que el cuerpo de la letra). Coincide en tiempo, estructura y tipo de entrada.

**Lo que no funciona bien:**
- **Ruido:** devuelve 12 a 41 «títulos» por reel (`allenvert` 27, `samjohncreates` 38, `ref-F2NiNx3RZ` 41). La mayoría es texto de capturas, menús, logos y pantallas gráficas, no títulos. A diferencia de los subtítulos, no hay una señal tan limpia como la voz para filtrarlos.
- No mide la tipografía, el color ni el efecto de cada título.
- Una sola validación: no se sabe cuántos títulos reales de los otros reels se miden bien. Falta una verdad de terreno de títulos (inicio, fin, texto y posición), como la que hicimos para cortes y subtítulos.
- Falta parametrizar los estilos de título del catálogo (17) y el ciclo completo (proponer pieza, dibujar, comparar).

## 12. Verdad de títulos y filtro de ruido (2026-12-19)
Antigravity etiquetó 90 títulos medidos (hasta 25 por reel) y 50 instantes de control en los 5 reels (`tools/calidad/verdad_titulos.py`). Verdad aproximada, sin confirmar por una persona.

| Reel | Medidos que son título | Cajas que cubren el título | Controles con título no medido |
|---|---|---|---|
| allenvert | 16 de 24 (67 %) | 10 de 16 | 0 de 10 |
| allenvert2 | 1 de 12 (8 %) | 1 de 1 | 0 de 10 |
| thelondonfounder | 3 de 4 (75 %) | 0 de 3 | 0 de 10 |
| samjohncreates | 7 de 25 (28 %) | 2 de 7 | 6 de 10 |
| ref-F2NiNx3RZ | 17 de 25 (68 %) | 7 de 17 | 9 de 10 |
| Total | 44 de 90 (49 %) | 20 de 44 | 15 de 50 (30 %) |

**Hallazgos**
1. **Precisión del 49 %:** la mitad de lo medido como título es ruido (texto de capturas, menús, logos). En `allenvert2` (una sola toma con tarjetas y logos encima) casi todo lo medido es ruido, y es correcto que no haya títulos.
2. **Un filtro por ancho separa bien:** con la caja a menos de 0,3 del ancho del cuadro, solo 2 de 38 eran títulos (5 %); con 0,3 o más, 42 de 52 (81 %). Con ese filtro, sobre la misma muestra: precisión 81 % y se conserva el 95 % de los reales (42 de 44). **El umbral se eligió con estas mismas etiquetas, así que es optimista.** Ya está en `capa_titulos` (`ANCHO_MIN_TITULO`). El alto de línea también separa (85 % de títulos con 0,07 o más) pero no se usó. La voz no sirve aquí: un título no se parece a lo que se dice.
3. **Se escapan títulos:** en 15 de 50 controles había un título que no se midió, casi todos en `samjohncreates` (6 de 10) y `ref-F2NiNx3RZ` (9 de 10). Causa **sin verificar**; hipótesis: se excluye la banda de subtítulos (en `samjohncreates` está a mitad del cuadro, y la palabra gigante cae ahí), y no se miden los de menos de 0,5 s o de menos del 3 % de alto.
4. **Las cajas no se pueden juzgar con un solo cuadro:** en títulos que entran línea a línea o letra a letra (como el gancho de `thelondonfounder`), la caja es la unión final y a mitad del título cubre líneas que aún no se ven. «0 de 3 cajas correctas» en ese reel es un artefacto de cuándo se mira, no necesariamente un error del medidor. La verdad debería mirar un cuadro cercano al final de cada título.

**Pendiente en títulos:** causa de los títulos perdidos (resuelta en §13), parametrizar los estilos del catálogo y el ciclo de dibujar y comparar (hecho en §13).

## 13. Títulos: causa de los perdidos y ciclo completo del gancho (2026-12-19)
**Causa de los títulos perdidos (verificada):** de los 15 controles con título no medido, **13 estaban dentro de la banda de subtítulos** (±0,05 de altura), 1 era de menos del 3 % de alto y 1 no tenía texto reconocido. En `samjohncreates` y `ref-F2NiNx3RZ` son palabras grandes que aparecen una a una («THISSSSS», «the problem», «directly»): el mismo elemento que ya se mide como subtítulo (el estilo `palabra-gigante`). No es un fallo de detección sino una ambigüedad de categoría: texto grande palabra a palabra es subtítulo y título a la vez. Los «títulos perdidos» de la verdad eran subtítulos grandes.

**Qué se hizo.** Mismo patrón que los subtítulos: `titEsc` y `titCentro` (escala y centro vertical del título del gancho, comunes a los 16 estilos y por defecto sin efecto), bloque `parametros.title = {alto_px, centro, entrada, lineas}` en la receta (validado), y los 16 estilos calibrados con el mismo medidor (`calibrar_subtitulos.mjs --titulos`): alto de línea, líneas, centro y tipo de entrada (`de_golpe`, `por_lineas`, `progresiva`). `receta_desde_medidas.py` toma el gancho (el primer título que empieza antes de 2 s y dura 1 s o más), propone un estilo y escribe los parámetros. `verificar_titulos.py` lo dibuja y compara (alto ±30 %, centro ±0,06, mismo tipo de entrada; no compara líneas, fuente, color ni efecto).

**Entrada por estilo (medida dibujando):** `apilado` y `crece` por líneas; `nota` y `hw-title` y `texto-detras` progresiva; `dos-lineas` por líneas; los demás de golpe. En los reels, la entrada se clasifica con la misma regla (primero por líneas, luego progresiva).

| Reel | Título propuesto | A mano | Alto de línea | Centro | Entrada | Veredicto |
|---|---|---|---|---|---|---|
| thelondonfounder | dos-lineas (apilado, 2.º con empate de 0,005) | apilado | -6 % | ✓ | ✓ | parecido |
| allenvert | kicker-serif | paso-serif | -1 % | ✓ | ✓ | parecido |
| allenvert2 | nota | kicker-serif | +36 % ✗ | ✓ | ✓ | no parecido |
| ref-F2NiNx3RZ | hw-title | kicker-serif | -35 % ✗ | ✓ | ✓ | no parecido |
| samjohncreates | sin gancho medido | kicker-serif | — | — | — | — |

**Límites.** La elección solo distingue la forma de entrada: entre los 11 estilos de entrada «de golpe» es una moneda al aire (la fuente, el color y la caja no se miden). Dos de cuatro reels fallan en tamaño (±35 %), dentro del ruido que ya vimos en el alto de las cajas, y puede haber estilos donde la escala no se aplica por completo (no verificado). Los mismos reels de la calibración; un solo gancho con medida a mano (`thelondonfounder`).

## 14. A3: tipo de unión medido por código

`tools/medidas.py` ahora llena `cortes[].tipo_union` (origen `codigo`) con `clasificar_union`: corte_seco, empuje (con dirección), disuelto, destello (blanco o negro). Las uniones ambiguas quedan vacías (`no_medido`).

Cómo decide, sobre ±6 cuadros a 30 por segundo en gris: luminancia que sube o baja ≥35 respecto a los bordes = destello; un cuadro que domina a sus vecinos inmediatos (≥60 %) = corte seco; si no, desplazamiento por correlación de fase ≥4 % del cuadro = empuje; si no, disuelto.

Validación: 5 uniones sintéticas de ffmpeg (fade, slideleft, slideup, fadewhite, fadeblack) y un corte seco, todas bien (`prueba_medidas.py`, 65 comprobaciones). En reels reales solo comprobé a ojo una unión de allenvert (persona a pantalla gráfica: disuelto, correcto). Sin verdad de terreno etiquetada: precisión sin medir. Los umbrales (35, 0.6, 0.04) salen de sintéticos. `pantalla_grafica`, cortinas (wipe) y whip-pans quedan fuera: cortina cae en disuelto.
Pendiente: que `receta_desde_medidas.py` proponga la pieza `trans` con esto, y la curva de efectos de cara.

Propuesta de `trans` (`receta_desde_medidas.elegir_union`): si una unión que no es corte seco llega al 25 % de las uniones medidas (mínimo 3), esa es la firma del reel: disuelto o destello negro → fade-through, destello blanco → flash-through-white, empuje vertical → empuje-abajo, empuje horizontal → whip-pan-cut; si no, corte-limpio. Va en `propuestas.trans` con confianza y conteo. Umbral 25 % sin validar. Reels reales: swerikcodes y chrispathway salen corte-limpio; allenvert sale fade-through (5 de 6 uniones disueltas, pantallas gráficas), aunque el catálogo guarda de allenvert un empuje. Sin explicar: no sé si el empuje del catálogo es otra unión del mismo reel o si el clasificador falla ahí; falta revisarlo con la verdad de ese reel.

## 15. B4: el gancho ya no supone 4,6 s ni un video largo

`escena.js`: el gancho dura `HB = max(0,8, min(4,6, total − 0,3))` en vez de 0,3–4,6 s fijos; las palabras del gancho sin CV se toman dentro de esa ventana. Antes, en un video de 3 s el título del gancho terminaba en 4,6 s, fuera del video, en las 6 recetas (falla reproducida por la prueba nueva).
`adaptacion_receta.mjs`: dos escenarios nuevos (1 clip de 3 s y 8 clips de 4 s sin CV) y una comprobación de que ningún título termina fuera del video ni queda vacío. Los 8 clips sin CV ya pasaban: sin clip `cv` solo hay gancho (los títulos 2 y 3 y el cierre llevan texto del CV y se omiten, por diseño actual).
No cambia: los títulos 2 y 3 y el cierre siguen anclados al clip de CV (`rolCV()`); anclarlos a roles de clip sin CV exigiría decidir qué texto llevan, y los textos por defecto son del CV. Queda como decisión pendiente.

## 16. B5: prueba de adaptación ampliada y lo que encontró (2026-12-20)

`adaptacion_receta.mjs` ahora prueba 7 escenarios por receta (antes 3): 1 clip de 20 s, 4 clips, 1 clip de 3 s, 8 clips de 4 s sin CV, textos largos (gancho de 60 caracteres, títulos y cierre largos), textos de una palabra y pantalla. Además del encimado y la zona segura vertical, ahora mide que los títulos y subtítulos no se salgan del ancho de la pantalla y que ningún título termine fuera del video.

Encontró 6 fallos reales que NO se arreglaron en este paso; quedan en la lista `CONOCIDOS` del script (se avisan como «CONOCIDO», no rompen la suite, y si alguno empieza a pasar la prueba lo señala):
- **Textos largos con `kicker-serif`** (allenvert-camino, samjohncreates-motion, anywayjulia-100-dias): el título del gancho ocupa de 16 % a 94 % del alto, fuera de la zona segura (9 %–74 %). El texto largo no se ajusta.
- **`cta-negro`** (pikacodes-ia, con cualquier texto: el cierre usa `negL1`/`negL2`, no `ctaM`): el título llega a 105 % del ancho. Posible efecto de la fuente de respaldo en el navegador de prueba (Georgia en vez de Instrument Serif), sin verificar.

Quedan sin probar: 16:9 (el Estudio es solo 9:16) y la comparación visual contra la pieza original sobre gris. Arreglar los textos largos exige un ajuste automático del tamaño del texto al espacio disponible: decisión de diseño pendiente.

## 17. Ajuste automático del tamaño de los títulos largos (2026-12-20)

`cuadro.js` (después de aplicar `titEsc`/`titCentro`): si un título, en su tamaño natural, pasa de la zona segura (74 % del alto) o del ancho de la pantalla, se encoge con `scale` desde su borde superior hasta caber, con un mínimo de 50 %. Un título que ya cabe no cambia (`f` = 1), y un gancho con `titCentro` se deja como está. Se aplica a todos los títulos (gancho, 2, 3 y cierre); el MP4 sale del mismo cuadro, así que lo hereda.
Resultado en la prueba ampliada de la sección 16: los 6 fallos conocidos pasan (`CONOCIDOS` quedó vacío), incluido `cta-negro` (el 105 % de ancho se corrige igual, sin saber si era la fuente de respaldo).
Límites: si el texto es tan largo que a 50 % sigue sin caber, la prueba lo marcará; no se mide legibilidad (a 50 % un título de 52 px baja a 26 px). Subtítulos largos no se tocaron (la prueba de ancho de subtítulos no encontró fallos).

Corrección (2026-12-22): aplicado a todos los títulos, el ajuste encogía un estilo grande a propósito (`crece`: caso sam-letras-destello −30 %), que no se vio porque la suite se corrió con `--sin-videos`. Ahora solo aplica a `kicker-serif` y `cta-negro`.

## 18. Auditoría de precisión para sacar referencias (2026-12-22)

Fuente: etiquetas a mano de 10 reels (`referencias/lote-referentes/verdad/`) y los `medidas.json` guardados el 20-12. No se volvió a medir ni a etiquetar.

| Capa | Resultado | Qué tan confiable es la cifra |
|---|---|---|
| Cortes | precisión 61,7 %, cobertura 93,8 % (unión de dos detectores) | vigente |
| Tipo de unión | 122 de 162 (75 %); `pantalla_grafica` no se clasifica | vigente |
| Subtítulos | 100 de 150 segmentos ciertos (67 %) | vieja: las etiquetas salieron sin el filtro por voz; falta re-etiquetar |
| Subtítulos, pérdidas | 53 de 80 instantes «sin subtítulo» sí tenían uno; los datos guardados recuperan 13 de esos 53 | el detector pierde cobertura |
| Títulos | 32 de 89 ciertos (36 %) | vieja, misma causa |
| Sonido | vacío en 10 de 10 (no se corrió `--sonido`) | sin medir |

Huecos, por impacto:
1. No hay cifra actual de subtítulos ni títulos: re-etiquetar los 10 reels con las herramientas ya corregidas.
2. Cobertura de subtítulos: el detector busca una sola banda fija y pierde texto.
3. `michaeljaekim`: el filtro por voz deja cero subtítulos (transcripción de muy pocas palabras e idioma sin informar). El filtro debe desactivarse o avisar cuando la transcripción es pobre.
4. Solo se proponen `sub`, `title` y `trans`. `face`, `cv`, `cta`, `tarj`, `stk` y `sfx` se llenan a mano: ningún paso de visión clasifica piezas.
5. Calibración: 20 de 21 estilos de subtítulo y 16 de 17 títulos; ninguna transición, efecto, tarjeta, sticker ni cierre.
6. Uniones: 61,7 % de precisión en cortes significa que cerca de 4 de cada 10 candidatos sobran y ensucian ritmo y transición.
7. Las 6 recetas existentes no se han rehecho con las medidas nuevas.
