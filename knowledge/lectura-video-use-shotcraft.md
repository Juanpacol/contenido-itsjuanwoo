# Lectura técnica: `browser-use/video-use` y `Vincentwei1021/video-shotcraft`

Lectura acotada en una sola pasada y solo lectura vía API de GitHub, sin clonar, instalar ni ejecutar código. Todas las referencias indican `archivo:línea` exactos.

> **Regla #5 de nuestro Estudio:** nuestro audio original (la voz) no se cambia ni se sube a la nube. En cada hallazgo y en la tabla final se indica si la idea respeta esta regla.

---

## Repo A: `browser-use/video-use`

### A1) Evaluación en cada unión de corte (qué mide y con qué umbral)

- **Inspección visual y de forma de onda por corte** (`SKILL.md:91-95`): la autoevaluación corre `timeline_view` sobre el **archivo renderizado** (no sobre las fuentes) en cada unión de corte con una ventana de **`±1.5 s`**. En cada imagen revisa:
  - Discontinuidad visual, destello (*flash*) o salto en el corte (`SKILL.md:92`).
  - Pico en la forma de onda (*waveform spike*) que indique un chasquido de audio escapado del fundido de 30 ms (`SKILL.md:93`).
  - Subtítulo tapado por un *overlay* — violación de Hard Rule 1 (`SKILL.md:94`).
  - *Overlay* desalineado o mostrando cuadros equivocados — violación de Hard Rule 4 (`SKILL.md:95`).
