# Lectura técnica de `kajisho5/ffmpeg-skill`

Lectura acotada (solo lectura vía `gh api`, sin clonar ni ejecutar código) del repositorio público `https://github.com/kajisho5/ffmpeg-skill`.

**Archivos revisados:** `SKILL.md`, `scripts/_contract.py` (esquema de salida y `input_schema`), `scripts/_review.py`, `scripts/_review.html`, `scripts/_platforms.py`, `scripts/check.py`, `scripts/look.py`, `scripts/scenes.py`, `scripts/probe.py`, `scripts/silence.py` y `scripts/_common/probe.py`.

---

## 1. ¿Qué comprueba exactamente el chequeo del MP4 final (`check.py`) y con qué umbrales numéricos?

`scripts/check.py` valida el archivo final contra la tabla única de destinos en `scripts/_platforms.py` (`PLATFORMS`). Sin `--platform`, asume `youtube` y degrada las filas de juicio (`JUDGEMENT`) de `FAIL` a `WARN` (`scripts/check.py:539-541, 609, 621-622`).

### Comprobaciones de formato y plataforma (siempre activas)
- **Códec de video (`video codec`):** verifica `v["codec"] in spec["codecs"]` (`scripts/check.py:671-673`). Por ejemplo, para `reels`, `tiktok` y `shorts` permite `h264`/`hevc`; para `x` y `linkedin` solo `h264` (`scripts/_platforms.py:87, 100, 111, 155, 166`).
- **Perfil de códec (`profile`):** **no se comprueba** en `check.py` (solo aparece en `_SIG_FIELDS` de `scripts/_common/probe.py:1502-1504` para comparar streams en uniones `-c copy`).
- **Formato de píxel (`pixel format`):** en `reels`, `tiktok`, `x`, `linkedin` y `facebook` exige exactamente `yuv420p` (8-bit 4:2:0); cualquier otro valor es `FAIL` (`scripts/check.py:674-677`).
- **Color (`colour`):** si `sdr_only=True` (TikTok, Reels, X, LinkedIn, Facebook) y el video es BT.2020/HDR → `FAIL` (`scripts/check.py:678-680`). Si tiene matriz BT.601 (`smpte170m`, `bt470bg`) o etiquetas distintas a `bt709/bt709` → `WARN` (`scripts/check.py:682-702`).
- **Aspecto (`aspect`), resolución (`resolution`), FPS (`fps`) y VFR (`vfr`):**
  - `aspect`: compara relación mostrada (con rotación y SAR) con tolerancia `< 0.02` (`scripts/check.py:232-237, 650-659`).
  - `resolution`: lado corto `>= min_height` (`1080` en Reels/TikTok/Shorts; `720` en YouTube/X/LinkedIn/Facebook), si no → `WARN` (`scripts/check.py:660-662`, `scripts/_platforms.py:86-176`).
  - `fps`: `<= fps_max + 0.01` (`fps_max = 60`), si no → `FAIL` (`scripts/check.py:663-669`).
  - `vfr`: si `variable_frame_rate_suspected` → `WARN` (`scripts/check.py:670`).
- **Duración (`duration`) y tamaño (`file size`):** los límites de tabla (`max_duration`, `max_bytes`, fechados en `UPLOAD_LIMITS_AS_OF = "2026-10-30"`) son `basis: "guidance"` (máximo `WARN`, nunca `FAIL`); solo pasan a `FAIL` si el usuario pasa `--max-duration` o `--max-mb` (`scripts/check.py:612-628, 637-647, 706-711`, `scripts/_platforms.py:73`).
- **Audio presente / silencioso, tasa de muestreo y sonoridad:**
  - Si el pico total de audio es `<= -50.0 dBFS` (`SILENT_PEAK_DBFS`, `scripts/_common/probe.py:1254`), marca `audio` como `FAIL` (si hay meta de LUFS) o `WARN` (`scripts/check.py:751-758, 768-769, 798-802`).
  - `sample rate`: `WARN` si no es `44100` o `48000` Hz (`scripts/check.py:760-761`).
  - `loudness` y `true peak` (omitibles con `--no-loudness`): mide con `loudnorm=I=-14:TP=-1:LRA=11:print_format=json` (`scripts/check.py:67-82`); compara contra `-14 ± 2.0 LUFS` (Reels/TikTok/Shorts/YouTube) y `<= -1.0 dBTP + 0.1 dB` (`TP_TOLERANCE_DB = 0.1`, `scripts/_platforms.py:65, 88, 101, 112`).
