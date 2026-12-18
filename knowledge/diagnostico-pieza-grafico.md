# Diagnóstico técnico: pieza nueva «Gráfico»

Insumo de lectura para el spec de la pieza **Gráfico** (clip de video ya renderizado —`.webm` con transparencia o `.mp4` opaco, p. ej. en `tools/plantillas/graficos/*/`— anclado a `clip + palabra`, en 3 modos: pantalla completa opaca con voz de la toma, overlay transparente delante y detrás de la persona).

> Nota: `tools/plantillas/graficos/` no existe todavía en el repositorio (hoy `tools/plantillas/` solo contiene `tipos.json`, `lista-de-recursos.json`, `marcas.py`, `README.md` y dos ejemplos de recursos). Todo lo citado abajo corresponde a archivos reales verificados en el árbol actual.

---

## 1. Cómo arma hoy `armar_render.py` las capas de video/audio y el DOM horneado

### Capas actuales en `render/index.html`

- **Video de tomas**: `tools/armar_render.py:35-39` enlaza cada clip desde `videos/<slug>/assets/render-clips/<id>.mp4` a `render/assets/<id>.mp4` con `os.link`. Luego `tools/armar_render.py:175-177` genera un `<video id="v{i}" class="clip" src="assets/{id}.mp4" data-start="..." data-duration="..." data-track-index="0" data-has-audio="true" playsinline>` por toma, todos dentro de `<div id="face">` (`tools/armar_render.py:220-221`).
- **Audio (SFX)**: `tools/armar_render.py:66-74` copia cada sonido a `render/assets/sfx/` y emite `<audio id="sfx{i}" ... data-track-index="{2 + (i % 3)}">` (pistas `2`, `3` y `4`), ubicados directamente dentro de `#root`, fuera de `#st` (`tools/armar_render.py:228`). La pista `1` hoy no se usa.
- **DOM horneado (`render/bake.json`)**:
  - `tools/hornear.mjs:70-86` abre `estudio.html?cortado=1` en Chrome headless, ejecuta `tools/estudio/hornear.js` y escribe la `huella` en `render/bake.json`.
  - `tools/estudio/hornear.js:5-10` muestrea a 30 fps (`dt = 1/30`), llama `frame(true)` y guarda cada cambio de estado en `rec` leyendo 7 contenedores (`#cap`, `#ttl`, `#logo`, `#tarj`, `#recorte`, `#recurso`, `#stk`) más `cvw`/`cvi`/`dim`, `v.style.cssText`, `#inner` y `#vig`. También exporta `total`, `clips`, `cvw`, `titles`, `trans`, `sel` y `sfx`.
  - `tools/armar_render.py:81-104` agrupa intervalos idénticos con `segments(key)` y emite `<div id="s{n}" class="clip {cls}" data-start="..." data-duration="..." data-track-index="...">` con pistas fijas: `tarj: 4`, `cap: 5`, `ttl: 6`, `logo: 7`, `rec: 8`, `recurso: 9`, `stk: 10`.
- **Apilamiento (`z-index`) en `tools/armar_render.py:199-213, 224-225`**:
  - Base (sin `z-index`): `#inner` → `#face` (tomas `<video>`) y `#cvw` (`#cvi`).
  - `z-index: 3`: `#dim`, `#vig`.
  - `z-index: 5`: `.tarj`, `.recurso`.
  - `z-index: 6`: `.cap`, `.ttl`.
  - `z-index: 7`: `.recorte`, `.stk` (y `.logo` sin `z-index` en CSS de `armar_render.py:208`, aunque en `estudio.html:79` tiene `z-index:7`).
- **Animaciones GSAP**: `tools/armar_render.py:122-172` construye `tl` sobre `#cvw`, `#face`, `#inner` (`scale`), `#vig`, `#cvi` y `#dim`.

### ¿Cabe un `<video>` extra con `data-start`/`data-duration` y su propia pista/`z-index`?

**Sí cabe**, siempre que se emita **directamente en `armar_render.py`** (como `B["clips"]` en `tools/armar_render.py:175-177`) y **no** a través de `segments(key)` del DOM horneado (hornear un `<video>` como `innerHTML` cuadro a cuadro lo destruiría y recrearía).

