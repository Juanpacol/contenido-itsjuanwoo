# Diagnóstico: por qué la línea de edición del Estudio no permite agregar, quitar ni mover piezas sueltas

## Resumen ejecutivo

Hoy la línea de tiempo del Estudio (`#tl`) es una **barra de navegación y de cortes de video**, no un editor multipista de piezas. La razón de fondo es estructural: el estado del Estudio (`st` en `tools/estudio/nucleo.js`) y el archivo guardado (`videos/<slug>/estudio-seleccion.json`) **no guardan una lista de piezas con tiempo** (`[inicio, fin, tipo, contenido]`), sino **un estilo global por categoría** (`sub`, `title`, `trans`, `stk`, `tarj`, `sfx`, `cv`, `face`, `cta`, etc.). A partir de esos estilos globales, `rebuild()` (`tools/estudio/escena.js`) calcula automáticamente las ventanas de tiempo (`TITLES`, `CVW`, `TRANS`, `CARDS`) usando reglas fijas por clip y por palabras de la transcripción.

La única excepción parcial que ya existe es `st.tlf.momentos` para las transiciones de pantalla completa (`panel.js:29,88-90` y `nucleo.js:24-25`), que demuestra que el pipeline de horneado (`hornear.mjs` → `hornear.js` → `armar_render.py`) ya soporta tiempos personalizados sin tocar `armar_render.py`, siempre que `frame()` y `eventosSonido()` los lean.

---

## 1. Qué permite hoy la línea de tiempo (con `archivo:línea`)

La barra vive en `<div id="tlw"><canvas id="tl" height="92"></canvas>` (`tools/estudio/estudio.html:91-92`) y tiene dos capas de comportamiento:

### A. Dibujo base y clic simple (`tools/estudio/cuadro.js`)
- **Qué dibuja (`tools/estudio/cuadro.js:45-51`):**
  - Fondo alternado por clip y nombre de clip (`CLIPS`, línea 46).
  - Barras grises de palabras de la transcripción (`WORDS`, línea 47).
  - Barras rosas de títulos (`TITLES`, `y=128`, altura `14`, línea 48).
  - Barras verdes de ventanas del CV (`CVW`, `y=148`, altura `14`, línea 49).
  - Rombos amarillos de transiciones (`TRANS`, `y=164..184`, línea 50).
  - Guarda todo como bitmap estático (`tlImg = cx.getImageData(...)`, línea 51) y encima solo redibuja la línea roja del cabezal (`drawPH`, línea 52).
- **Interacción base (`tools/estudio/cuadro.js:53`):** `cv.onclick` solo hace `seek(...)` al segundo donde se hizo clic.
- **No dibuja ni expone:** subtítulos individuales, stickers, sonidos (`eventosSonido()`), tarjetas de evidencia (`CARDS`) ni recursos (`RECS`).

### B. Mejoras de navegación y cortes (`tools/estudio/linea.js`, cargada desde `cortes.js`)
`tools/estudio/linea.js:42` anula `cv.onclick = null` y añade:
- **Arrastrar para recorrer (scrubbing):** `pointerdown` / `pointermove` / `pointerup` llaman `seek(s.t)` (`tools/estudio/linea.js:32,43-53`).
- **Imán a inicio de palabra:** pega el cursor al inicio de la palabra más cercana dentro de `8 px`; `Alt` desactiva el imán (`tools/estudio/linea.js:19-24`).
- **Etiqueta flotante (tooltip):** muestra tiempo, `id` del clip y palabra bajo el cursor (`tools/estudio/linea.js:26-30`).
- **Zoom horizontal y barra de botones:** `－`, `＋`, `Ver todo` y `Ctrl+rueda`, con scroll horizontal (`tools/estudio/linea.js:13,56-60`).
- **Cortes de video con `Shift + arrastrar`:** marca un tramo dentro de un clip, lo ajusta a bordes de palabra (`rangoCorte`, líneas 35-41) y llama `alternar()` para quitar o devolver ese tramo en `cortes.json` (líneas 45, 48, 51), más botones de deshacer/rehacer/guardar cortes (`linea.js:13`).

### C. Controles externos a la barra (`tools/estudio/arranque.js` y `tools/estudio/panel.js`)
- Saltar a marcador anterior/siguiente (`#pm`, `#nm`) sobre `MARKS` (`tools/estudio/arranque.js:4`).
- Avanzar/retroceder `1s` (`#b1`, `#f1`, flechas izquierda/derecha) y reproducir/pausar (`Space`, `#pp`) (`tools/estudio/arranque.js:3,7`).
- En `tools/estudio/panel.js:29,88-90`, solo para transiciones con `ajustes.momentos` (`esPantalla()`), hay botones `+ Aquí`, `▶` y `✕` que editan `st.tlf.momentos`.