- **Subtítulos (`subtitles`):** informativo (`WARN` si no hay pista de subtítulos blandos o si falta etiqueta de idioma; `scripts/check.py:733-746`).

### Comprobaciones de contenido (`--content`, opt-in)
Ejecuta un pase combinado de `blackdetect + freezedetect + silencedetect`, un pase solo audio para `dropouts`, un pase solo video para `flashes`, un cuadro para `first frame` y lectura de paquetes para `frame timing` (`scripts/check.py:808-874`, `scripts/_common/probe.py:1256-1435`):

- **Cuadros negros (`black`):** `blackdetect=d=0.1:pix_th=0.10` (`CONTENT_MIN_SPAN = 0.1 s`, `CONTENT_BLACK_PIX_TH = 0.10`, `scripts/_common/probe.py:1257-1258, 1294`). Sobre la fracción de duración total: `WARN > 10%` (`BLACK_WARN = 0.10`), `FAIL >= 95%` (`BLACK_FAIL = 0.95`, `scripts/check.py:86, 820-825`).
- **Cuadros congelados (`frozen`):** `freezedetect=n=-60dB:d=0.5` (`CONTENT_FREEZE_NOISE = "-60dB"`, `CONTENT_FREEZE_MIN = 0.5 s`, `scripts/_common/probe.py:1259-1260, 1295`). Sobre el tramo congelado más largo: `WARN > max(3.0 s, 30% de la duración)` (`FROZEN_WARN_S = 3.0`, `FROZEN_WARN_SHARE = 0.30`), `FAIL >= 95%` de la duración (`FROZEN_FAIL = 0.95`, `scripts/check.py:87-88, 826-832`).
- **Silencio prolongado (`silence`):** `silencedetect=noise=-50dB:d=0.5` (`SILENT_PEAK_DBFS = -50.0`, `CONTENT_SILENCE_MIN = 0.5 s`, `scripts/_common/probe.py:1254, 1261, 1297`). Sobre la fracción de duración: `WARN > 50%` (`SILENCE_WARN = 0.50`), `FAIL >= 95%` (`SILENCE_FAIL = 0.95`, `scripts/check.py:89, 861-866`).
- **Huecos de audio en uniones (`dropouts`):** pase solo audio con `apad=pad_dur=2` y `silencedetect=noise=-80dB:d=0.02` (`CONTENT_DROPOUT_DB = -80.0`, `CONTENT_DROPOUT_MIN = 0.02 s`, `CONTENT_DROPOUT_MAX = 1.0 s`, `CONTENT_DROPOUT_EDGE = 0.05 s`, `CONTENT_DROPOUT_PAD = 2.0 s`, `scripts/_common/probe.py:1266-1269, 1332-1357`). Cualquier hueco entre `20 ms` y `1 s` alejado más de `50 ms` de los extremos genera `WARN` (`scripts/check.py:867-874`). **Nota sobre clics de audio:** `check.py` **no** detecta clics/pops por discontinuidad de onda en uniones; únicamente `silence.py` advierte cortes cerca de sonido (`cut_warnings`, cuando el RMS en `±50 ms` está dentro de `10 dB` del `--threshold`, `scripts/silence.py:910-925`, `scripts/_contract.py:848-849`).
- **Destellos de un cuadro (`flashes`):** escala el video a `64x36` en `gray16le`, calcula `|f[n] - f[n-1]|` con `tblend=all_mode=difference` y `|f[n] - f[n-2]|` con dos `tmix` (`scripts/_common/probe.py:1275-1278, 1360-1404`). Marca el cuadro `i` si los saltos de entrada y salida son `>= 12.0` (`CONTENT_FLASH_JUMP = 12.0` en escala 0-255) y la diferencia entre vecinos `i-1` e `i+1` es `<= 0.25 * min(into, out)` (`CONTENT_FLASH_RETURN = 0.25`). Cualquier destello genera `WARN` (`scripts/check.py:846-858`).
- **Primer cuadro (`first frame`):** decodifica el cuadro 0 a `64x36` en escala de grises y calcula media y desviación estándar (`pstdev`) de luma 0-255 (`scripts/_common/probe.py:1277, 1423-1434`). Si `spread < 4.0` (`CONTENT_FLAT_STD = 4.0`) → `WARN` (`scripts/check.py:834-845`).
- **Tiempos de cuadro (`frame timing`):** lee `pts_time` de paquetes sin decodificar y calcula el paso mediano (`usual`). Paso `<= 1e-6 s` (tiempo repetido) → `FAIL`; paso `> 1.5 * usual` (hueco de cuadros) → `WARN` (`scripts/check.py:462-485, 859-860`).

