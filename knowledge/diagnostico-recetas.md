# Diagnóstico: por qué las recetas del Estudio no se adaptan al video

Al pulsar **Aplicar todo** en una receta del Estudio (`tools/estudio/`), el resultado suele verse roto o incoherente cuando el video tiene otra duración, otro número de clips, otros textos, otra paleta o grabaciones de pantalla. Este documento resume las causas verificadas en el código, qué recetas fallan más y el plan de arreglo ordenado por impacto.

---

## 1. Causas probables (con evidencia en código)

### 1.1. `aplicarReceta()` no limpia el estado previo (herencia de piezas «basura»)
- `tools/estudio/escena.js:8`: al pulsar «Aplicar todo», `aplicarReceta()` recorre únicamente `Object.keys(r.piezas)` y sobreescribe solo esas claves en `st`.
- Cualquier categoría que la receta **no** declare (`cv`, `title`, `sub`, `cta`, `tarj`, `stk`, `face`, `recurso`, `pal`, `color`, `subY`, `titleY`, `tlf`) conserva el valor que ya estaba en `st` (sea el de `DEF` en `tools/estudio/nucleo.js:7-8` o el de una receta aplicada antes).
- Como `DEF` arranca con `cv: "resaltado-colores"`, `face: ["push-in"]`, `cta: "cta-visor"`, `logos: "si"` y `recurso: ["tarjeta-recurso","contador-seccion","etiquetas-recurso"]`, aplicar una receta parcial produce un híbrido no intencional.
- Lo mismo ocurre en `aplicarRecetaPropia()` (`tools/estudio/panel.js:33`).

### 1.2. `st.tlf` es global, nunca se resetea y comparte claves entre piezas distintas
- `tools/estudio/nucleo.js:15,20`: `TL()` mezcla `CAT.valores` con un único objeto plano `st.tlf`.
- `aplicarReceta()` (`tools/estudio/escena.js:8`) **nunca limpia `st.tlf`**. Si antes se modificaron `momentos`, `dur`, `color`, `gancho` o `escini`, esos ajustes se filtran a la nueva receta.
- Varias piezas distintas leen la misma clave en `tools/estudio/catalogo.json:3-89`:
  - `dur` la comparten `corte-papel`, `corte-color`, `quiebre-gris`, `golpe-bn` y `letterbox`.
  - `color` la comparten `palabra-color`, `apilado` y `crece`.
  - `estira` y `canc` las comparten `crece` y `texto-detras`.
- En recetas propias, `tools/receta_propia.py:17` guarda `tlf` completo, arrastrando `tlf.momentos` y `tlf.escini` (segundos absolutos del video anterior) al video nuevo.

### 1.3. Estructura rígida de 4 clips y textos fijos de un video de CV
- `tools/estudio/nucleo.js:7-8`: `DEF.texts` trae textos fijos de un video de hoja de vida (`"TU HOJA DE VIDA"`, `"TIP #1"`, `"SIN FORMATO"`, `"Canva"`, `"ASÍ SE VE"`, `"UN CV"`, `"optimizado"`).
- `tools/estudio/escena.js:29-36`: el armado asume siempre 4 clips con roles fijos:
  - `CLIPS[0]`: gancho fijo de `0.3` a `4.6` s (`escena.js:32`).
  - `CLIPS[1]`: título 2 (`c2.start+0.3` a `c2.start+3.6`) y tarjetas de evidencia (`tools/estudio/cuadro.js:28`).
  - `CLIPS[2]`: recorrido de CV (`CVW`), buscando palabras exactas de un CV (`REG` en `escena.js:2`: `encabezado`, `resumen`, `técnicas`, `certificaciones`, `experiencia`, `viñetas`, `proyectos`). Aunque el clip 03 no sea un CV, `escena.js:30` igual crea `CVW[0]` de `c3.start+3.2` a `c3.start+8`, lo que dispara overlays de CV y dibuja la imagen fija `assets/cv_color_tapado.png` (`tools/estudio/cuadro.js:10`).
  - `CLIPS[3]`: cierre/CTA buscando palabras `coment*`, `cv`/`cb` y `env*` (`escena.js:34-35`).
