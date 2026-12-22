# Lectura de repos de referencia: qué tomamos y qué no

Lectura de solo lectura (GitHub, sin instalar ni clonar) de cinco repos para el flujo de análisis de referentes y la receta v2. Cada decisión cita el archivo leído. Regla: nada que cambie o suba tu audio (no-negociables #5), nada que necesite cuenta o clave externa.

Estado: bloques 1 y 2 leídos por Claude; bloque 3 leído por Antigravity (informe completo en `knowledge/lectura-ffmpeg-skill.md`) y verificado por Claude contra el código; bloque 4 leído por Antigravity (informe en `knowledge/lectura-video-use-shotcraft.md`) y verificado por Claude en 4 puntos.

## Bloque 1 — rea-video (JuneYaooo/rea-video, Apache 2.0)

**Qué es:** desglosa un video plano a plano y entrega `VIDEO.md` (formato abierto por capas) y un informe. Cada «aspecto» es un módulo enchufable: `rea_video/aspects/` (`docs/dev/aspects.md`).

**Patrón que tomamos (`aspects.md`, `aspects/base.py`):** cada aspecto tiene cinco pasos: `measure` (código, por plano), campos de pregunta a un modelo de visión (`Field(clave, nombre, pregunta, prefer)`), `interpret`, `summarize` (valor evaluable más líneas de resumen) y `check` (comparación contra una respuesta de referencia). El campo `prefer` dice quién manda: `"measured"` (el código) o `"seen"` (la lectura por imagen). Agregar un aspecto nuevo no toca el resto del flujo.
→ Para nosotros: un aspecto por categoría o por tema de medición (cortes, subtítulos, sonido…), y cada dato dice si lo midió el código o lo vio el modelo. Es lo que faltaba para que la clasificación no sea texto libre.

**Medidas de edición que se pueden copiar** (`aspects/editing.py`), todas por código:
| Medida | Cómo la calcula |
|---|---|
| Cortes por minuto, duración media de plano | planos − 1 sobre la duración |
| Parte insertada | tiempo no cubierto por planos de cara a cámara (capturas, grabaciones, tarjetas) |
| Posiciones de cámara | firma de fondo de 6×10 celdas con el sujeto enmascarado; mismo lugar si la diferencia media es menor que 18 (de 0 a 255) |
| Salto de corte | dos planos seguidos, misma posición y misma escala |
| Corte con zoom (punch-in) | misma posición y sujeto 1,2 veces o más grande o pequeño |
| Cortes en pausas | parte de los cortes que caen en un hueco de la voz, con tolerancia de 0,25 s; 0,6 o más se lee como «cortar en la respiración» |
| Corte al ritmo | si el montaje cae en el pulso de la música |
→ Las dos últimas encajan con nuestra regla informativa de pausas entre palabras (pausa-entre-frases) y con `proponer_cortes.py`. Los umbrales 18 y 1,2 son de ellos: hay que medirlos en nuestros reels antes de usarlos.

**Vocabulario cerrado con forma canónica** (`aspects/vocab.py`): tamaño de plano, ángulo y movimiento de cámara tienen una lista fija, con una función `canon()` que lleva cualquier variante a una sola forma. → Lo adoptamos para la clasificación (etapa 3 del flujo).

**Qué cubre su desglose (README):** subtítulos con inicio, fin, color, contorno y entrada; stickers y su duración; cortes y pulso; música con BPM; efectos de sonido por momento; qué material hay que grabar tú. Es casi nuestra ficha de 5 partes.

**No tomamos:** el modelo de video en la nube (Gemini o Doubao). Solo se usaría con reels de referencia, nunca con tus videos. Sus respuestas de referencia de prueba fueron escritas por IA y no están revisadas por una persona (README).

**No leído:** la especificación de `VIDEO.md` en videomd.github.io, `aspects/fmt.py` a fondo, ni el resto de aspectos (`framing`, `camera`, `lighting`, `grade`).

## Bloque 2 — openmotion (nexu-io/openmotion)

**Qué es:** estudio de video por agentes que recrea un video de referencia con tu kit de marca. Su aporte útil es el formato, no el producto.

**Paquete de movimiento v0.2, borrador** (`docs/motion-package-spec.md`):
| Archivo | Contiene |
|---|---|
| `motion-package.json` | identidad, versiones, rutas de entrada, dependencias y un inventario de archivos con hash sha256, rol y licencia |
| `MOTION.md` | propósito y procedencia, referencia al diseño, marca y material, historia, movimiento y sonido, invariantes y entradas, revisión |
| `DESIGN.md` | identidad visual y tokens |
| `SKILL.md` (opcional) | procedimiento de uso |
| `inputs.schema.json` (opcional) | qué se puede reemplazar |
| `presets/`, `previews/`, `evidence/` | variantes, resultados reales y verificaciones |
Reglas que valen oro para una receta: el diseño es dueño de los valores visuales y el movimiento es dueño del tiempo («una referencia a un token no autoriza a redefinirlo»); el tiempo en cuadros declara los fps y el de segundos se rotula; separa lo observado de lo propuesto; lo que sobrevive a una variante (invariantes) va aparte de lo que cambia; `version` del contenido y `specVersion` del formato son independientes; nada se descarga de forma implícita; Un paquete «no puede describir una receta como probada» si no lo fue.

**Ficha de entrada** (`library/ENTRY_TEMPLATE.md`): nombre y tipo, estado (referencia, borrador o ejemplo editable), propósito, entrada, entradas editables, ejemplo con referencia y variante a los mismos tiempos, procedencia, licencia por material (código, fuentes, imágenes, música y metraje pueden tener licencias distintas) y verificación con límites conocidos.

**Un `MOTION.md` de ejemplo** (`examples/reference-reveal/MOTION.md`): una tabla «tiempo | decisión que se conserva | contenido de este corte», una sección «segundo corte» que dice qué dos campos cambiar, y comprobaciones a tiempos concretos.

**Comparación con la receta v2 (ya en main):**
| openmotion | nuestra receta v2 | Falta |
|---|---|---|
| diseño separado del movimiento | `piezas`/`colores` y `tiempos` | ya separado, falta la capa de marca |
| invariantes frente a variables | sin equivalente | **agregar:** qué sobrevive a otro video |
| procedencia y licencias | `creador`, `link`, `fecha` | **agregar:** licencia por material |
| observado frente a propuesto | `medidas` y `no_medido` | **agregar:** marcar cada dato |
| inventario con hash | sin equivalente | no hace falta aún |
| tabla de tiempo, decisión y contenido | `reglas` en texto libre | **agregar:** tabla por tramo |

**No tomamos:** la app de escritorio, la biblioteca en la nube y el MCP en la nube.

**No leído:** `packages/motion-package/schema.json`, la especificación completa del bloque 8, ni los 300 archivos `motion.md` del catálogo (solo se listaron).

## Bloque 3 — ffmpeg-skill (kajisho5/ffmpeg-skill, MIT)

Informe técnico completo, con archivo y línea: `knowledge/lectura-ffmpeg-skill.md` (lo escribió Antigravity). Claude comprobó contra el código del repo: zonas seguras (`_platforms.py`), destello de un cuadro (12,0), primer cuadro plano (desviación menor que 4,0), huecos de audio (-80 dB) y cuadros congelados (0,5 s). **No comprobado:** los valores por defecto de `scenes.py` (8,0 de puntaje, razón 3,0, escena mínima de 1,0 s).

**Qué tomamos para el chequeo del MP4 final** (solo lectura, no toca el audio):
| Comprobación | Umbral del repo |
|---|---|
| Códec, formato de píxel `yuv420p`, SDR frente a HDR, 1080 de lado corto, hasta 60 fps, cuadros a velocidad variable | tabla por plataforma (`_platforms.py`) |
| Cuadros negros | 0,1 s mínimo; aviso si pasa del 10 % de la duración |
| Cuadros congelados | 0,5 s mínimo; aviso si pasa de 3 s o del 30 % |
| Huecos de audio en uniones | entre 20 ms y 1 s, bajo -80 dBFS |
| Destellos de un cuadro | salto de 12 o más en entrada y salida |
| Primer cuadro plano | desviación de luma menor que 4,0 |
| Tiempos de cuadro repetidos o con huecos | paso mayor que 1,5 veces el usual |
Patrón útil: los límites de duración y peso de cada red son «guía» (aviso) y solo fallan si los pides tú. Cada comprobación devuelve `{check, status, value, expected, fix, kind, basis}`.

**Hallazgo para nuestra zona segura:** el repo usa por plataforma el borde cubierto por la interfaz: Reels arriba 13 %, abajo 22 %, izquierda 6 %, derecha 17 %; TikTok 12,5 / 22 / 6 / 17; Shorts 15 / 22 / 5 / 15. Nuestra regla (`reglas-edicion.json`) usa 9 % arriba y 74 % de alto (o sea 26 % abajo) y no mira los lados. Arriba somos 4 puntos más permisivos que Reels, abajo 4 más estrictos, y no cuidamos la derecha (17 %, donde van los botones). Son cifras de terceros y las interfaces cambian: no se modifican sin medirlas en una captura real de Reels.

**No tomamos:** sonoridad y pico real (`loudnorm`, -14 LUFS): chocan con #5 salvo como lectura informativa sin fallo. Tampoco su `silence.py`, que recorta audio.

## Bloque 4 — video-use y video-shotcraft

Informe con archivo y línea: `knowledge/lectura-video-use-shotcraft.md` (Antigravity). Claude comprobó contra los archivos: el fundido de 30 ms (`video-use/SKILL.md:24`), la autoevaluación en cada unión (`:91-93`), la orden de usar Scribe en la nube en vez de Whisper local (`:331`), la cifra de 1,28 cuadros (`video-shotcraft/references/sound-design.md:116,152`) y las claves de la ficha de plano. **No leído:** los `helpers/*.py` de video-use, 123 de las 124 fichas de plano, `pipeline.md`, `final-review.md` y los demos.

**video-use (MIT)**
- **Tomar:** la autoevaluación sobre el archivo renderizado, no sobre las fuentes: en cada unión, una ventana de ±1,5 s con imagen y onda, buscando saltos visuales, picos de onda, subtítulos tapados y overlays desalineados; muestras de los primeros y últimos 2 s; duración con ffprobe; tope de 3 pasadas antes de volver contigo. Es la «vista compuesta por corte» que se propuso.
- **Tomar:** `project.md`, una bitácora de solo agregar por sesión con Estrategia, Decisiones, Registro de razones y Pendientes. Es liviana y sirve entre sesiones.
- **Descartar:** la transcripción con ElevenLabs Scribe, que sube tu voz a la nube (viola #5). Nosotros usamos Whisper local, y su `SKILL.md:331` lo prohíbe en CPU: no es argumento para cambiarlo.
- **Con cuidado:** su fundido de 30 ms en cada borde de corte altera 30 ms del audio. Solo sobre música y efectos; sobre tu voz necesita tu decisión expresa. Su paso de masterización con `loudnorm` a -14 LUFS sobre la mezcla final también choca con #5.

**video-shotcraft (Apache 2.0)**
- **Tomar con medición propia:** compensar el retardo de salida y el pico interno de cada efecto: `inicio = pico_objetivo − retardo_pico_del_archivo − retardo_de_salida`. El 1,28 cuadros a 30 fps es de su cadena (Remotion con AAC), no una constante: hay que medir la nuestra (HyperFrames) con correlación cruzada entre el efecto original y el audio renderizado, y exigir un residual de 0,5 cuadros o menos. Solo efectos y música, no la voz.
- **Tomar:** la sincronización con el pulso: ajuste lineal `t0 + i·T` con residual de ±15 ms, grilla de 3 bandas (bombo, caja, platillo), tope de 3 impactos de pantalla completa por video y verificación en el render final (error de 1,5 cuadros o menos ideal, más de 3 obligatorio corregir).
- **Tomar como modelo:** la ficha de plano: `name`, resumen en una frase, cuándo se usa, duración, energía; y secciones intención, mecánica central, tabla de parámetros (parámetro, valor típico, cómo ajustarlo), trampas conocidas y referencia de implementación. Las claves están en chino. La «tabla de parámetros» y las «trampas conocidas» le faltan a nuestro catálogo.

## Decisiones (provisionales, tras cerrar los 4 bloques)
| Idea | De | Decisión |
|---|---|---|
| Un aspecto por tema, con medir, preguntar, resumir y comprobar | rea-video | **Tomar** para el flujo de análisis |
| Cada dato marca si lo midió el código o lo vio el modelo | rea-video | **Tomar** |
| Vocabularios cerrados con forma canónica | rea-video | **Tomar** |
| Medidas de edición (cortes en pausas, salto de corte y zoom, posiciones) | rea-video | **Adaptar** tras medir los umbrales en nuestros reels |
| Invariantes, procedencia, licencia y tabla por tramo en la receta | openmotion | **Adaptar** como campos de la receta v3 |
| Chequeo del MP4 final (negros, congelados, huecos de audio, destellos, primer cuadro, tiempos) | ffmpeg-skill | **Tomar** como herramienta de solo lectura, con umbrales de ellos como punto de partida |
| Comparar nuestra zona segura con la de Reels (13/22/6/17) | ffmpeg-skill | **Decidir con una captura real**, no por la cifra de un tercero |
| Límites de duración y peso como «guía» | ffmpeg-skill | **Tomar** el patrón aviso y no fallo |
| Autoevaluación del render por unión, con imagen y onda (±1,5 s) | video-use | **Tomar** junto con el chequeo del MP4 final |
| Bitácora `project.md` por sesión | video-use | **Tomar** (ya tenemos `correcciones.md`: unificar o enlazar) |
| Compensar el retardo de salida y el pico de cada efecto | video-shotcraft | **Medir primero** en nuestra cadena; solo efectos y música |
| Sincronizar con el pulso (ajuste lineal, 3 bandas, verificación) | video-shotcraft | **Adaptar** para música y efectos |
| Ficha de plano con tabla de parámetros y trampas conocidas | video-shotcraft | **Tomar** como formato de las piezas del catálogo |
| Fundido de 30 ms en cortes; `loudnorm` final; transcripción en la nube | video-use | **Descartar** para tu voz (#5) |
| Modelo de video en la nube | rea-video | **Descartar** para tus videos |
| App y biblioteca en la nube | openmotion | **Descartar** |