- **Muestreo global y duración** (`SKILL.md:97`): también muestrea los primeros 2 s, últimos 2 s y 2–3 puntos intermedios, y verifica con `ffprobe` que la duración coincida con el EDL.
- **Medición de audio y umbrales** (`SKILL.md:99`, `SKILL.md:279`):
  - Corre `ffmpeg -i out.mp4 -af ebur128=peak=true -f null -` para medir sonoridad integrada y *true peak* (objetivo de masterización en `SKILL.md:279`: **`-14 LUFS`** y *true peak* **`≤ -1 dBTP`**).
  - Mide RMS por sección (diálogo, solo música, cierre/*end card*); señala como fallo un *end card* **`15 dB`** por debajo del diálogo o efectos más fuertes que la voz (`SKILL.md:99`).
- **Tope de iteraciones y crítico** (`SKILL.md:101-103`): máximo **3 pasadas** de autoevaluación antes de escalar al usuario; para piezas publicables agrega un subagente crítico con archivo renderizado y EDL.
- **Relación con Regla #5:** **respeta la Regla #5** (todo es medición local sobre el render final; no sube la voz a la nube ni la altera, siempre que no se aplique `loudnorm` destructivo sobre la voz original).

### A2) Fundidos de audio en cada corte (duración exacta y por qué)

- **Duración exacta:** **`30 ms`** (`0.03 s`) de *fade-in* al inicio y *fade-out* al final de cada segmento (`SKILL.md:24`, Hard Rule 3):
  `afade=t=in:st=0:d=0.03,afade=t=out:st={dur-0.03}:d=0.03`
- **Por qué:** evitar chasquidos audibles (*audible pops*) en los límites de cada corte (`SKILL.md:24`, `SKILL.md:337`).
- **Relación con Regla #5:** **requiere cautela**; es local (no sube nada a la nube), pero aplica un microfundido de 30 ms sobre el audio en el borde del corte. Si la Regla #5 prohíbe cualquier procesamiento sobre la pista de voz original, solo sería aplicable a pistas auxiliares (música/SFX) o si se aprueba expresamente para evitar clics en uniones.

### A3) Memoria de sesión `project.md` (qué guarda y formato)

- **Ubicación y comportamiento** (`SKILL.md:45`, `SKILL.md:309-322`): vive en `<edit>/project.md`. Se agrega una sección al final en cada sesión (*append-only*). Al iniciar una sesión nueva, se lee si existe y se resume la última sesión en una frase antes de preguntar si se continúa (`SKILL.md:322`).
- **Formato exacto** (`SKILL.md:313-320`):
  ```markdown
  ## Session N — YYYY-MM-DD

  **Strategy:** one paragraph describing the approach
  **Decisions:** take choices, cuts, grades, animations + why
  **Reasoning log:** one-line rationale for non-obvious decisions
  **Outstanding:** deferred items
  ```
- **Relación con Regla #5:** **respeta la Regla #5** (solo texto local de bitácora).

### A4) Qué paso exige ElevenLabs o cualquier servicio de nube

- **Transcripción ASR palabra por palabra (verbatim)** (`SKILL.md:28-29`, `SKILL.md:62`, `SKILL.md:74-75`, `SKILL.md:331`):
  - Exige `ELEVENLABS_API_KEY` (en variable de entorno o `.env`, `SKILL.md:62`) para ejecutar `transcribe.py` / `transcribe_batch.py` contra **ElevenLabs Scribe** alojado en la nube (`SKILL.md:74-75`).
  - `SKILL.md:331` prohíbe correr Whisper local en CPU como antipatrón y obliga a usar Scribe en la nube (*"Use hosted Scribe"*).
- **Relación con Regla #5:** **VIOLA la Regla #5** (envía el audio original de la voz a un servicio externo en la nube). No aplicable en nuestro Estudio.

---

## Repo B: `Vincentwei1021/video-shotcraft`

### B1) Compensación de retardo de sonido (cuadros/ms, fuente y a qué se aplica)

- **Fórmula unificada** (`references/sound-design.md:108-110`):
  `Sequence.from = objetivo_pico_f − retardo_pico_fuente_f − offset_pista_salida_f` (cálculo en punto flotante; redondeo solo en el último paso).
- **Dos componentes y de dónde salen las cifras:**
  1. **Offset de pista de salida (por pipeline de render)** (`references/sound-design.md:112-138`, `references/music-beat-sync.md:227-240`):
     - Cifra documentada para Remotion 4.x + AAC 48 kHz en MP4: **`1.28 cuadros @ 30 fps`** (`0.0427 s` ≈ **`42.7 ms`**), equivalente a ~2048 muestras de *AAC encoder priming* (medido en `AiflPromo`: 2032 muestras en *click*, 2066 en *impact*; `references/sound-design.md:115-117, 152`).
     - **Fuente de la cifra:** medición empírica post-render extrayendo el audio del MP4 a WAV (`ffmpeg -i out/promo.mp4 -vn -acodec pcm_s16le`) y corriendo **correlación cruzada normalizada (`np.correlate`)** entre 2–3 SFX agudos originales (o el BGM original) y la pista renderizada (`references/sound-design.md:130-138`, `references/music-beat-sync.md:230-231`).
     - Aclaran que **no es una constante universal** (depende de versión de Remotion + codec + frecuencia de muestreo + contenedor; en un pipeline anterior midieron `4f ≈ 133 ms`, `references/sound-design.md:122-128`). Tras compensar, exigen residual **`≤ 0.5f`** (`references/sound-design.md:170`).
  2. **Retardo interno del pico de cada archivo de sonido** (`references/sound-design.md:140-145`):
     - Medido por archivo sobre la envolvente de energía (ejemplos reales: `brush-write` 2f, `paper-slide` 10f, `ink-char` 24f).
- **A qué se aplica:**
  - **Efectos (SFX):** sí, aplica ambos offsets en `sfxFrom` (`references/sound-design.md:154-156`).
  - **Música (BGM):** sí, aplica `OUTPUT_AUDIO_OFFSET_SEC` en `beatT(n)` manteniendo `SOURCE_BEAT0` intacto (`references/sound-design.md:166-168`, `references/music-beat-sync.md:236-240`).
  - **Voz:** **no documentado** (en `references/sound-design.md:29` solo menciona bajar el volumen del BGM cuando hay locución, sin aplicar esta fórmula de compensación a la voz).
- **Relación con Regla #5:** **respeta la Regla #5** (medición 100 % local y aplicada solo a SFX/BGM, sin tocar ni subir la voz original).

### B2) Estructura de una ficha de plano (*shot recipe card*): campos exactos

Verificada en `references/shots/camera/basic-3d-scene.md:1-41`:

- **Frontmatter YAML** (`basic-3d-scene.md:1-7`):
  - `name` — identificador único de la ficha.
  - `一句话` — resumen en una frase.
  - `适用` — casos de uso / cuándo aplicarla.
  - `时长` — duración típica (en segundos y cuadros).
  - `能量` — nivel de energía narrativa/visual.
- **Secciones del cuerpo Markdown:**
  - `## 意图` — intención narrativa/visual (`basic-3d-scene.md:9`).
  - `## 动效核心` — mecánica central de la animación (`basic-3d-scene.md:12`).
  - `## 参数表` — tabla de parámetros con columnas exactas `参数 | 典型值 | 调节手感` (parámetro | valor típico | criterio de ajuste) (`basic-3d-scene.md:21-30`).
  - `## 已知坑` — trampas conocidas y errores frecuentes (`basic-3d-scene.md:32`).
  - `## 参考实现` — ruta al demo TSX de referencia (`basic-3d-scene.md:39-41`).
- **Relación con Regla #5:** **respeta la Regla #5** (documentación local de planos visuales).

### B3) Sincronización con el pulso (*beat sync*)

Documentada en `SKILL.md:134-146` y `references/music-beat-sync.md:1-257`:

- **Música primero y precisión flotante** (`references/music-beat-sync.md:25-27`): si el video tiene BGM con pulso marcado, primero se analiza el ritmo y solo después se diseña el guion gráfico. Todo se guarda en segundos flotantes y se convierte a cuadros únicamente al entrar al render.
- **Ajuste de grilla por mínimos cuadrados** (`references/music-beat-sync.md:29-61`):
  - Corre `librosa.beat.beat_track` (en mezclas densas separa primero percusión con `librosa.effects.hpss` o Demucs), pero **no confía en el escalar `tempo`**; ajusta la recta `t_i = t0 + i * T` por mínimos cuadrados sobre los tiempos de pulso y exige residual **`≤ ±15 ms`** (`references/music-beat-sync.md:39-51`).
  - Resuelve ambigüedad `0.5x / 1x / 2x` evaluando qué grilla logra mayor cobertura de *kicks* en pulsos enteros (`references/music-beat-sync.md:53-56`).
- **Clasificación de percusión en 3 bandas** (`references/music-beat-sync.md:65-91`):
  - `kick` (`40–160 Hz`): impactos / *slam*.
  - `snare` (`150–500 Hz` cuerpo + `1–3 kHz` ataque): cortes, reemplazos o cambios de composición.
  - `hihat` (`6–14 kHz`): densidad de micro-movimientos.
- **Línea de tiempo por número de pulso** (`references/music-beat-sync.md:182-194`): expresa cortes y eventos con `beatT(n)` / `beatF(n)`, limita los impactos de pantalla completa a **`≤ 3`** por video con separación **`≥ 16` pulsos**, y deja los pulsos ordinarios en la capa de elementos.
- **Verificación post-render** (`references/music-beat-sync.md:198-225`): extrae el audio del MP4 final, vuelve a ajustar la grilla sobre la pista renderizada y mide el error de cada corte contra el pulso más cercano:
  - Ideal: **`≤ 1.5f`**.
  - Aceptable: **`≤ 3f`** (umbral perceptual).
  - Obligatorio corregir: **`> 3f`**.
  - Separa explícitamente error de análisis de audio (promedio `< 5 ms`, 90 % en `±15 ms`) del error de cuantización por FPS (`±16.7 ms` a 30 fps) (`references/music-beat-sync.md:198-207`).
- **Relación con Regla #5:** **respeta la Regla #5** (análisis 100 % local sobre el BGM; no toca ni sube la voz original).

---

## Lo que NO se verificó

- No se clonó, instaló ni ejecutó código de ninguno de los dos repositorios.
- En `browser-use/video-use`: no se leyeron los scripts en `helpers/` (`render.py`, `transcribe.py`, `timeline_view.py`, `grade.py`), `install.md` ni `skills/manim-video/`; todas las respuestas se basan únicamente en `SKILL.md`.
- En `Vincentwei1021/video-shotcraft`: solo se inspeccionó 1 ficha de plano (`references/shots/camera/basic-3d-scene.md`) de las 124 existentes; no se leyeron `references/pipeline.md`, `references/final-review.md`, `references/sfx-sourcing.md` ni los archivos TSX de `demos/`.

---

## Tabla resumen de aplicabilidad a nuestro Estudio

| idea | repo | archivo:línea | aplicable a nuestro Estudio (sí/no, por qué) |
|---|---|---|---|
| Autoevaluación visual + forma de onda en cada unión de corte (`±1.5 s`) y medición `ebur128`/RMS sobre el render final | `browser-use/video-use` | `SKILL.md:91-103`, `SKILL.md:279` | **Sí** — respeta Regla #5 (100 % local, solo inspección; no sube ni modifica la voz si se usa solo para medir). |
| Fundidos de audio de 30 ms (`afade`) en cada borde de corte | `browser-use/video-use` | `SKILL.md:24`, `SKILL.md:337` | **Parcial / No en voz sin excepción** — es local, pero altera 30 ms del audio en cada corte; aplicable a BGM/SFX, no a la voz original salvo excepción explícita a Regla #5. |
| Memoria de sesión `project.md` (*append-only* con Strategy / Decisions / Reasoning log / Outstanding) | `browser-use/video-use` | `SKILL.md:45`, `SKILL.md:309-322` | **Sí** — respeta Regla #5; trazabilidad liviana y útil entre sesiones. |
| Transcripción ASR palabra por palabra con ElevenLabs Scribe en la nube | `browser-use/video-use` | `SKILL.md:28-29`, `SKILL.md:62`, `SKILL.md:74-75`, `SKILL.md:331` | **No** — **viola Regla #5** al subir el audio original de la voz a un servicio de nube. |
| Compensación empírica de retardo de salida (AAC *priming* vía `np.correlate`) + pico interno de SFX | `Vincentwei1021/video-shotcraft` | `references/sound-design.md:101-170`, `references/music-beat-sync.md:227-244` | **Sí** — respeta Regla #5; 100 % local y se aplica a SFX y BGM sin tocar la voz original. |
| Ficha de plano (*shot recipe card*) con frontmatter (`name`, uso, duración, energía) + mecánica, tabla de parámetros y trampas conocidas | `Vincentwei1021/video-shotcraft` | `references/shots/camera/basic-3d-scene.md:1-41` | **Sí** — respeta Regla #5; formato claro para documentar planos reutilizables del Estudio. |
| Sincronización con el pulso (*beat sync*) por ajuste lineal `t0 + i*T`, 3 bandas de percusión y verificación post-render `≤ 3f` | `Vincentwei1021/video-shotcraft` | `SKILL.md:134-146`, `references/music-beat-sync.md:25-91`, `references/music-beat-sync.md:182-225` | **Sí** — respeta Regla #5; análisis local sobre el BGM que no altera ni sube la voz original. |