### Otras comprobaciones opt-in de `check.py`
- `--levels bt709|ebu-r103`: `FAIL` si algún cuadro supera `--levels-tolerance` (`1.0%`, `scripts/check.py:92, 240-271`).
- `--compare REF`: `similarity` con SSIM/PSNR; `WARN` si SSIM medio `< COMPARE_SSIM_WARN` (`0.98`, `scripts/check.py:510-512, 880-912`).
- `--expect-changed` / `--expect-audio-changed` / `--expect-identity`: verifica que solo hayan cambiado las regiones/tramos declarados y que `size:mtime_ns` coincida (`scripts/check.py:286-459, 920-936`).

---

## 2. ¿Cómo se dibuja la zona segura de la plataforma en la página de revisión y con qué porcentajes?

1. **Fuente única de porcentajes (`scripts/_platforms.py:51-52, 81-217`):**
   - **TikTok (`tiktok`):** superior `12.5%` (`0.125`), inferior `22%` (`0.22`), izquierda `6%` (`0.06`), derecha `17%` (`0.17`) (`scripts/_platforms.py:91`).
   - **Instagram Reels (`reels`):** superior `13%` (`0.13`), inferior `22%` (`0.22`), izquierda `6%` (`0.06`), derecha `17%` (`0.17`) (`scripts/_platforms.py:102`).
   - **YouTube Shorts (`shorts`):** superior `15%` (`0.15`), inferior `22%` (`0.22`), izquierda `5%` (`0.05`), derecha `15%` (`0.15`) (`scripts/_platforms.py:113`).
   - **Destinos horizontales/feed (`youtube`, `youtube-hdr`, `youtube-av1`, `x`, `linkedin`, `facebook`, `broadcast`):** `_SAFE_5` = `5%` en los cuatro bordes (`0.05`) (`scripts/_platforms.py:51, 124-202`).
   - **Audio / custom (`podcast`, `custom`):** `0%` (`_NO_SAFE`, `scripts/_platforms.py:52, 190, 213`).