- **Pistas (`data-track-index`)**: usar pistas dedicadas que no choquen con `0` (tomas) ni `2..10` (SFX y capas horneadas), p. ej. `11` para el gráfico y `12` para `persona.webm` en modo detrás. Así, en el modo **(a) pantalla completa opaca**, el `<video>` de la toma en pista `0` sigue reproduciéndose con `data-has-audio="true"` mientras el gráfico en pista `11` tapa la imagen sin cortar la voz (el gráfico debe llevar `muted` / `data-has-audio="false"` salvo que se decida mezclar su audio).
- **`z-index` por modo**:
  - **(a) Pantalla completa opaca**: `z-index: 4` (encima de `#inner`/`#dim`/`#vig`, debajo de subtítulos y títulos en `z-index: 6`; o `z-index: 8` si se quisiera tapar todo).
  - **(b) Overlay transparente delante**: `z-index: 5` (encima de la persona, debajo de subtítulos/títulos en `6`), o `z-index: 7` si debe ir por encima de títulos.
  - **(c) Detrás de la persona**: toma completa en `#face` (base) → gráfico en `z-index: 4` → `persona.webm` en `z-index: 5` (encima del gráfico y debajo de subtítulos/títulos en `6`, o `z-index: 7` si también debe tapar títulos como `.recorte`).
- **Huella (`tools/huella.mjs`)**: `tools/huella.mjs:13-25` ya hashea `videos/<slug>/estudio-seleccion.json` (línea 20), `videos/<slug>/estudio-data-cortado.json` (línea 21) y todos los `tools/estudio/*.js` de renderizado (línea 10). Guardar las instancias en `estudio-seleccion.json` invalida la huella automáticamente. **Brecha**: hoy la huella no incluye archivos de `tools/plantillas/graficos/` ni un eventual índice de `persona.webm`; si se reemplaza un archivo de gráfico sin cambiar `estudio-seleccion.json`, `huella.mjs` no lo detectaría a menos que se agregue ese índice a `ENTRADAS` (`tools/huella.mjs:13-25`).
- **Validación (`tools/validar.py`)**:
  - Límite de piezas (`tools/validar.py:16, 35-39`): cuenta `class="clip"` (`AVISO_PIEZAS = 600`, `MAX_PIEZAS = 1500`). Cada gráfico agrega solo **1** pieza (o **2** en modo detrás: gráfico + `persona.webm`), muy lejos del límite (a diferencia de la secuencia de PNG de `recorte.py`, que suma 30 piezas por segundo).
  - Archivos faltantes (`tools/validar.py:40-44`): valida automáticamente todo `src="..."` de `render/index.html` contra `render/`. Si `armar_render.py` copia o enlaza los gráficos a `render/assets/graficos/` y las personas a `render/assets/personas/`, `validar.py` ya los verifica sin cambios.
- **Horneado (`tools/estudio/hornear.js`)**: no se rompe. Basta con incluir en `out` (`tools/estudio/hornear.js:10`) la lista de gráficos ya resueltos a segundos (`graficos: [...]`), análogo a `clips`, `cvw` y `titles`, sin meter el `<video>` en el bucle `read()` de la línea 6.

---

## 2. Guardado en `estudio-seleccion.json` y vista previa en el Estudio

### Persistencia en `estudio-seleccion.json`

El Estudio inicializa su estado `st` desde `DEF` (`tools/estudio/nucleo.js:7-8, 26`), lo sobreescribe al cargar `/estudio-seleccion.json` (`tools/estudio/arranque.js:9`) y lo persiste vía `POST /api/save` en `autosave()` (`tools/estudio/nucleo.js:32`) y `save()` (`tools/estudio/salida.js:37`), que `tools/estudio/server.py:182, 191` escribe directo a `videos/<slug>/estudio-seleccion.json`.

Propuesta de campo en `DEF` y `estudio-seleccion.json`:

```json
"graficos": [
  {
    "id": "g1",
    "grafico": "flecha-crecimiento",
    "modo": "delante",
    "ancla": { "clip": "02", "palabra": "entrevistas", "desfase": 0.0 },
    "dur": 2.5
  }
]
```