**Lo que NO existe en la línea de tiempo:** ningún hit-testing por pista (`y`), selección de bloque, clic derecho, botón de borrar, arrastrar extremos ni arrastrar bloques para moverlos en el tiempo. Todo lo dibujado en `#tl` es una imagen plana (`ImageData`).

---

## 2. Por qué no deja agregar ni quitar piezas sueltas

Sí: **el modelo de datos guarda casi exclusivamente «estilo por categoría» y no «piezas con tiempo»**. Esto se ve en toda la cadena:

### A. El estado `st` y `videos/<slug>/estudio-seleccion.json`
- `DEF` en `tools/estudio/nucleo.js:7-8` define solo claves globales por categoría:
  - Estilos únicos (string): `sub`, `base`, `title`, `trans`, `cv`, `color`, `stk`, `pal`, `cta`, `tarj`, `logos`.
  - Posiciones globales (número): `subY`, `titleY`.
  - Listas de toggles globales (array de ids, sin tiempos): `face`, `sfx`, `recurso`.
  - Mapas de textos y overrides: `texts` (8 campos fijos: `hookM/A`, `t2k/m/a`, `t3k/m/a`), `clipText` (texto por clip), `sfxMap` (archivo por rol de sonido), `tlf` (parámetros numéricos/color de `catalogo.json`, donde solo `tlf.momentos` guarda tiempos para transiciones de pantalla completa).
- `autosave()` (`tools/estudio/nucleo.js:32` y redefinido en `tools/estudio/panel.js:4-8`) y `save()` (`tools/estudio/salida.js:37`) envían `st` tal cual a `POST /api/save`, que `tools/estudio/server.py:182,191` escribe directamente en `videos/<slug>/estudio-seleccion.json`.
- Al recargar, `tools/estudio/arranque.js:9` mezcla `estudio-seleccion.json` sobre `DEF`.
- Las recetas (`aplicarReceta` en `tools/estudio/escena.js:8` y `aplicarRecetaPropia` en `tools/estudio/panel.js:33`) sobrescriben esas mismas claves globales por categoría.

### B. Los tiempos se calculan por reglas fijas, no por instancias editables
- **Títulos (`TITLES`):** `tools/estudio/escena.js:32-36` genera siempre hasta 4 títulos hardcodeados por índice de clip (`0.3..4.6` gancho, `c2.start+0.3..+3.6`, `c3.start+0.2..+3.1`, y CTA en `c4`). No se puede añadir un 5.º título ni borrar uno individual.
- **CV en pantalla (`CVW`):** `tools/estudio/escena.js:29-31` detecta palabras clave de `REG` dentro de `CLIPS[2]` y construye ventanas automáticamente.
- **Transiciones (`TRANS`):** `tools/estudio/escena.js:37` las fija en `CLIPS.slice(1).map(c=>c.start)` más entradas/salidas de `CVW`. (Solo `ccMom()` en `nucleo.js:24` permite lista manual en `st.tlf.momentos` cuando `esPantalla()` es verdadero.)
- **Stickers:** `tools/estudio/cuadro.js:25` los acopla directamente a la existencia de un título activo (`T && sk.length`), sin tiempos propios.
- **Tarjetas de evidencia (`CARDS`):** `tools/estudio/cuadro.js:28` las genera desde `tarjetas.json` ancladas a una sola palabra (`TARJ.palabra`) dentro de `CLIPS[1]`.
- **Subtítulos:** `tools/estudio/cuadro.js:33-34` se renderizan para toda palabra en `WORDS` (salvo excepciones fijas como `T.hook`, `ccAt(t)`, `cta-comentario` o `cta-negro`). No hay forma de apagar subtítulos en un rango manual.
- **Sonidos:** `tools/estudio/salida.js:8-19` (`eventosSonido()`) deriva cada sonido automáticamente a partir de `TRANS`, `TITLES`, `CVW`, `CARDS`, `WORDS` y los toggles globales en `st.sfx`. No existe una lista de sonidos colocados a mano.

