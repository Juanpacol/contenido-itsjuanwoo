# Inventario del Estudio

Inventario verificado sobre los archivos de `tools/estudio/` para rastrear (1) colores literales frente a las variables de paleta de `applyPal()` (`tools/estudio/escena.js:20-23`: `--kw`, `--acc`, `--pill`, `--card`, `--cardT`, `--deep`) y (2) dependencias de cada pieza usada en las recetas de `tools/estudio/recetas/index.json`.

Referencia de `applyPal()` en modo marca (`tools/estudio/escena.js:21`):
- `--kw`: `#FFE14D` (palabra clave / amarillo)
- `--acc`: `#E11D2E` (acento cálido / rojo de marca)
- `--pill`: `#E11D2E` (pastilla / acento profundo o firma)
- `--card`: `#1c1c1c` (fondo de tarjeta)
- `--cardT`: `#fff` (texto de tarjeta)
- `--deep`: `#111` (fondo oscuro / acento profundo)

---

## 1. Colores fijos

Cada hexadecimal o `rgb`/`rgba` literal encontrado en `tools/estudio/catalogo.json`, `titulos.js`, `cuadro.js`, `subtitulos.js`, `piezas-sub.js`, `piezas-titulo.js` y `piezas-trans.js`.

| Archivo:línea | Pieza | Valor | Variable de `applyPal()` |
| --- | --- | --- | --- |
| `tools/estudio/catalogo.json:6` | `valores.ppfondo` (`palabra-pastilla`) | `#A01E24` | `--pill` |
| `tools/estudio/catalogo.json:7` | `valores.pptexto` (`palabra-pastilla`) | `#FFFFFF` | `--cardT` |
| `tools/estudio/catalogo.json:11` | `valores.gcolor` (`palabra-gigante`) | `#E11D2E` | `--acc` |
| `tools/estudio/catalogo.json:14` | `valores.pfondo` (`corte-papel`) | `#F1F0E9` | sin equivalente |
| `tools/estudio/catalogo.json:15` | `valores.ptinta` (`corte-papel`) | `#1F1F1F` | `--deep` |
| `tools/estudio/catalogo.json:18` | `valores.color` (`palabra-color` / `apilado` / `crece`) | `#E11D2E` | `--acc` |
| `tools/estudio/catalogo.json:23` | `valores.fondo` (`corte-color`) | `#E11D2E` | `--acc` |
| `tools/estudio/catalogo.json:24` | `valores.letra` (`corte-color`) | `#E7EDDF` | `--cardT` |
| `tools/estudio/catalogo.json:32` | `valores.dfondo` (`crece` — destello) | `#B6B412` | sin equivalente |
| `tools/estudio/catalogo.json:33` | `valores.dtexto` (`crece` — destello) | `#FA7101` | sin equivalente |
| `tools/estudio/catalogo.json:34` | `valores.dazul` (`crece` — destello) | `#264877` | sin equivalente |
| `tools/estudio/catalogo.json:39` | `valores.dcol` (`texto-detras`) | `#E0E0E0` | sin equivalente |
| `tools/estudio/catalogo.json:41` | `valores.tf1` (`texto-detras` — destello térmico) | `#FDB100` | sin equivalente |
| `tools/estudio/catalogo.json:42` | `valores.tf2` (`texto-detras` — destello térmico) | `#F2F501` | sin equivalente |
| `tools/estudio/catalogo.json:43` | `valores.ttx` (`texto-detras` — destello térmico) | `#FB7300` | sin equivalente |
| `tools/estudio/catalogo.json:44` | `valores.tsil` (`texto-detras` — silueta térmica) | `#42017D` | sin equivalente |
| `tools/estudio/catalogo.json:45` | `valores.trim` (`texto-detras` — borde térmico) | `#C601CD` | sin equivalente |
| `tools/estudio/catalogo.json:49` | `valores.col1` (`dos-lineas` — línea 1) | `#ffffff` | `--cardT` |
| `tools/estudio/catalogo.json:70` | `valores.qzcolor` (`quiebre-gris`) | `#FFFFFF` | `--cardT` |
| `tools/estudio/catalogo.json:75` | `valores.bncolor` (`golpe-bn`) | `#FFFFFF` | `--cardT` |
| `tools/estudio/catalogo.json:80` | `valores.lbcolor` (`letterbox`) | `#FFFFFF` | `--cardT` |
| `tools/estudio/catalogo.json:82` | `valores.lbfondo` (`letterbox`) | `#000000` | `--deep` |
| `tools/estudio/catalogo.json:145` | `palabra-pastilla` (medido `ppfondo`) | `#A01E24` | `--pill` |
| `tools/estudio/catalogo.json:146` | `palabra-pastilla` (medido `pptexto`) | `#FFFFFF` | `--cardT` |
| `tools/estudio/catalogo.json:155` | `palabra-pastilla` (variante rojo `ppfondo`) | `#A01E24` | `--pill` |
| `tools/estudio/catalogo.json:156` | `palabra-pastilla` (variante rojo `pptexto`) | `#FFFFFF` | `--cardT` |
| `tools/estudio/catalogo.json:162` | `palabra-pastilla` (variante azul `ppfondo`) | `#1E50D2` | sin equivalente |
| `tools/estudio/catalogo.json:163` | `palabra-pastilla` (variante azul `pptexto`) | `#FFFFFF` | `--cardT` |
| `tools/estudio/catalogo.json:169` | `palabra-pastilla` (variante rosa `ppfondo`) | `#F08CB4` | sin equivalente |
| `tools/estudio/catalogo.json:170` | `palabra-pastilla` (variante rosa `pptexto`) | `#FFFFFF` | `--cardT` |
| `tools/estudio/catalogo.json:176` | `palabra-pastilla` (variante morado `ppfondo`) | `#6E28AA` | sin equivalente |
| `tools/estudio/catalogo.json:177` | `palabra-pastilla` (variante morado `pptexto`) | `#FFFFFF` | `--cardT` |
| `tools/estudio/catalogo.json:183` | `palabra-pastilla` (variante amarillo `ppfondo`) | `#FFE14D` | `--kw` |
| `tools/estudio/catalogo.json:184` | `palabra-pastilla` (variante amarillo `pptexto`) | `#111111` | `--deep` |
| `tools/estudio/catalogo.json:224` | `palabra-gigante` (variante original `gcolor`) | `#F26E01` | sin equivalente |
| `tools/estudio/catalogo.json:262` | `palabra-color` (medido `color`) | `#0022F6` | sin equivalente |
| `tools/estudio/catalogo.json:477` | `crece` (medido `color`) | `#1D1D1C` | `--deep` |
| `tools/estudio/catalogo.json:525` | `apilado` (medido `color`) | `#0022F6` | sin equivalente |
| `tools/estudio/catalogo.json:703` | `texto-detras` (medido `dcol`) | `#E0E0E0` | sin equivalente |
| `tools/estudio/catalogo.json:757` | `corte-papel` (medido `pfondo`) | `#F1F0E9` | sin equivalente |
| `tools/estudio/catalogo.json:758` | `corte-papel` (medido `ptinta`) | `#1F1F1F` | `--deep` |
| `tools/estudio/catalogo.json:821` | `corte-color` (medido `letra`) | `#E7EDDF` | `--cardT` |
| `tools/estudio/catalogo.json:822` | `corte-color` (medido `fondo`) | `#2D4BF7` | sin equivalente |
| `tools/estudio/catalogo.json:832` | `corte-color` (variante azul `fondo`) | `#2D4BF7` | sin equivalente |
| `tools/estudio/catalogo.json:833` | `corte-color` (variante azul `letra`) | `#E7EDDF` | `--cardT` |
| `tools/estudio/catalogo.json:840` | `corte-color` (variante naranja `fondo`) | `#FC6100` | sin equivalente |
| `tools/estudio/catalogo.json:841` | `corte-color` (variante naranja `letra`) | `#333331` | `--deep` |
| `tools/estudio/catalogo.json:849` | `corte-color` (variante negro `fondo`) | `#24251E` | `--card` |
| `tools/estudio/catalogo.json:850` | `corte-color` (variante negro `letra`) | `#E8E8E7` | `--cardT` |
| `tools/estudio/catalogo.json:997` | `quiebre-gris` (medido `qzcolor`) | `#72A7E0` | sin equivalente |
| `tools/estudio/catalogo.json:1068` | `golpe-bn` (medido `bncolor`) | `#FFFFFF` | `--cardT` |
| `tools/estudio/catalogo.json:1136` | `letterbox` (medido `lbfondo`) | `#000000` | `--deep` |
| `tools/estudio/catalogo.json:1137` | `letterbox` (medido `lbcolor`) | `#FFFFFF` | `--cardT` |
| `tools/estudio/titulos.js:4` | `cta-comentario` (sombra) | `#000c` | sin equivalente |
| `tools/estudio/titulos.js:4` | `cta-comentario` (sombra) | `#0008` | sin equivalente |
| `tools/estudio/titulos.js:5` | `cta-comentario` (texto) | `#fff` | `--cardT` |
| `tools/estudio/titulos.js:6` | `cta-comentario` (con `paso-serif`) | `#F2E205` | `--kw` |
| `tools/estudio/titulos.js:6` | `cta-comentario` (check enviado) | `#fff` | `--cardT` |
| `tools/estudio/titulos.js:7` | `cta-negro` (línea 1) | `#fff` | `--cardT` |
| `tools/estudio/titulos.js:7` | `cta-negro` (sombra línea 1) | `#000` | sin equivalente |
| `tools/estudio/titulos.js:7` | `cta-firma` (fondo tarjeta) | `rgba(0,0,0,.74)` | sin equivalente |
| `tools/estudio/titulos.js:7` | `cta-firma` (usuario) | `#fff` | `--cardT` |
| `tools/estudio/titulos.js:7` | `cta-visor` (fondo tarjeta) | `#F3F2EC` | sin equivalente |
| `tools/estudio/titulos.js:7` | `cta-visor` (etiqueta superior) | `#555` | sin equivalente |
| `tools/estudio/titulos.js:7` | `cta-visor` (texto principal) | `#1d1d1d` | `--deep` |
| `tools/estudio/titulos.js:7` | `HF` (sombra compartida de títulos) | `#000` | sin equivalente |
| `tools/estudio/titulos.js:9` | `kicker-serif` (gancho, texto) | `#fff` | `--cardT` |
| `tools/estudio/titulos.js:9` | `kicker-serif` (gancho, sombra) | `#000` | sin equivalente |
| `tools/estudio/titulos.js:9` | `kicker-serif` (gancho, sombra acento) | `#0008` | sin equivalente |
| `tools/estudio/titulos.js:12` | `paso-serif` (gancho, texto) | `#fff` | `--cardT` |
| `tools/estudio/titulos.js:12` | `paso-serif` (gancho, sombra) | `#0006` | sin equivalente |
| `tools/estudio/titulos.js:12` | `paso-serif` (gancho, acento cursiva) | `#F2E205` | `--kw` |
| `tools/estudio/titulos.js:12` | `paso-serif` (gancho, sombra acento) | `#0005` | sin equivalente |
| `tools/estudio/titulos.js:13` | `paso-serif` (encabezado de paso, texto) | `#fff` | `--cardT` |
| `tools/estudio/titulos.js:13` | `paso-serif` (encabezado de paso, sombra) | `#0007` | sin equivalente |
| `tools/estudio/titulos.js:14` | `dos-lineas` (sombra línea 1) | `#0007` | sin equivalente |
| `tools/estudio/titulos.js:14` | `dos-lineas` (sombra línea 2) | `#0008` | sin equivalente |
| `tools/estudio/titulos.js:15` | `nota` (texto) | `#fff` | `--cardT` |
| `tools/estudio/titulos.js:15` | `nota` (sombra) | `#0009` | sin equivalente |
| `tools/estudio/titulos.js:16` | `kicker-serif` (kicker, texto) | `#fff` | `--cardT` |
| `tools/estudio/titulos.js:16` | `kicker-serif` (kicker, sombra) | `#000` | sin equivalente |
| `tools/estudio/titulos.js:16` | `kicker-serif` (línea 1, texto) | `#fff` | `--cardT` |
| `tools/estudio/titulos.js:16` | `kicker-serif` (línea 1, sombra) | `#000` | sin equivalente |
| `tools/estudio/titulos.js:16` | `kicker-serif` (acento, sombra) | `#0008` | sin equivalente |
| `tools/estudio/titulos.js:20` | `lt-bold-block` (fondo bloque) | `#111` | `--deep` |
| `tools/estudio/titulos.js:20` | `lt-bold-block` (fondo kicker) | `#E11D2E` | `--pill` |
| `tools/estudio/titulos.js:21` | `lt-side-rule` (kicker) | `#ddd` | sin equivalente |
| `tools/estudio/titulos.js:24` | `hw-title` (texto) | `#fff` | `--cardT` |
| `tools/estudio/titulos.js:24` | `hw-title` (sombra) | `#000` | sin equivalente |
| `tools/estudio/titulos.js:25` | `yt-prism-title` (sombra roja) | `#f33` | sin equivalente |
| `tools/estudio/titulos.js:25` | `yt-prism-title` (sombra azul) | `#39f` | sin equivalente |
| `tools/estudio/cuadro.js:10` | `notas-campo` (borde captura CV) | `#1d1d1d22` | sin equivalente |
| `tools/estudio/cuadro.js:10` | `notas-campo` (sombra captura CV) | `#0001` | sin equivalente |
| `tools/estudio/cuadro.js:10` | `split-difuminado` (degradado inicio) | `rgba(10,10,10,.25)` | sin equivalente |
| `tools/estudio/cuadro.js:10` | `split-difuminado` (degradado fin) | `#0a0a0a` | `--deep` |
| `tools/estudio/cuadro.js:10` | `cv` (fondo general contenedor `#cvw`) | `#0a0a0a` | `--deep` |
| `tools/estudio/cuadro.js:10` | `cv` (`fondo-difuminado` / `split`, sombra) | `#0008` | sin equivalente |
| `tools/estudio/cuadro.js:15` | `cv` (`#dim` oscurecimiento radial) | `rgba(0,0,0,.85)` | sin equivalente |
| `tools/estudio/cuadro.js:16` | `cursor-zoom-follow` (color cursor) | `#fff` | `--cardT` |
| `tools/estudio/cuadro.js:16` | `cursor-zoom-follow` (sombra cursor) | `#000` | sin equivalente |
| `tools/estudio/cuadro.js:25` | `stk` `formas` (forma 1) | `#2C4B99` | sin equivalente |
| `tools/estudio/cuadro.js:25` | `stk` `formas` (forma 2) | `#F26E01` | sin equivalente |
| `tools/estudio/cuadro.js:25` | `stk` `formas` (forma 3) | `#BFC31D` | sin equivalente |
| `tools/estudio/cuadro.js:25` | `stk` (otros stickers sin `rebote`/`formas`) | `#ffd1dc` | sin equivalente |
| `tools/estudio/cuadro.js:31` | `tarj` (`evidencia` / `collage`, sombra imagen) | `#0008` | sin equivalente |
| `tools/estudio/cuadro.js:31` | `tarj` (placeholder sin imagen, borde) | `#ffd24d` | `--kw` |
| `tools/estudio/cuadro.js:31` | `tarj` (placeholder sin imagen, fondo) | `#1c1c1ccc` | `--card` |
| `tools/estudio/cuadro.js:31` | `tarj` (placeholder sin imagen, texto) | `#ffd24d` | `--kw` |
| `tools/estudio/cuadro.js:36` | `logos` (sombra ícono) | `#0008` | sin equivalente |
| `tools/estudio/cuadro.js:46` | UI línea de tiempo (`drawTL`, clip impar) | `#18181c` | sin equivalente |
| `tools/estudio/cuadro.js:46` | UI línea de tiempo (`drawTL`, clip par) | `#1d1d22` | sin equivalente |
| `tools/estudio/cuadro.js:46` | UI línea de tiempo (`drawTL`, etiqueta clip) | `#666` | sin equivalente |
| `tools/estudio/cuadro.js:47` | UI línea de tiempo (`drawTL`, barras palabras) | `#d8d8d8` | sin equivalente |
| `tools/estudio/cuadro.js:48` | UI línea de tiempo (`drawTL`, barras títulos) | `#ff4d8d` | sin equivalente |
| `tools/estudio/cuadro.js:49` | UI línea de tiempo (`drawTL`, barras CV) | `#3ccf6e` | sin equivalente |
| `tools/estudio/cuadro.js:50` | UI línea de tiempo (`drawTL`, rombos transición) | `#ffc83d` | sin equivalente |
| `tools/estudio/cuadro.js:52` | UI línea de tiempo (`drawPH`, cabezal) | `#E11D2E` | `--acc` |
| `tools/estudio/subtitulos.js:10` | `actual` (fondo caja) | `rgba(8,8,8,.8)` | sin equivalente |
| `tools/estudio/subtitulos.js:10` | `actual` (texto normal) | `#fff` | `--cardT` |
| `tools/estudio/subtitulos.js:11` | `dinamico` (sombra) | `#000a` | sin equivalente |
| `tools/estudio/subtitulos.js:12` | `tech-bold` (sombra) | `#0008` | sin equivalente |
| `tools/estudio/subtitulos.js:13` | `una-palabra` (sombra) | `#000b` | sin equivalente |
| `tools/estudio/subtitulos.js:14` | `minimal` (sombra) | `#0009` | sin equivalente |
| `tools/estudio/subtitulos.js:15` | `entorno` (sombra) | `#000a` | sin equivalente |
| `tools/estudio/subtitulos.js:16` | `caption-highlight` (sombra) | `#000` | sin equivalente |
| `tools/estudio/subtitulos.js:17` | `caption-pill-karaoke` (fondo pastilla) | `#fff` | `--cardT` |
| `tools/estudio/subtitulos.js:17` | `caption-pill-karaoke` (palabra activa) | `#E11D2E` | `--acc` |
| `tools/estudio/subtitulos.js:17` | `caption-pill-karaoke` (palabra inactiva) | `#111` | `--deep` |
| `tools/estudio/subtitulos.js:18` | `caption-kinetic-slam` (sombra) | `#000` | sin equivalente |
| `tools/estudio/subtitulos.js:19` | `caption-editorial-emphasis` (sombra) | `#000` | sin equivalente |
| `tools/estudio/subtitulos.js:20` | `arco` (texto) | `#fff6c8` | sin equivalente |
| `tools/estudio/subtitulos.js:20` | `arco` (sombra) | `#0008` | sin equivalente |
| `tools/estudio/subtitulos.js:21` | `cine` (texto) | `#f6ead2` | sin equivalente |
| `tools/estudio/subtitulos.js:21` | `cine` (sombra) | `#000` | sin equivalente |
| `tools/estudio/subtitulos.js:22` | `caption-clip-wipe` (sombra) | `#000` | sin equivalente |
| `tools/estudio/subtitulos.js:23` | `caption-gradient-fill` (degradado inicio) | `#FFE14D` | `--kw` |
| `tools/estudio/subtitulos.js:23` | `caption-gradient-fill` (degradado fin) | `#E11D2E` | `--acc` |
| `tools/estudio/subtitulos.js:23` | `caption-gradient-fill` (sombra) | `#000` | sin equivalente |
| `tools/estudio/subtitulos.js:24` | `caption-neon-glow` (brillo interior 1) | `#0ff` | sin equivalente |
| `tools/estudio/subtitulos.js:24` | `caption-neon-glow` (brillo interior 2) | `#0ff` | sin equivalente |
| `tools/estudio/subtitulos.js:24` | `caption-neon-glow` (brillo exterior) | `#f0f` | sin equivalente |
| `tools/estudio/subtitulos.js:25` | `caption-glitch-rgb` (canal magenta) | `#f0f` | sin equivalente |
| `tools/estudio/subtitulos.js:25` | `caption-glitch-rgb` (canal cian) | `#0ff` | sin equivalente |
| `tools/estudio/subtitulos.js:26` | `caption-matrix-decode` (texto) | `#6f6` | sin equivalente |
| `tools/estudio/subtitulos.js:27` | `#cap` sobre CV (trazo) | `rgba(0,0,0,.75)` | sin equivalente |
| `tools/estudio/subtitulos.js:27` | `#cap` sobre CV (sombra) | `#000` | sin equivalente |
| `tools/estudio/piezas-sub.js:3` | `palabra-gigante` (sombra) | `#000c` | sin equivalente |
| `tools/estudio/piezas-titulo.js:28` | `texto-detras` (línea punteada) | `#fffd` | sin equivalente |
| `tools/estudio/piezas-titulo.js:28` | `texto-detras` (sombra cercana) | `#0003` | sin equivalente |
| `tools/estudio/piezas-titulo.js:28` | `texto-detras` (sombra lejana) | `#0006` | sin equivalente |
| `tools/estudio/piezas-trans.js:8` | `golpe-bn` (sombra) | `#0004` | sin equivalente |