- **Resolución del ancla (`clip + palabra + desfase`)**: en `rebuild()` (`tools/estudio/escena.js:24-39`), buscar el clip `c = CLIPS.find(x => x.id === g.ancla.clip)`, filtrar `WORDS` dentro de `[c.start, c.start + c.dur)` y ubicar la palabra con la misma normalización `nz = w => w[2].toLowerCase().replace(/[^a-záéíóúñ]/g, "")` que ya usan `TARJ` (`tools/estudio/cuadro.js:28`) y `CVW`/`CTA` (`tools/estudio/escena.js:29, 34`). El inicio queda `a = w0[0] + (g.ancla.desfase || 0)` y el fin `b = Math.min(c.start + c.dur, a + g.dur)` (o `Math.min(TOTAL, a + g.dur)` si se permite cruzar cortes). Conviene soportar opcionalmente `ocurrencia` (por defecto `0`) por si la palabra se repite en el mismo clip.
- **Servir archivos de gráficos en el Estudio**: hoy `tools/estudio/server.py:89-93` solo expone `/_estudio/*` (desde `tools/estudio/`). Para previsualizar `tools/plantillas/graficos/*/` sin copiarlos antes a `videos/<slug>/`, `server.py` necesitaría una ruta de solo lectura (p. ej. `/_graficos/<id>/<archivo>`) reutilizando el soporte de `Range` (`tools/estudio/server.py:98-121`) para que `<video>` pueda hacer `seek`.

### Vista previa en `frame()` y sincronización en `reproduccion.js`

- **DOM en `tools/estudio/estudio.html:73-79`**: añadir dos `<video>` reutilizables dentro de `#st` (ocultos por defecto con `display:none`, `muted`, `playsinline`, `preload="auto"`):
  - `#vg` para el gráfico activo.
  - `#vp` para `persona.webm` cuando `modo === "detras"`.
- **Actualización en `frame(force)` (`tools/estudio/cuadro.js:3-41`)**:
  - Buscar el gráfico activo `g` tal que `t >= g.a && t < g.b`.
  - Si no hay gráfico activo: ocultar `#vg` y `#vp` y pausarlos si estaban corriendo.
  - Si hay gráfico activo: ajustar `z-index` según `g.modo` (`4` en `opaco`/`detras`, `5` en `delante`), asignar `vg.src` solo cuando cambia `g.id`, y si `modo === "detras"` asignar `vp.src` y copiar `$("#inner").style.transform` a `#vp` (igual que hoy hace `#recorte` en `tools/estudio/cuadro.js:40`).
- **Sincronización con `tools/estudio/reproduccion.js` y `tools/estudio/arranque.js`**:
  - En `seek(t)` (`tools/estudio/reproduccion.js:7`) y cuando `frame(true)` corre en pausa: fijar `vg.currentTime = Math.max(0, t - g.a)` y, si aplica, `vp.currentTime = Math.max(0, t - clip.start)`.
  - En `tick()` (`tools/estudio/reproduccion.js:9`) con `playing === true`: si `#vg` está pausado dentro de `[g.a, g.b)`, llamar `vg.play()`; corregir `vg.currentTime` **solo** si `Math.abs(vg.currentTime - (t - g.a)) > 0.15` (evita re-seekear en cada `requestAnimationFrame`, lo que traba el decodificador). Mismo criterio para `#vp`.
  - En `pause()` (`tools/estudio/arranque.js:2`): pausar también `#vg` y `#vp`.
  - Durante `hornear.js` (`tools/estudio/hornear.js:5-8`), `#vg` y `#vp` pueden quedar en pausa y no necesitan decodificar cuadros si `armar_render.py` recibe los tiempos resueltos en `bake.json`.

---

## 3. Modo «detrás de la persona»: `persona.webm` por toma

### Qué existe hoy

`tools/recorte.py:1-42` ya usa `npx hyperframes remove-background corto.mp4 -o recorte.webm --json` (línea 32) sobre un tramo dentro de un solo clip a 30 fps y ancho `540px` por defecto (`tools/recorte.py:14, 19, 30-31`), pero luego convierte `recorte.webm` a una secuencia de PNG (`%04d.png`) en `videos/<slug>/recortes/<id>/` (línea 34) y descarta el `.webm`.

### Dónde y cuándo generarlo + caché por clip y firma