### C. Cómo lo consumen `hornear.mjs`, `hornear.js` y `armar_render.py`
Aquí hay una buena noticia arquitectónica:
- `tools/hornear.mjs:80` ejecuta `tools/estudio/hornear.js` dentro de Chrome headless sobre `estudio.html?cortado=1`.
- `tools/estudio/hornear.js:6-10` **no interpreta recetas ni estilos**: recorre el video a 30 fps (`dt = 1/30`), llama `frame(true)` y graba el DOM resultante de `#cap`, `#ttl`, `#logo`, `#tarj`, `#recorte`, `#recurso`, `#stk`, `#cvw`, `#cvi`, `#dim`, `v`, `#inner`, `#vig`, más `sfx: eventosSonido()`, y lo guarda en `render/bake.json`.
- `tools/armar_render.py:66-74,97-104` convierte los cambios de DOM de `bake.json` en `<div class="clip ...">` y los pares `[t, k]` de `B["sfx"]` en `<audio ...>`.
- **Conclusión clave:** `hornear.mjs` y `armar_render.py` **ya son agnósticos al origen de las piezas**. Si el Estudio muestra u oculta una pieza en `frame(true)` y la refleja en `eventosSonido()`, el horneado y el render final la reproducen automáticamente.

---

## 3. Cambios mínimos para agregar/quitar/mover piezas sin romper horneado, huella ni `validar.py`

Ordenados de menor a mayor esfuerzo:

### Nivel 1 (esfuerzo bajo): Overrides en `st` (sin tocar `armar_render.py`, `hornear.mjs`, `huella.mjs` ni `validar.py`)
1. **Ampliar `DEF` en `tools/estudio/nucleo.js:7-8`** con una clave opcional en `st`, por ejemplo `st.linea` (por defecto `{ocultos: [], agregados: [], movidos: {}}`), donde:
   - `ocultos`: lista de ids deterministas de piezas automáticas que Juan Pablo apagó (ej. `"ttl:1"`, `"trans:12.40"`, `"sfx:pop@4.20"`, `"sub:10.0-14.5"`).
   - `agregados`: lista de piezas sueltas con tiempo: `{id, tipo: "ttl"|"stk"|"sfx"|"trans"|"tarj", a, b, estilo, datos}`.
   - `movidos`: mapa `{id: {a, b}}` para reubicar o recortar piezas automáticas.
   - Gracias a `panel.js:6` (`if (!(k in j) && JSON.stringify(stc[k]) === JSON.stringify(DEF[k])) delete stc[k]`), los videos viejos sin `st.linea` **no cambian su huella ni se marcan como modificados**.
2. **Filtrar/mezclar en `escena.js`, `cuadro.js` y `salida.js`:**
   - En `tools/estudio/escena.js:32-38` (`rebuild()`): asignar id estable a cada entrada de `TITLES`, `CVW`, `TRANS`; aplicar `movidos`, filtrar `ocultos` y concatenar `agregados` de esos tipos.
   - En `tools/estudio/cuadro.js:23-35` (`frame()`): respetar rangos de subtítulos silenciados (`ocultos`) y renderizar stickers/tarjetas/títulos agregados en `[a, b)` usando los mismos `PIEZAS.*` y estilos del catálogo.
   - En `tools/estudio/salida.js:8-19` (`eventosSonido()`): filtrar sonidos ocultos y agregar los `tipo: "sfx"` de `st.linea.agregados` (siempre usando ids existentes en `catalogo.json -> sonidos`, para que `armar_render.py:68` encuentre el archivo y `validar.py:40-44` verifique que existe).
3. **Compatibilidad automática con el pipeline:**
   - `tools/huella.mjs:13-25` ya incluye `videos/${slug}/estudio-seleccion.json`, `nucleo.js`, `escena.js`, `cuadro.js` y `salida.js`: cualquier cambio en `st.linea` invalida la huella automáticamente y exige re-hornear.
   - `tools/hornear.mjs` y `tools/estudio/hornear.js` no requieren cambios.
   - `tools/armar_render.py` no requiere cambios (salvo si se permite subir imágenes nuevas en tarjetas agregadas, que deberían vivir en `assets/recursos/` o copiarse a `render/assets/`).
   - `tools/validar.py` no requiere cambios, siempre que el total de `<div class="clip">` generados no supere `MAX_PIEZAS = 1500` (`validar.py:16,35-37`).