2. **Inyección desde Python (`scripts/_review.py:249, 255`):** `_review.py` extrae `"safe": {k: v["safe"] for k, v in PLATFORMS.items() if v.get("safe")}` y lo incrusta en `_review.html` reemplazando `/*DATA*/`.
3. **Dibujo en el navegador (`scripts/_review.html:78, 83, 230, 482-486, 504-508`):**
   - Convierte cada diccionario a arreglo `[top*100, right*100, bottom*100, left*100]` (`scripts/_review.html:230`).
   - En `safeBox()` (`scripts/_review.html:482-486`), si el visor es vertical (`isPhone()`), usa `D.safe[S.platform]`; si es horizontal, usa `[5, 5, 5, 5]` (Title Safe).
   - Superpone **cuatro `<span class="zone">`** (`position: absolute; background: var(--safe); opacity: 0.3; z-index: 1`) cubriendo los cuatro bordes (top, bottom, right y left sin solapar esquinas) y **un `<span class="safe">`** interior con borde punteado `1.5px dashed var(--safe)` (`z-index: 2`).
   - El usuario puede cambiar de plataforma y elegir el color de `--safe` (por defecto `#17d16a`, `scripts/_review.html:367, 587-592`).
4. **Referencia paralela en `look.py --safe` (`scripts/look.py:283-305`):** cuando se previsualiza como PNG, dibuja las mismas fracciones con `drawbox` en rojo (`red@0.35` arriba/abajo, `red@0.20` izquierda/derecha).

---

## 3. ¿Cómo detecta cortes (`scenes.py`) y con qué umbral?

`scripts/scenes.py:261` delega en `detect_scenes()` (`scripts/_common/probe.py:1440-1494`):

1. **Filtro FFmpeg:** ejecuta `scale=320:-2,scdet=threshold=0,metadata=print:file=-` sobre el primer stream de video (`scripts/_common/probe.py:1448-1449`) para obtener el puntaje `lavfi.scd.score` de cada cuadro sin descartar cuadros estáticos.
2. **Umbrales y filtrado de picos (`scripts/scenes.py:182-184`, `scripts/_common/probe.py:1477-1493`):**
   - **Puntaje mínimo (`--threshold`):** `8.0` por defecto (escala `0..100`). Descarta cuadros con `sc < threshold`.
   - **Razón contra vecindario (`--ratio`):** `3.0` por defecto. Calcula la mediana `med` de los `±12` cuadros vecinos (`w = 12`) y exige `sc >= ratio * max(med, 0.5)`. Esto descarta movimiento sostenido o paneos rápidos.
   - **Máximo local:** exige que el cuadro sea el máximo dentro de `±2` cuadros (`scripts/_common/probe.py:1487-1488`).
   - **Duración mínima de escena (`--min-scene`):** `1.0 s` por defecto. Ignora cortes a menos de `min_len` del corte anterior y elimina el último corte si queda a menos de `min_len` del final (`scripts/_common/probe.py:1490-1493`).

---

## 4. ¿Qué formato JSON devuelve cada comprobación?

Según `scripts/_contract.py:768-865` y la implementación de cada script:

- **Envoltura común (`emit()`, `scripts/_contract.py:790-805`):** `status` (`"completed"`), `output` (ruta o `null`), `wrote`, `dry_run`, `commands`, `probe`, `output_identity`, `encoder`, `hw`, `encode`, `preview`, `plan`, `verified`, `lossless`, `verification[]`, `unverified[]`, `source_carry`, `diagnostics`.
- **`check.py` (`scripts/check.py:960-973`, `scripts/_contract.py:807-814`):** añade `platform`, `ok` (`bool`), `failed` (`int`), `warnings` (`int`), `checks` (lista de `{check, status: PASS|WARN|FAIL, value, expected, fix, reason, kind: format|judgement, basis: requirement|guidance}`), y opcionalmente `input_identity`, `notes`, `levels`, `change_scope`, `audio_change_scope`. Si `failed > 0`, sale con código `1` y `kind: "verification"`.
- **`probe.py` (`scripts/probe.py:139`, `scripts/_contract.py:771-789`):** devuelve un objeto (o arreglo si hay varios archivos) sin la envoltura `emit()`: `file`, `format`, `dry_run`, `duration`, `size_bytes`, `video`, `audio`, `timecode`, `chapters`, `subtitle_stream_details`, `start_time`, `bitrate`, `subtitle_streams`, `data_streams`, `stream_counts`, `tags`, `audio_streams`, y opcionalmente `keyframes` (`--keyframes-near`) y `levels` (`--analyze`).
- **`look.py` (`scripts/look.py:466-467`, `scripts/_contract.py:861-864`):** envoltura `emit()` más `outputs` (lista de PNGs), y opcionalmente `ink` (`{tiles: [...]}` o `{frames: [...]}` con `{has_ink, bbox, ink_fraction, row_bands}`), `guides` y `comparisons`.
- **`scenes.py` (`scripts/scenes.py:297-355, 454-457`, `scripts/_contract.py:834-841`):** `file`, `duration`, `scene_count`, `scenes` (`[{index, start, end, duration, audio_rms, audio_peak}]`), `audio_peaks` (`[{time, rms}]`), y según flags: `audio_only`, `shots`, `audio_peaks_db`, `speech`, `beats`, `beat_grid`, `highlights`, `highlights_total`, `highlights_rank_by`, `sheet` (o `find` con `--find`). Con `--json` usa `emit()`.
- **`silence.py` (`scripts/silence.py:815-856, 954-958, 988`, `scripts/_contract.py:842-856`):** `silences` (`[[start, end]]`), `keep` (`[[start, end]]`), `input_duration`, `kept_duration`, `removed_seconds`, `margins` (`{lead, tail}`), `cut_points`, `cut_warnings`, `silence_kinds`, `silence_breakdown`, y según flags: `hint`, `speech_aware`, `filler`, `removed_seconds_total`, `silence_positions`, `sentence`, `timemap`, `audition`.

---

## Lo que NO se verificó

- No se leyeron `docs/contract.md`, `mcp/server.py`, `references/gotchas.md`, `scripts/export.py`, `scripts/cut.py` ni `scripts/join.py`.
- No se ejecutó ningún script ni se probó el comportamiento real con FFmpeg local (lectura estrictamente estática).
- No se verificó el detalle interno de `input_schema()` en `scripts/_contract.py:381-647` más allá de su estructura general y uso en `_review.py:250`.

---

## Tabla resumen y aplicabilidad a nuestro Estudio