- En videos de 1 o 2 clips, `TITLES` y `CTA` desaparecen (`escena.js:36`); en videos de 5 o más clips, los títulos y el CTA quedan en clips equivocados.
- `cta-negro` (`tools/estudio/titulos.js:7`) usa textos e imagen fijos de respaldo (`"Así es como"`, `"optimizas tu CV"`, `"assets/capturas/gato-cv.png"`) y apaga subtítulos desde `CL(3).start` (`tools/estudio/cuadro.js:34`).

### 1.4. Segundos absolutos en efectos y pantallas de transición
- `encogimiento` (`tools/estudio/catalogo.json:84-88,1186-1234` y `tools/estudio/piezas-trans.js:11`): tiene `escini: 3.4`, `escpaso: 0.7`, `escdur: 1.4` copiados del reel de `@anyway.julia`. En cualquier otro video encoge el cuadro a los 3,4 s sin importar qué esté pasando.
- `ccMom()` (`tools/estudio/nucleo.js:24`): si no hay `TL().momentos`, las pantallas completas (`corte-papel`, `corte-color`, `quiebre-gris`, `golpe-bn`, `letterbox`) se disparan **en cada inicio de clip (`CLIPS.slice(1)`)** durante `TL().dur` (1,2 s por defecto), tapando el arranque de cada toma. En videos de toma única (`CLIPS.length === 1`), `CLIPS.slice(1)` queda vacío y la pieza nunca sale.

### 1.5. Colores fijos que ignoran la paleta del video (`st.pal`)
- `applyPal()` (`tools/estudio/escena.js:20-23`) calcula variables CSS (`--kw`, `--acc`, `--pill`, `--card`, `--cardT`, `--deep`) según `PAL`, pero la mayoría de las piezas de recetas usan hexadecimales fijos:
  - `tools/estudio/catalogo.json:6-24,70-82`: `ppfondo: "#A01E24"`, `gcolor: "#E11D2E"`, `pfondo: "#F1F0E9"`, `ptinta: "#1F1F1F"`, `color: "#E11D2E"`, `fondo: "#E11D2E"`, `letra: "#E7EDDF"`, `qzcolor: "#FFFFFF"`, `bncolor: "#FFFFFF"`, `lbfondo: "#000000"`.
  - `tools/estudio/titulos.js:5,7,12`: `paso-serif` fija `#F2E205`; `cta-visor` fija `#F3F2EC`.
  - `tools/estudio/cuadro.js:25`: stickers `formas` fijan `["#2C4B99","#F26E01","#BFC31D"]`.
- Ninguna receta en `tools/estudio/recetas/index.json` define `pal`, así que tampoco armonizan la paleta al aplicarse.

### 1.6. Piezas que asumen un largo de título o subtítulo
- `tools/estudio/titulos.js:4,7`: `cta-comentario` y `cta-negro` (`L2`) usan `white-space:nowrap` con tamaños fijos (`46px`–`50px`). Textos más largos que los del ejemplo se salen del cuadro de 324 px.
- `tools/estudio/titulos.js:9,12-14,16`: `kicker-serif`, `paso-serif` y `dos-lineas` usan tamaños fijos grandes (`40px`–`54px`) sin `ajusteAncho()`. Con frases largas se rompen en varias líneas y se montan sobre los subtítulos.
- `tools/estudio/piezas-titulo.js:20` (`apilado`): corta líneas a 11 caracteres y, en el gancho, acumula **todas las palabras habladas entre 0,3 s y 4,6 s** sin tope de líneas ni de altura. Si se habla rápido, el bloque crece y tapa el cuadro.
- `tools/estudio/piezas-titulo.js:28` (`texto-detras`): usa `white-space:nowrap`; frases largas quedan diminutas o se cortan al deslizarse (`dx`).
- `tools/estudio/subtitulos.js:13,18` (`una-palabra` a `40px`, `caption-kinetic-slam` a `48px`) y `tools/estudio/piezas-sub.js:2` (`palabra-color` a `TL().sub`) no usan `ajusteAncho()`: palabras largas en español se desbordan o se parten mal.