- **Herramienta**: script nuevo `tools/persona_recorte.py` (o extensión de `tools/recorte.py` con modo `--video`) que ejecute `npx hyperframes remove-background` sobre `videos/<slug>/assets/clips-cortados/<clip_id>.mp4` (o `proxy-cortado/` para vista previa) y conserve directamente el `.webm` resultante.
- **Ubicación**: `videos/<slug>/assets/personas/<clip_id>.webm` + manifiesto `videos/<slug>/assets/personas/index.json` (bajo `videos/`, ya ignorado por git según `tools/recorte.py:8`).
- **Cuándo generarlo**: bajo demanda (solo para los clips que tengan al menos un gráfico con `modo: "detras"` en `estudio-seleccion.json`), invocable manualmente y como paso condicional en `tools/video.sh` entre `2/5 Sincronizar clips` (`tools/video.sh:50-52`) y `3/5 Hornear` (`tools/video.sh:54-61`).
- **Caché por clip y firma**: reutilizar la `firma` por clip que ya calcula `tools/aplicar_cortes.py:12` (`sha256([c["dur"], cortes[id]])[:12]`) y guarda en `estudio-data-cortado.json` (`tools/aplicar_cortes.py:70`). Guardar `{firma, ancho, fps, dur}` en `assets/personas/index.json`. Si el archivo `.webm` existe y la `firma` (más `ancho`/`fps`) coincide, se omite el procesamiento.

### Coste en tiempo y espacio

- **Tiempo**: `tools/recorte.py:8` documenta **~0,08 s por cuadro con CoreML** a 30 fps (~2,4 s de cómputo por cada 1 s de video).
  - Toma de 10 s (300 cuadros): ~24 s.
  - Toma de 30 s (900 cuadros): ~72 s.
  - Si en lugar de la toma completa se recortara solo la ventana `[a, b]` del gráfico (p. ej. 3 s = 90 cuadros), baja a ~7,2 s, pero implica regenerar si se mueve el ancla o la duración.
- **Espacio en disco**: **no documentado** en el repositorio (`tools/recorte.py` borra el `.webm` temporal en `TemporaryDirectory` al terminar). Dependerá de la resolución (`540px` vs `1080px`) y duración del clip.

### Qué pasa al re-cortar

- `tools/aplicar_cortes.py:25-28` solo re-corta los clips cuya `firma` cambió; los demás conservan su `firma` y solo actualizan `start`.
- Con caché por `clip_id + firma`:
  - **Clips sin cambios**: su `persona.webm` sigue vigente; al hornear, el `data-start` se ajusta automáticamente con el nuevo `clip.start`.
  - **Clips re-cortados**: su `firma` cambia → `persona.webm` queda invalidado y debe regenerarse antes de renderizar. `tools/validar.py` debe comprobar que la `firma` en `assets/personas/index.json` coincida con la de `estudio-data-cortado.json` (análogo al chequeo de tamaño de clips en `tools/validar.py:49-54`).
  - **Palabra ancla eliminada por un corte**: `rebuild()` no encontrará `w0`; el gráfico debe quedar marcado como «ancla no encontrada» en el Estudio y generar aviso/error en `tools/validar.py`.

---

## 4. Archivos a tocar, ordenados en fases pequeñas