*(Bajo nuestras reglas no negociables: #5 mantener el audio original —sin proponer `loudnorm`, `denoise` ni compresor—, #1 nada falso, #2 cara y contenido a pantalla completa, #4 jump cuts sin cortar frases a la mitad.)*

| comprobación | umbral | archivo:línea | aplicable a nuestro Estudio (sí/no, por qué) |
|---|---|---|---|
| Códec de video (`video codec`) | `h264`/`hevc` en Reels/TikTok/Shorts | `scripts/check.py:671-673`, `scripts/_platforms.py:87,100,111` | **Sí**: asegura compatibilidad de publicación del MP4 final sin tocar el audio. |
| Perfil de códec (`profile`) | No documentado / no comprobado en `check.py` | `scripts/check.py:671-677` | **No (no existe allí)**: si lo necesitamos (p. ej. High/Main), tendríamos que implementarlo aparte. |
| Formato de píxel (`pixel format`) | `yuv420p` exacto (Reels/TikTok/X/LinkedIn/FB) | `scripts/check.py:674-677` | **Sí**: evita rechazos en iOS/QuickTime y apps móviles. |
| Color / HDR (`colour`) | `sdr_only=True` en Reels/TikTok; `WARN` si BT.601 | `scripts/check.py:678-702` | **Sí**: previene videos lavados en redes que esperan SDR BT.709. |
| Aspecto, resolución, FPS y VFR | Tolerancia aspecto `<0.02`; lado corto `>=1080`; `fps<=60.01`; VFR `WARN` | `scripts/check.py:235,650-670` | **Sí**: útil como control técnico de entrega 9:16 1080×1920 CFR. |
| Duración y peso (`duration`, `file size`) | Tabla plataforma = `WARN` (`guidance`); flags propios = `FAIL` | `scripts/check.py:612-647,706-711` | **Sí**: buen patrón para no fallar por límites cambiantes de redes. |
| Audio presente / silencioso | Pico `<= -50.0 dBFS` → `FAIL`/`WARN` | `scripts/_common/probe.py:1254`, `scripts/check.py:751-769` | **Sí (solo diagnóstico)**: detecta renders mudos sin modificar el audio original (cumple regla #5). |
| Sonoridad y true peak (`loudness`, `true peak`) | `-14 ± 2.0 LUFS`; `<= -1.0 dBTP + 0.1 dB` | `scripts/_platforms.py:65,88,101`, `scripts/check.py:765-797` | **No para corrección**: por regla #5 no aplicamos `loudnorm` ni compresor al audio original; como mucho serviría solo de lectura informativa si se desactiva el `FAIL`. |
| Cuadros negros (`black`) | `pix_th=0.10`, `d=0.1s`; `WARN >10%`, `FAIL >=95%` | `scripts/_common/probe.py:1257-1258`, `scripts/check.py:86,820-825` | **Sí**: atrapa fallos de render o clips faltantes en el MP4 final. |
| Cuadros congelados (`frozen`) | `n=-60dB`, `d=0.5s`; `WARN >max(3s, 30%)`, `FAIL >=95%` | `scripts/_common/probe.py:1259-1260`, `scripts/check.py:87-88,826-832` | **Sí**: detecta frames trabados (teniendo cuidado con tarjetas estáticas intencionales). |
| Silencio prolongado (`silence`) | `-50 dBFS`, `d=0.5s`; `WARN >50%`, `FAIL >=95%` | `scripts/_common/probe.py:1254,1261`, `scripts/check.py:89,861-866` | **Sí (solo diagnóstico)**: alerta renders casi mudos sin alterar el audio. |
| Huecos de audio en uniones (`dropouts`) | `<= -80 dBFS`, `20 ms` a `1 s`, `>50 ms` de bordes → `WARN` | `scripts/_common/probe.py:1266-1269,1332-1357`, `scripts/check.py:867-874` | **Sí**: muy útil para detectar pérdida de audio en jump cuts y uniones sin procesar el audio. |
| Destellos de un cuadro (`flashes`) | Salto `>=12.0` (0-255 en `64x36`), retorno `<=0.25` → `WARN` | `scripts/_common/probe.py:1275-1278,1360-1404`, `scripts/check.py:846-858` | **Sí**: detecta cuadros sueltos en cortes/uniones antes de entregar. |
| Primer cuadro plano (`first frame`) | `pstdev < 4.0` (luma 0-255 en `64x36`) → `WARN` | `scripts/_common/probe.py:1277,1423-1434`, `scripts/check.py:834-845` | **Sí**: útil para asegurar que el gancho visual arranque con imagen y no en negro. |
| Tiempos de cuadro (`frame timing`) | Repetido `<=1e-6s` (`FAIL`); hueco `>1.5 * usual` (`WARN`) | `scripts/check.py:462-485` | **Sí**: chequeo barato (sin decodificar) contra cuadros duplicados o perdidos. |
| Zona segura en página de revisión | Reels `13/22/6/17%`, TikTok `12.5/22/6/17%`, Shorts `15/22/5/15%`, Feed `5%` | `scripts/_platforms.py:51,91,102,113`, `scripts/_review.html:482-486` | **Sí**: ideal para validar que subtítulos y texto gancho no queden bajo la UI de Reels/TikTok/Shorts. |
| Detección de cortes (`scenes`) | `scdet >= 8.0`, `>= 3.0 * max(mediana ±12, 0.5)`, máx local `±2`, `min_scene >= 1.0s` | `scripts/scenes.py:182-184`, `scripts/_common/probe.py:1477-1493` | **Sí**: sirve para verificar ritmo de cortes (nuestro estilo busca cortes cada 1–2 s). |