### 1.7. Controles con rangos permisivos o sin restricciones cruzadas
- `tools/estudio/panel.js:42-43`: `subY` (`300`–`1500`) y `titleY` (`100`–`1300`) permiten encimar subtítulos y títulos o sacarlos de la zona segura (solo avisan en `checkZone()`, `tools/estudio/cuadro.js:57-61`).
- `tools/estudio/catalogo.json:1186-1224`: `escini` llega a `30 s` sin tope en `TOTAL`, y `escf1`/`escf2` son independientes (`0.3`–`1` y `0.2`–`1`), permitiendo que el segundo salto agrande en lugar de encoger.
- `tools/estudio/catalogo.json`: tamaños máximos muy altos sin relación con el ancho disponible (`bntam` hasta `200px`, `lbtam` hasta `180px`, `ptam` hasta `160px`, `gancho` hasta `140px`).

### 1.8. Clips de pantalla vs. cara: el Estudio no distingue el tipo de clip
- `CLIPS` solo guarda `{id, start, dur, src}` (`tools/estudio/nucleo.js:6`); no existe un campo que indique si un clip es de cara o de grabación de pantalla.
- La única suposición es que `CLIPS[2]` es un CV y el resto es cara (`tools/estudio/escena.js:29-30`).
- Efectos de cara (`push-in`, `vignette`, `camera-shake`, `encogimiento` en `tools/estudio/cuadro.js:20-21`) se aplican a **todos los clips** fuera de `CVW`. Si el clip 01, 02 o 04 es una grabación de pantalla, recibe zoom, vibración o encogimiento.
- A la inversa, si una receta activa `cv` (`notas-campo`, `split-abajo`, `fondo-difuminado`), en `CLIPS[2]` superpone `cv_color_tapado.png` o desplaza el video `translateY(-190px)` (`tools/estudio/cuadro.js:8-11,20`) aunque ese clip sea cara o una pantalla distinta.
- En grabaciones de pantalla claras fuera de `CVW`, `tools/estudio/subtitulos.js:27` no añade el contorno oscuro (`enCV`), dejando ilegibles los subtítulos blancos sin caja.

---

## 2. Qué recetas son las peores y por qué

Ordenadas de mayor a menor probabilidad de producir un diseño roto al aplicarse en un video distinto:

1. **`anywayjulia-100-dias`** (`tools/estudio/recetas/index.json:408-455`)
   - **Por qué es la peor:** solo define 4 claves (`trans`, `face`, `sfx`, `stk`) y hereda `sub`, `title`, `cv`, `cta` y `tarj` de lo que había antes. Además, fuerza `encogimiento` en el segundo absoluto `3.4 s` (`catalogo.json:84`), dispara `quiebre-gris` en cada cambio de clip y añade 4 emojis rebotando (`stk: "rebote"`) en todos los títulos.
2. **`allenvert`** (`tools/estudio/recetas/index.json:3-110`)
   - **Por qué falla:** está atada a la estructura de CV en el clip 03. Activa `cv: "notas-campo"` (hojas con `assets/cv_color_tapado.png` y títulos fijos de CV en `cuadro.js:9-10`) y `title: "paso-serif"` (que extiende `TITLES[1]` hasta `c3.start` y `TITLES[2]` hasta `ta` en `escena.js:33,35`, con amarillo fijo `#F2E205`).
3. **`pikacodes-ia`** (`tools/estudio/recetas/index.json:185-257`)
   - **Por qué falla:** combina `cv: "split-abajo"` (parte el clip 03 y sube el video `-190px` asumiendo cara arriba y CV abajo) con `cta: "cta-negro"` (apaga subtítulos desde `CLIPS[3]`, requiere segundos en negro al final y muestra textos/imagen de CV por defecto en `titulos.js:7`).