---

## 2. Piezas por receta

Para cada receta definida en `tools/estudio/recetas/index.json`, sus piezas y las dependencias verificadas en `escena.js`, `cuadro.js`, `titulos.js`, `subtitulos.js`, `nucleo.js`, `catalogo.json` y `piezas-*.js`.

| Receta | Pieza (categoría: id) | Clip de CV | Segundos absolutos | Texto fijo de ejemplo | Color fijo | `tarjetas.json` / `recursos.json` |
| --- | --- | --- | --- | --- | --- | --- |
| `allenvert` | `sub: tech-bold` | Sí (reposiciona y agrega trazo sobre `CVW` en `subtitulos.js:27`) | No | No | Sí (`#0008` en sombra, `subtitulos.js:12`) | Sí (`recursoSubY` usa `RECS` si existe `recursos.json`) |
| `allenvert` | `title: paso-serif` | Sí (`TITLES[2].b` usa `CVW[0].a` en `escena.js:33` y se oculta sobre `CVW` en `cuadro.js:23`) | Sí (gancho fijo `0.3–4.6 s` en `escena.js:32`; pasos relativos a `c2`/`c3`) | Sí (depende de `st.texts` y fallback `"CV"` en `escena.js:32,34`) | Sí (`#fff`, `#F2E205`, `#0006`, `#0005`, `#0007` en `titulos.js:12-13`) | No |
| `allenvert` | `trans: empuje-abajo` | Sí (`TRANS` incluye entradas/salidas de `CVW` en `escena.js:37`) | No (se dispara en cortes de `CLIPS` y bordes de `CVW`) | No | No | No |
| `allenvert` | `cv: notas-campo` | Sí (requiere `CLIPS[2]`, `CVW`, `REG` y `assets/cv_color_tapado.png` en `cuadro.js:9-10`) | No (relativo a `c3.start + 3.2` y palabras de `REG`) | Sí (mapa `TT` y etiqueta `"notas de campo"` fijos en `cuadro.js:9-10`) | Sí (`#1d1d1d22`, `#0001`, `#0a0a0a` en `cuadro.js:10`) | No |
| `allenvert` | `face: []` | No | No | No | No | No |
| `allenvert` | `sfx: ["whoosh", "impacto"]` | Sí (`pop`/`ding`/`subida` ligados a `CVW`; `impacto` a `TITLES` en `cuadro.js:5,12,24`) | No | No | No | No |
| `allenvert` | `cta: cta-visor` | No (usa `CLIPS[3]` en `escena.js:34-35`) | No (relativo a `c4.start + 0.5`) | Sí (fallbacks `"¿QUIERES EL TEMPLATE?"`, `"CV"`, `"Comenta"`, `"● EN VIVO"` en `escena.js:35` y `titulos.js:7`) | Sí (`#F3F2EC`, `#555`, `#1d1d1d` en `titulos.js:7`) | No |
| `allenvert-camino` | `sub: una-palabra` | Sí (reposiciona y agrega trazo sobre `CVW` en `subtitulos.js:27`) | No | No | Sí (`#000b` en sombra, `subtitulos.js:13`) | Sí (`recursoSubY` usa `RECS` si existe `recursos.json`) |
| `allenvert-camino` | `title: kicker-serif` | No | Sí (gancho fijo `0.3–4.6 s` en `escena.js:32`) | Sí (fallback `"TIP"` en `titulos.js:16` y textos de `st.texts`) | Sí (`#fff`, `#000`, `#0008` en `titulos.js:9,16`) | No |
| `allenvert-camino` | `trans: corte-limpio` | No | No | No | No | No |
| `allenvert-camino` | `cv: fondo-difuminado` | Sí (requiere `CLIPS[2]` y `CVW` en `escena.js:29-30` y `cuadro.js:8-11`) | No (relativo a `c3.start`) | No | Sí (`#0008` en sombra, `cuadro.js:10`) | No |
| `allenvert-camino` | `face: []` | No | No | No | No | No |
| `allenvert-camino` | `sfx: ["whoosh", "impacto", "tarjeta"]` | Parcial (`tarjeta` depende de `CARDS`, `impacto` de `TITLES`) | No | No | No | Sí (`tarjeta` se dispara al aparecer tarjetas de `tarjetas.json` en `cuadro.js:31`) |
| `allenvert-camino` | `cta: cta-visor` | No (usa `CLIPS[3]`) | No (relativo a `c4.start + 0.5`) | Sí (fallbacks `"¿QUIERES EL TEMPLATE?"`, `"CV"`, `"Comenta"`, `"● EN VIVO"`) | Sí (`#F3F2EC`, `#555`, `#1d1d1d` en `titulos.js:7`) | No |
| `allenvert-camino` | `tarj: evidencia` | No (usa `CLIPS[1]` en `cuadro.js:28`) | No (se ancla a `TARJ.palabra` en `CLIPS[1]`) | Sí (placeholder `"captura pendiente"` si falta imagen, `cuadro.js:31`) | Sí (`#0008`, `#ffd24d`, `#1c1c1ccc` en `cuadro.js:31`) | Sí (depende de `tarjetas.json` en `escena.js:6` y `cuadro.js:28`) |
| `pikacodes-ia` | `sub: tech-bold` | Sí (en `split-abajo` fija `top: 780*S` sobre `CVW` en `subtitulos.js:27`) | No | No | Sí (`#0008` en sombra, `subtitulos.js:12`) | Sí (`recursoSubY` usa `RECS` si existe `recursos.json`) |
| `pikacodes-ia` | `title: dos-lineas` | No | Sí (gancho fijo `0.3–4.6 s` en `escena.js:32`) | Sí (textos de `st.texts` en `escena.js:32`) | Sí (`col1: #ffffff` en `catalogo.json:49`, sombras `#0007`/`#0008` en `titulos.js:14`) | No |
| `pikacodes-ia` | `trans: corte-limpio` | No | No | No | No | No |
| `pikacodes-ia` | `cv: split-abajo` | Sí (requiere `CLIPS[2]` y `CVW` en `cuadro.js:8-15`) | No (relativo a `c3.start`) | No | Sí (`#0a0a0a`, `#0008`, `rgba(0,0,0,.85)` en `cuadro.js:10,15`) | No |
| `pikacodes-ia` | `face: []` | No | No | No | No | No |
| `pikacodes-ia` | `sfx: ["whoosh", "campanita", "cristal"]` | No | No | No | No | No |
| `pikacodes-ia` | `cta: cta-negro` | No (usa `CLIPS[3]` en `escena.js:34-35`) | No (relativo a `c4.start + c4.dur - 2.5`) | Sí (fallbacks `"Así es como"`, `"optimizas tu CV"` y `assets/capturas/gato-cv.png` en `titulos.js:7`) | Sí (`#fff`, `#000` en `titulos.js:7`) | No |
| `thelondonfounder-gusto` | `sub: palabra-color` | Sí (reposiciona sobre `CVW` en `subtitulos.js:27`) | No | No | Sí (`color: #E11D2E` en `catalogo.json:18`, medido `#0022F6` en `catalogo.json:262`) | Sí (`recursoSubY` usa `RECS` si existe `recursos.json`) |
| `thelondonfounder-gusto` | `title: apilado` | No | Sí (gancho fijo `0.3–4.6 s` en `escena.js:32`) | No en gancho (lee `WORDS`); sí en títulos siguientes (`st.texts`) | Sí (`color: #E11D2E` en `catalogo.json:18`, medido `#0022F6` en `catalogo.json:525`) | No |
| `thelondonfounder-gusto` | `trans: corte-color` | No | Sí si `TL().momentos` tiene tiempos fijos (`nucleo.js:24-25`); si está vacío usa cortes de `CLIPS` | No (lee palabras de `WORDS` vía `CC` en `piezas-trans.js:3`; solo usa `"the problem"` como texto de medición de ancho en modo `bold`) | Sí (`fondo: #E11D2E`, `letra: #E7EDDF` y variantes en `catalogo.json:23-24,821-850`) | No |
| `thelondonfounder-gusto` | `tarj: collage` | No (usa `CLIPS[1]` en `cuadro.js:28`) | No (se ancla a `TARJ.palabra` en `CLIPS[1]`) | Sí (placeholder `"captura pendiente"` si falta imagen, `cuadro.js:31`) | Sí (`#0008`, `#ffd24d`, `#1c1c1ccc` en `cuadro.js:31`) | Sí (depende de `tarjetas.json` en `escena.js:6` y `cuadro.js:28`) |
| `thelondonfounder-gusto` | `face: []` | No | No | No | No | No |
| `thelondonfounder-gusto` | `sfx: ["click-palabra", "latigazo", "obturador", "tarjeta"]` | No | No | No | No | Sí (`tarjeta` ligado a `tarjetas.json`) |
| `samjohncreates-motion` | `sub: palabra-gigante` | Sí (reposiciona sobre `CVW` en `subtitulos.js:27`) | No | No | Sí (`gcolor: #E11D2E` en `catalogo.json:11`, variante `#F26E01` en `catalogo.json:224`, sombra `#000c` en `piezas-sub.js:3`) | Sí (`recursoSubY` usa `RECS` si existe `recursos.json`) |
| `samjohncreates-motion` | `trans: corte-papel` | No | Sí si `TL().momentos` tiene tiempos fijos (`nucleo.js:24-25`); si está vacío usa cortes de `CLIPS` | No (lee palabras de `WORDS` vía `CCW`) | Sí (`pfondo: #F1F0E9`, `ptinta: #1F1F1F` en `catalogo.json:14-15,757-758`) | No |
| `samjohncreates-motion` | `stk: formas` | No | Sí (aparece solo mientras hay un título activo `T` en `cuadro.js:25`, y el gancho es `0.3–4.6 s`) | No | Sí (`#2C4B99`, `#F26E01`, `#BFC31D` en `cuadro.js:25`) | No |
| `samjohncreates-motion` | `face: []` | No | No | No | No | No |
| `samjohncreates-motion` | `sfx: ["whoosh-grave", "subida-corta", "golpe-seco", "whoosh-papel"]` | No | No | No | No | No |
| `anywayjulia-100-dias` | `trans: quiebre-gris` | No | Sí si `TL().momentos` tiene tiempos fijos (`nucleo.js:24-25`); si está vacío usa cortes de `CLIPS` | No (lee palabras de `WORDS` vía `CCW`) | Sí (`qzcolor: #FFFFFF` en `catalogo.json:70`, medido `#72A7E0` en `catalogo.json:997`) | No |
| `anywayjulia-100-dias` | `face: ["encogimiento"]` | No | Sí (`escini: 3.4` s absolutos en `catalogo.json:84,1229` y `piezas-trans.js:11`) | No | No | No |
| `anywayjulia-100-dias` | `sfx: ["whoosh-grave", "impacto", "golpe-seco", "click-palabra"]` | No | No | No | No | No |
| `anywayjulia-100-dias` | `stk: rebote` | No | Sí (aparece solo mientras hay un título activo `T` en `cuadro.js:25`, y el gancho es `0.3–4.6 s`) | No | No (usa emojis del catálogo) | No |