### Nivel 2 (esfuerzo medio): Controles «Agregar aquí / Quitar» en `panel.js` (sin rediseñar el canvas)
- Reutilizar el patrón ya probado de `momentosHTML()` (`tools/estudio/panel.js:29,88-90`) en una pestaña o sección «Línea» dentro de `panel.js` (que además está excluido de `huella.mjs:10`, por lo que iterar su UI no invalida horneados):
  - Botón `+ Agregar aquí` (en el segundo actual `G`) eligiendo tipo (título, sticker, transición, sonido, tarjeta) y estilo del catálogo.
  - Lista cronológica de piezas activas (automáticas + agregadas) con botones `▶` (ir), `✕` (ocultar si es automática / borrar si es agregada) e inputs de `a`/`b` (inicio/fin).
  - Deshacer/rehacer (`#undo`/`#redo` en `salida.js:39-40`) funciona gratis porque todo pasa por `commit()`.

### Nivel 3 (esfuerzo medio-alto): Interacción directa sobre la línea de tiempo (`tools/estudio/linea.js` y `tools/estudio/cuadro.js`)
- **Dibujar pistas completas en `cuadro.js:45-51`:** añadir bandas/marcadores para sonidos, tarjetas, stickers y piezas agregadas (y mostrar atenuadas las ocultas si se activa un toggle).
- **Hit-testing y arrastre en `linea.js`:**
  - Mantener un arreglo ligero de rectángulos dibujados (`{id, tipo, x0, x1, y0, y1, a, b}`) por cada `drawTL()`.
  - Clic sobre un bloque: selecciona la pieza y muestra sus controles (quitar, editar texto/estilo, ajustar tiempos).
  - Arrastrar cuerpo del bloque: mueve `a` y `b` (con el mismo `imantar()` a palabras ya existente en `linea.js:19-24`) y al soltar llama `commit()`.
  - Arrastrar borde izquierdo/derecho: ajusta duración (`a` o `b`).
  - `linea.js` ya está excluido de `tools/huella.mjs:10`, así que la interacción del canvas no rompe huellas.

### Nivel 4 (esfuerzo alto, solo si se quiere modo 100% libre): Desacoplar recetas de la línea de tiempo
- Hacer que una receta sea una **plantilla inicial** que genera la lista explícita de piezas en `st.linea` («materializar receta») en vez de recalcularse en cada `rebuild()`, con un botón explícito «Recalcular desde receta».

---

## 4. Riesgos

1. **Pérdida de sincronía al cambiar cortes (`cortes.json`):** `st.linea` guardaría tiempos absolutos (`a`, `b`). Si Juan Pablo vuelve a cortar el video después de colocar piezas a mano, esos segundos se desplazan respecto al audio. *Mitigación:* anclar piezas a `(clipId, offset)` o a índice/tiempo de palabra, o avisar si `estudio-data-cortado.json` cambió.
2. **Explosión de piezas en `validar.py`:** `tools/validar.py:16,35-37` corta el render con error si `render/index.html` supera `1500` `<div class="clip">` (y avisa desde `600`). Agregar muchas piezas con animaciones por fotograma (como `nota`, `apilado`, `crece` o subtítulos dinámicos) multiplica los cambios de DOM muestreados a 30 fps en `hornear.js:8`.
3. **Colisión de estilos globales vs. por pieza:** hoy `cuadro.js` y `titulos.js` leen `st.title`, `st.stk`, `st.trans` como variables globales únicas. Si una pieza agregada usa un estilo distinto al global, `frame()` debe pasarle el estilo de esa pieza (o hacer un swap temporal seguro) y `fuentesUsadas()` / `revisarMezcla()` en `salida.js:6-35` deben tenerlo en cuenta.
4. **Sonidos fuera de catálogo o assets faltantes:** si una pieza agregada referencia un sonido que no está en `catalogo.json -> sonidos` o una imagen que no existe en `videos/<slug>/render/assets/...`, `armar_render.py:68` lanzará `KeyError` o `validar.py:40-44` bloqueará el render.
5. **Sobrescritura al aplicar una receta:** `aplicarReceta()` (`escena.js:8`) y `aplicarRecetaPropia()` (`panel.js:33`) sobrescriben claves de `st`. Si no se decide explícitamente si una receta conserva o limpia `st.linea`, Juan Pablo podría perder ediciones manuales por accidente.
6. **Invalidez de horneados en videos existentes:** tocar `nucleo.js`, `escena.js`, `cuadro.js` o `salida.js` cambia el hash de `tools/huella.mjs:10,16` para todos los videos del repo, lo cual obligará a re-hornear cualquier video antes de volver a renderizarlo (es el comportamiento esperado de `huella.mjs`, pero conviene tenerlo presente).