4. **`thelondonfounder-gusto`** (`tools/estudio/recetas/index.json:259-330`)
   - **Por qué falla:** omite `cv` y `cta` (los hereda), usa `title: "apilado"` (desborde vertical si el gancho tiene muchas palabras), `trans: "corte-color"` (tapa 1,2 s de cada inicio de clip en rojo `#E11D2E`) y `tarj: "collage"` (solo funciona en `CLIPS[1]` con `tarjetas.json`).
5. **`samjohncreates-motion`** (`tools/estudio/recetas/index.json:332-406`)
   - **Por qué falla:** omite `title`, `cv` y `cta` (los hereda), dispara pantalla crema `corte-papel` en cada corte de clip y añade `stk: "formas"` con colores fijos que chocan con otras paletas.

*(Nota: `allenvert-camino` en `recetas/index.json:112-183` es relativamente más estable en diseño visual porque usa `corte-limpio`, pero igual activa `cv: "fondo-difuminado"` en el clip 03 y `tarj: "evidencia"` en el clip 02.)*

---

## 3. Propuesta de arreglo ordenada por impacto (sin implementar)

1. **Alto impacto · Resetear el estado base en `aplicarReceta()` y limpiar `st.tlf`**
   - Al pulsar «Aplicar todo», partir de una base neutra para las categorías de estilo (desactivando `cv`, `tarj`, `stk`, `recurso` si la receta no los pide o si el video no tiene esos datos) y reiniciar `st.tlf = {}` para no arrastrar ajustes de la receta anterior.
2. **Alto impacto · Desacoplar los roles de clip y eliminar tiempos absolutos**
   - Añadir metadatos por clip (por ejemplo `tipo: "cara" | "pantalla" | "cv" | "cierre"`) en lugar de asumir `CLIPS[1]` = tarjetas, `CLIPS[2]` = CV y `CLIPS[3]` = CTA.
   - Evitar efectos de cara sobre clips de pantalla y no crear `CVW` si el video no tiene un clip marcado como CV.
   - Cambiar tiempos absolutos (`escini: 3.4`, `0.3–4.6 s`, `momentos`) a posiciones relativas al clip o al guion, y no disparar pantallas completas automáticamente en todos los cortes cuando el video tiene muchos clips.
3. **Alto impacto · Aislar `st.tlf` por pieza y limpiar `receta_propia.py`**
   - Guardar ajustes finos por pieza (`st.tlf[piezaId]`) para eliminar colisiones de `dur`, `color`, `estira` y `canc`.
   - En `tools/receta_propia.py`, excluir claves dependientes del tiempo del video (`momentos`, `escini`) al guardar una receta propia.
4. **Medio impacto · Conectar colores por defecto a la paleta (`applyPal()`)**
   - Reemplazar hexadecimales fijos en `catalogo.json`, `titulos.js` y `cuadro.js` por variables CSS (`--kw`, `--acc`, `--deep`, `--card`) como valor por defecto, dejando los colores literales del referente solo en el botón «Original».
5. **Medio impacto · Hacer adaptativas todas las piezas de texto**
   - Aplicar `ajusteAncho()` (y tope de líneas/altura) en `una-palabra`, `palabra-color`, `caption-kinetic-slam`, `apilado`, `kicker-serif`, `dos-lineas`, `cta-negro` y `cta-comentario`, evitando `white-space:nowrap` sin ajuste de escala.
6. **Bajo impacto · Validar límites de controles y requisitos de cada receta**
   - Limitar `escini` a `TOTAL`, garantizar `escf2 <= escf1` y mostrar un aviso en la tarjeta de la receta cuando dependa de piezas opcionales ausentes (`tarjetas.json`, `recursos.json`, clip de CV o cierre en negro).