| Fase | Archivos | Qué hace | Riesgo | Verificación |
| :--- | :--- | :--- | :--- | :--- |
| **1. Contrato y catálogo** | `tools/plantillas/graficos/` (manifiesto/ejemplos), `tools/estudio/nucleo.js`, `tools/estudio/escena.js`, `tools/estudio/hornear.js` | Añade `graficos: []` a `DEF`, resuelve `ancla {clip, palabra, desfase}` en `rebuild()` y exporta los gráficos resueltos en `bake.json`. | Bajo (si `graficos` está vacío, no cambia ningún video existente). | `python3 tools/calidad/suite.py --sin-videos --rapida` + verificar que `bake.json` sin gráficos es idéntico. |
| **2. Render, huella y validación** | `tools/armar_render.py`, `tools/huella.mjs`, `tools/validar.py` | Emite `<video class="clip">` con pista dedicada (`11`/`12`) y `z-index` por modo; copia/enlaza assets a `render/assets/graficos/`; incluye manifiesto de gráficos en `huella.mjs`; valida anclas y firmas. | Medio (orden de `z-index` con `#inner`, `.cap`, `.ttl` y comportamiento de `hyperframes check`). | `python3 tools/calidad/suite.py --sin-videos --rapida` + `armar_render.py`, `validar.py` y `npx hyperframes check` en un video de prueba. |
| **3. Vista previa y UI del Estudio** | `tools/estudio/server.py`, `tools/estudio/estudio.html`, `tools/estudio/cuadro.js`, `tools/estudio/reproduccion.js`, `tools/estudio/arranque.js`, `tools/estudio/panel.js` | Sirve `/_graficos/*` con `Range`; añade `#vg` y `#vp` en `#st`; sincroniza en `frame()`, `seek()`, `tick()` y `pause()`; controles para agregar/editar gráficos en el panel. | Medio (sincronización de 2–3 `<video>` en navegador sin saltos ni fugas de audio). | `python3 tools/calidad/suite.py --sin-videos --rapida` + prueba manual de play/pause/seek en el Estudio. |
| **4. Modo «detrás de la persona»** | `tools/persona_recorte.py` (nuevo), `tools/video.sh`, `tools/validar.py`, `tools/huella.mjs` | Genera y cachea `assets/personas/<clip>.webm` con `npx hyperframes remove-background` y firma por clip; paso condicional en `video.sh`; validación de firma vigente. | Medio-Alto (tiempo de cómputo y composición de alfa VP9 en render real). | `python3 tools/calidad/suite.py --sin-videos --rapida` + render real corto (`hyperframes render`) verificando transparencia y alineación con `#inner`. |

---

## 5. Riesgos concretos

1. **Composición de `.webm` con canal alfa en `hyperframes render`**: no está verificado en este repositorio si `hyperframes render` compone `<video>` VP9 con canal alfa sin artefactos (bordes oscuros, premultiplicado o decodificación lenta). Conviene probarlo en un clip corto antes de construir toda la UI de la fase 3.
2. **Desalineación con efectos de cámara (`#inner`)**: en `tools/estudio/cuadro.js:20` y `tools/armar_render.py:140-144`, `#inner` aplica `scale(...)` (`push-in`, `encogimiento`). En modo «detrás de la persona», `persona.webm` debe recibir exactamente la misma transformación que `#face` (como hace `#recorte` en `cuadro.js:40`); si no, la silueta se despega del cuerpo.
3. **Audio no deseado en el gráfico**: un `.mp4`/`.webm` de gráfico puede traer pista de audio silenciosa o con sonido. En modo (a) la voz de la toma sigue activa en pista `0`; el `<video>` del gráfico debe emitirse sin audio (`muted` en Estudio y `data-has-audio="false"` en `armar_render.py`) salvo que se diseñe explícitamente soporte de audio por gráfico.
4. **Deriva y trabas en la vista previa del Estudio**: sincronizar `#v`, `#vg` y `#vp` en `tick()` (`tools/estudio/reproduccion.js:9`) puede causar tirones si los `.webm` no tienen keyframes frecuentes (`-g 30`) o si se fuerza `currentTime` en cada cuadro.
5. **Palabra ancla ambigua o borrada**: si la palabra aparece varias veces en el mismo clip o desaparece tras editar `cortes.json`, el gráfico cae en otro momento o desaparece en silencio si no se valida.
6. **Huella desactualizada por assets externos**: `tools/huella.mjs:13-25` no inspecciona `tools/plantillas/graficos/` ni `assets/personas/`. Reemplazar un `.webm` sin cambiar `estudio-seleccion.json` dejaría `bake.json` marcado como vigente aunque el asset haya cambiado.
7. **Fuga de datos del video a recetas propias**: `tools/receta_propia.py` filtra campos propios del video (`texts`, `clipText`) al guardar una receta (`tools/calidad/suite.py:53, 60`). Hay que asegurar que `graficos` también quede excluido de recetas propias porque sus anclas pertenecen a un video específico.
8. **Coste de `remove-background` en tomas largas**: a ~2,4 s de cómputo por segundo de video (`tools/recorte.py:8`), generar `persona.webm` para una toma completa de 40–60 s añade 1,5–2,5 min cada vez que cambia un corte en esa toma. Evaluar en el spec si conviene recortar solo la ventana `[a, b]` o la toma completa.
