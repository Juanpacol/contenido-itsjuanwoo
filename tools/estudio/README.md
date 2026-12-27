# Estudio de edición

Un solo Estudio para todos los videos. Se elige el estilo en el navegador y un comando lo convierte en MP4.

## Flujo de un video

1. Preparar el video (una vez): `./tools/estudio/nuevo.sh <slug>`.
   Requiere `videos/<slug>/assets/proxy/*.mp4` y `videos/<slug>/estudio-data.json` (clips y palabras).
2. Abrir el Estudio: `cd videos/<slug> && python3 server.py 4323` y `http://127.0.0.1:4323/estudio.html`.
3. Cortes, en la pestaña **Cortes** (sin `?cortado`): clic en una palabra y Shift + clic en otra quita ese tramo; ⏸ quita una pausa; las muletillas salen en amarillo. Al reproducir, lo quitado se salta. **Guardar cortes** escribe `cortes.json` (solo `quitar`; `solo_negro`, `negro_final`, etc. se siguen editando a mano).
4. Elegir el estilo en el Estudio:
   `cd videos/<slug> && python3 server.py 4323`, abrir `http://127.0.0.1:4323/estudio.html?cortado=1` y pulsar Guardar.
   La selección queda en `videos/<slug>/estudio-seleccion.json`.
5. Sacar el video: en **Final**, "Guardar y renderizar" (o "Solo revisar"), o en la terminal `./tools/video.sh <slug>`.
   La barra de arriba dice si cortes, estilo, horneado y render están al día.
   - `--sin-render`: llega hasta la validación, sin renderizar (unos 20 s).
   - `-o nombre.mp4`: nombre del archivo; si no, usa el siguiente `<slug>_borradorN.mp4`.
   Deja el MP4 y una versión `_ligero` en `videos/<slug>/render/renders/`.

## Qué hace `tools/video.sh`

| Paso | Herramienta | Qué hace |
| --- | --- | --- |
| 1. Cortes | `tools/aplicar_cortes.py`, `tools/realinear.py` | Solo si `cortes.json` o los datos cambiaron, y solo los clips cuyos cortes cambiaron: los demás conservan video y subtítulos (con sus correcciones a mano). Realinea con WhisperX solo los clips recortados. Copia de seguridad en `estudio-data-cortado.json.antes`. |
| 2. Sincronizar | `tools/sincronizar.py` | Copia los clips cortados al render, rehace los enlaces viejos y recodifica proxies solo si cambiaron. |
| 3. Hornear | `tools/hornear.mjs` + `tools/estudio/hornear.js` | Abre el Estudio en Chrome sin ventana y guarda cada cambio de pantalla en `render/bake.json`, con una huella de lo que se horneó. |
| 4. Armar y validar | `tools/armar_render.py`, `tools/validar.py`, `hyperframes check` | Arma `render/index.html` y corta si algo está mal (ver abajo). |
| 5. Render | `hyperframes render` + ffmpeg | MP4 final y versión ligera. El registro queda junto al MP4 (`.log`). |

## Qué revisa `tools/validar.py`

Corta con error si:
- el horneado no corresponde a la selección, los datos, las tarjetas, la paleta, las preferencias o el Estudio actuales (huella en `tools/huella.mjs`);
- la duración horneada no coincide con la de los clips;
- el render tiene más de 1500 piezas (con 3176 el navegador se colgó; avisa desde 600);
- falta algún archivo que usa el render (videos, sonidos, imágenes);
- el render usa una versión vieja de un clip.

Avisa, sin cortar, si una receta usa una pieza que no existe en el catálogo del Estudio. Corta si el catálogo tiene piezas repetidas, controles sin valor por defecto o sonidos sin archivo.

## Cómo está armado el Estudio

`estudio.html` tiene la estructura y el CSS del cuadro de video; el CSS del marco está en `tema.css` (no toca el cuadro y no cuenta en la huella). El código vive en módulos que se cargan en este orden (todos en `tools/estudio/`, planos porque el servidor solo sirve ese nivel):

| Archivo | Qué contiene |
|---|---|
| `catalogo.json` | **Los datos de las piezas**: nombre, descripción, controles de ajuste (con su rango y botones "del original"), sonidos que disparan, el mapa de sonidos y los valores por defecto. Lo leen el Estudio, `armar_render.py` y `validar.py` |
| `nucleo.js` | Estado (`st`), carga del catálogo, `TL()` (valores de ajuste), guardado |
| `escena.js` | Catálogo en memoria (`OPT`), recetas, preferencias, sonido, `rebuild()` |
| `reproduccion.js` | Reproducción y transiciones entre clips |
| `subtitulos.js` / `titulos.js` | Subtítulos y títulos clásicos (cadenas de `if` por id) |
| `piezas-sub.js` / `piezas-titulo.js` / `piezas-trans.js` | Piezas con dibujo propio, registradas por id en `PIEZAS` |
| `cuadro.js` | `frame()`: arma cada cuadro; línea de tiempo y zona segura |
| `panel.js` | Pestañas y paneles de ajuste (se generan desde `catalogo.json`) |
| `salida.js` | Vista previa, eventos de sonido, revisar mezcla, guardar |
| `arranque.js` | Transporte y arranque |

## Agregar una pieza nueva (un estilo, un título, una pantalla…)

1. **Datos** en `catalogo.json`, dentro de `piezas.<categoría>` (`sub`, `title`, `trans`, `stk`, `face`, `cv`, `tarj`, `sfx`…):
   `{"id": "...", "nombre": "...", "desc": "... (de @creador)"}`. Si tiene controles: `"ajustes": {"titulo", "controles": [[clave, nombre, mín, máx, paso, unidad] | [clave, nombre, "color"]], "original": {"etiqueta", "valores"}, "presets": {...}}`, y el valor por defecto de cada clave en `valores`.
2. **Dibujo**: una función en el archivo de su categoría, `PIEZAS.sub["mi-id"]=({gi,t,txt,g,kw})=>html`, `PIEZAS.title["mi-id"]=({T,m,a})=>html` o `PIEZAS.trans["mi-id"]=({CC,CCW})=>html`. Una pantalla completa lleva `"pantalla": true` y `"sonidos": [[segundos, "id"]]` en el catálogo.
3. **Sonidos nuevos**: archivo en `assets/sfx/earshot/<creador>/`, su id en `sonidos` del catálogo y `python3 tools/sfx_index.py`.
4. **Receta** en `recetas/index.json` y fila en `knowledge/biblioteca-estilos.md`.
5. **Calidad**: un caso en `tools/calidad/casos/` y `python3 tools/calidad/comparar.py <caso> --lado` (ver `tools/calidad/README.md`).
6. **Miniatura**: toda pieza visual guarda su imagen de vista previa (`node tools/calidad/miniaturas.mjs <puerto> <categoría>`, fondo gris neutro) o declara `"sin_miniatura": "motivo"` en el catálogo. `validar` avisa si falta.
7. **Anti-parpadeo (subtítulos)**: con el servidor corriendo, `node tools/calidad/parpadeo.mjs <puerto>` debe decir "Sin parpadeo en ningún estilo". Falla si un estilo hace que el Estudio reescriba el subtítulo con HTML idéntico: eso reinicia las animaciones de entrada (pop, barrido) y el subtítulo parpadea en cada palabra. Regla: `PIEZAS.sub[...]` devuelve HTML que solo cambie cuando cambia el contenido; no metas el tiempo `t` en el HTML salvo que el estilo sea animado por tiempo a propósito (como `caption-highlight`).
8. **Comprobar que no rompiste nada antes de commitear**: con el servidor de un video corriendo, `node tools/calidad/instantanea.mjs <puerto> <carpeta>` antes y después, y `python3 tools/calidad/comparar_instantaneas.py <antes> <después>`. Luego `./tools/video.sh <slug> --sin-render`.

`tools/validar.py` revisa que no haya piezas repetidas, que cada control tenga valor por defecto, que cada sonido exista y que las recetas usen piezas del catálogo. La huella del horneado incluye `catalogo.json` y todos los módulos (menos `panel.js` y `cortes.js`, que no cambian lo horneado).

## Referencias (piezas de cada reel)
La galería **Piezas de reels** (Recetas → Piezas de reels) muestra cada reel partido en piezas, con su clip, qué hace y qué material pones tú. «Me gusta: adaptarla a mi video» marca la pieza y copia una frase para pegar en el chat de Claude; «Descartar» la aparta. Las marcas se guardan en `ideas-estado.json`; los botones no cambian ningún video.

1. `python3 tools/efectos.py detectar referencias/<reel>.mp4`: tramos entre cambios de pantalla y hojas de cuadros (con fundidos o zooms suaves puede fallar).
2. Mirando las hojas, describir cada pieza en `efectos/<reel>.json`.
3. `python3 tools/efectos.py clips tools/estudio/efectos/<reel>.json`: un clip por pieza (local, fuera de git).

## Agregar un referente nuevo

1. Analizarlo (`tools/escuchar_referencia.sh`, medir cuadro por cuadro) y agregar sus piezas como se explica arriba.
2. Probar sobre un video **sin guardar** la selección (el autoguardado escribe en `estudio-seleccion.json`); respaldar antes esa selección.
3. `./tools/video.sh <slug> --sin-render` para confirmar que valida.

## Límites conocidos

- `armar_render.py` usa `assets/cv_color_tapado.png` fijo: sirve para videos con CV; otros videos necesitan ajustarlo.
- Si cambias los cortes de un clip, sus subtítulos se recalculan y se pierden las correcciones a mano de ESE clip (queda la copia `.antes`).
- Las muletillas se marcan por texto; los tiempos por palabra de Whisper pueden desviarse unas décimas: escucha antes de quitar.
- El horneado necesita Google Chrome instalado (o la variable `CHROME` con la ruta del ejecutable).

## Miniaturas de las opciones
`node tools/calidad/miniaturas.mjs <puerto> [title sub trans cv cta]` (con `videos/<slug>/server.py <puerto>` corriendo) dibuja cada pieza sobre gris neutro y guarda `tools/estudio/miniaturas/<categoria>-<id>.jpg`. El panel las muestra solo si existen (`onerror` las quita). Las transiciones que no son de pantalla completa no tienen cuadro fijo y no llevan miniatura. Regenerar al cambiar una pieza. Ni las miniaturas ni su CSS (vive en `panel.js`) cuentan en la huella del horneado.
Sin miniatura a propósito: Sobre ti (push-in, viñeta, vibración), tarjetas, stickers y las transiciones de movimiento; una imagen fija no los distingue.

## Texto detrás de ti (recorte de la persona)
Pieza `Títulos > Texto detrás de ti`. Para que el texto pase detrás de tu cuerpo hace falta un recorte del tramo:
`python3 tools/recorte.py <slug> --desde 21.0 --hasta 23.0` (segundos de la línea de tiempo del Estudio, dentro de un solo clip). Usa `hyperframes remove-background` con el modelo local u2net; deja `videos/<slug>/recortes/<id>/NNNN.png` y `recortes/index.json`. Después, hornear de nuevo (el índice cuenta en la huella). El Estudio dibuja el recorte encima del título solo cuando el título activo es "Texto detrás de ti"; el horneado lo guarda como capa `rec` y `armar_render.py` lo copia a `assets/recortes/`. Sin recorte, el texto se ve por delante.

## Tiempos de cada etapa del video
`./tools/video.sh` mide solo cuánto tarda cada etapa (cortes, sincronizar, hornear, armar y validar, render) y lo guarda en `videos/<slug>/render/tiempos.json` (últimas 50 corridas, con la razón entre el tiempo total y la duración del video). No cambia nada del video y nunca lo hace fallar. Para leer lo acumulado: `python3 tools/tiempos.py <slug> resumen` (mediana, mínimo y máximo por etapa). Las mediciones se acumulan cuando se renderiza de verdad; no hay que correr nada extra.


## Laboratorio de variantes (Mis estilos)
Para elegir un estilo propio en vez de copiar el de un referente: generar muchas variantes de una pieza y escoger. Todo local y sin tocar ningún video.
1. `node tools/laboratorio/variantes.mjs <puerto> dos-lineas --n 12` dibuja la pieza con combinaciones de tipografías × paletas (las de `tools/laboratorio/ejes.json`, solo tipografías de `assets/fonts` y colores de la marca). La casilla 0 es siempre el original.
2. `python3 tools/laboratorio/hoja.py dos-lineas` arma la hoja numerada `referencias/laboratorio/title-dos-lineas/hoja.png`.
3. `python3 tools/laboratorio/elegir.py dos-lineas <número> "<nombre>"` la guarda en `tools/estudio/estilos-propios.json`. En Títulos aparece como botón **★ nombre** junto a los ajustes de la pieza, con **Volver al original**. Solo se aplica al video cuando se pulsa.
Para que otra pieza entre al laboratorio: que lea sus tipografías y colores de `TL()` (valores en `catalogo.json`, vacío = aspecto actual), y agregar su entrada en `ejes.json`. Conectadas hoy: títulos `dos-lineas`, `crece`, `apilado` y `texto-detras`; subtítulos `tech-bold`, `minimal`, `palabra-pastilla`, `palabra-gigante` y `palabra-color` (los otros 15 estilos de subtítulo no; los animados por tiempo, como `caption-highlight`, no tienen sentido en una imagen fija). Los subtítulos leen `famS`, `pesoS`, `estS`, `escS` (escala) y `colS` (color; vacío = el que ya tenían) del catálogo mediante `fS()` y `cS()` de `nucleo.js`; en la pestaña Estilo aparece **Mis estilos**. Para subtítulos, `ejes.json` usa `"momento": {"palabra": N}` (una palabra del texto del video) en lugar de un segundo. Las tres últimas leen `famT` (familia), `pesoT`, `estT` (cursiva o normal) y `escT` (escala) del catálogo, más el color que ya tenían; `0` o vacío = lo que la pieza ya hacía, así que su aspecto por defecto no cambia. `base` en `ejes.json` fija valores en todas las casillas (por ejemplo el texto ya escrito) para que la comparación sea justa. `node tools/calidad/evaluar.mjs <puerto> <archivo.js>` evalúa una prueba dentro del Estudio sin tocar selecciones.

## Chat
Botón «💬 Chat» de la barra: escribes el cambio y eliges Sonnet u Opus. `chat.py` llama a Claude Code sin herramientas y le manda tu texto y el estilo actual (no el video ni el audio); `chat.js` revisa cada cambio contra el catálogo y lo aplica, con Deshacer. Cubre subtítulos, títulos, transición, color, efectos sobre ti, sonidos, transiciones y tu receta. No corta, no exporta ni recuerda mensajes anteriores. Cada mensaje gasta de tu plan.

## Inicio: la lista de videos
`python3 tools/estudio/inicio.py` → http://localhost:4300. Muestra cada video con Estudio (menos los de prueba), su miniatura y en qué paso va. Al tocar uno arranca su servidor en un puerto propio y fijo; arriba sale «← Videos» para volver.

## Edítalo con mi estilo
Botón de la barra superior (sale si hay al menos una receta propia): aplica la más reciente, igual que Recetas → Mis recetas → «Aplicar todo». No toca textos ni cortes; se revierte con Deshacer.

## Imágenes sobre ti
Pestaña Efectos → «Imágenes sobre ti»: tocar una imagen de `assets/recursos/` la pone en el momento actual (hasta 3 a la vez, en fila sobre la cabeza). Se guardan en `st.imagenes` ancladas al clip, se dibujan en la capa `#recurso` y se quitan tocándolas en la línea de tiempo. Tamaño y posición salen del reel de referencia (@authenticallynana): 20 % del ancho, 3:4, borde superior al 12 %. La duración (2 s) y la entrada sin animación **no** se pudieron medir en el reel.

## Recursos recomendados (recurso, contador y etiquetas)
Categoría `recurso` del catálogo, pestaña Efectos → "Recursos recomendados" (piezas: Recurso recomendado, Contador de la lista y Etiquetas bajo el recurso). Distinta de "Pruebas en pantalla" (categoría `tarj`, antes "Tarjetas de evidencia": capturas sobre ti que prueban lo que dices). Se dibuja solo si el video tiene `videos/<slug>/recursos.json` (lo genera `tools/plantillas/marcas.py --recursos`; ver tools/plantillas/README.md). Capas: `#recurso` en el Estudio, clave `recurso` en el horneado y `.recurso` en el render; las capturas viven en `videos/<slug>/assets/recursos/`. Los subtítulos suben mientras haya una sección activa (`recursoSubY`). La opacidad y la posición se calculan solo con el tiempo (sin animaciones CSS) para que el horneado coincida con la vista previa. Las miniaturas del catálogo usan una miniatura sintética marcada «de ejemplo» (`tools/calidad/muestra-recurso.json`).

## Mis recetas (el preset de tu gusto)
Cuando un video queda como te gusta, guardas su **estilo** (piezas elegidas y sus ajustes; no los textos ni las palabras) para que el siguiente parta de ahí: `python3 tools/receta_propia.py guardar <slug> "<nombre>" ["nota"]`. Solo lee la selección del video; no cambia ni hornea nada. Se guardan en `tools/estudio/recetas-propias.json` y aparecen en **Recetas → Mis recetas**: «Aplicar todo» o por grupos (subtítulos, títulos, transiciones, efectos, sonidos, cierre, ajustes finos). Solo se aplican al pulsar; nunca tocan los textos de tu video. También: `listar`, `borrar <id>` y `validar` (la suite lo comprueba). Si una receta usa una pieza que ya no existe en el catálogo, `validar` lo dice.

## Barra de edición (línea de tiempo)
- **Arrastra** sobre la barra para recorrer el video (antes solo había clic). El cursor se **pega al inicio de la palabra más cercana** (a menos de 8 px); mantén **Alt** para no pegarse.
- Al pasar el mouse sale una etiqueta con el **tiempo, el clip y la palabra** (⌖ = pegado a una palabra).
- **Zoom:** botones － ＋ y «Ver todo», o **Ctrl + rueda** sobre la barra; la vista sigue al cursor al reproducir.
- **Un fotograma:** botones ‹ 1f / 1f › o teclas **,** y **.** (se asumen 30 fps).
- **Cortar sobre la barra:** **Shift + arrastrar** marca un tramo (se ve en amarillo con su duración). Al soltar, el inicio y el final se **ajustan a los bordes de palabra** (dentro de una pausa se respeta tu posición) y el tramo se quita; si ya estaba cortado, **se devuelve**. Solo dentro de un clip (no cruza al siguiente). **↶ Cortes / ↷ Cortes** deshacen y rehacen, y **Guardar cortes** aparece en la barra cuando hay cambios sin guardar (igual que en la pestaña Cortes). Solo en el Estudio sin cortar; en `?cortado` avisa.
El zoom máximo se limita para que el canvas no pase de ~15 000 px (límite de Safari). Vive en `tools/estudio/linea.js`, cargado desde `cortes.js` y fuera de la huella: no pide rehornear.

## Arrastrar y soltar archivos al Estudio
Arrastra archivos sobre la página (o pulsa **＋ Subir** arriba, o pega una captura con Ctrl+V) y aparecen tres zonas; el destino lo eliges tú, nunca se adivina:
- **Toma de este video** (.mov .mp4 .m4v, hasta 3 GB): se copia a `assets/clips/`, se transcribe con el Whisper local y se agrega a la línea de tiempo (`tools/ingestar_toma.py`); al terminar sale un botón «Recargar para ver la toma». Una a la vez.
- **Recurso (imagen)** (.png .jpg .webp, hasta 25 MB): va a `assets/recursos/`. Pegar una captura con Ctrl+V la guarda aquí como `captura-<fecha>.png`. Ojo: queda guardada y sale en «Imágenes sobre ti», pero **enlazarla a una tarjeta** sigue siendo con `recursos.json` / las marcas del guion.
- **Referencia para el catálogo** (video, hasta 3 GB): solo a `referencias/` (fuera de git). No se aplica a tu video ni se procesa: regla del flujo de referentes.
El servidor escribe a disco por trozos (nunca el archivo entero en memoria), acepta solo desde la propia página del Estudio, mira el contenido real (no la extensión), limpia el nombre (no puede salirse de la carpeta), no sobrescribe (agrega `-2`) y rechaza lo que pase del tope. Cargar `subir.js` desde `cortes.js` y excluirlo de la huella hace que esta función **no pida rehornear** tus videos.

## Meter una toma nueva a un proyecto
`python3 tools/ingestar_toma.py <slug> <archivo.mov|mp4|m4v> [--nombre texto] [--idioma es] [--modelo small|medium] [--sin-transcribir]` copia el video a `assets/clips/NN-nombre.mov`, crea su proxy, lo transcribe con el Whisper local (modelos `small`/`medium`, ya instalados; no descarga nada) y lo agrega a `estudio-data.json` con los tiempos corridos al final del proyecto. No sobrescribe ni cambia las tomas existentes, rechaza lo que no es video y, si algo falla a medias, borra lo que copió. Límite: con audio sin voz (música o tono) Whisper puede inventar palabras; revisa los subtítulos de esa toma.

## Ritmo visual y sonoridad por plataforma
- `python3 tools/calidad/reglas.py <slug>` informa los **cambios visuales por minuto** del video horneado y el tramo más largo sin ninguno. Cuenta títulos, ventanas de CV, transiciones y **saltos de corte** (tramos quitados en el interior de un clip; los recortes en el borde de un clip no se ven y no cuentan). Sale de `render/bake.json` (lo que se renderiza) y `cortes.json`. Es una cifra, no un juicio: no hay rango aprobado todavía.
- `python3 tools/audio_medir.py <slug> --plataforma instagram` propone la ganancia hacia el objetivo de esa plataforma (`reglas-edicion.json` → `audio.plataformas`). Hoy solo `instagram` = −14 LUFS: es lo que más citan las guías, pero **Meta no publica una especificación** y algunas fuentes dicen −16. Sin `--plataforma` el objetivo sigue siendo −16.

## Revisiones por marca de tiempo
`python3 tools/revisiones.py <slug> "0:12 el subtítulo tapa la cara" "1:05 sobra una pausa"` (o `--archivo notas.txt`) convierte cada nota en: el **clip** y el segundo dentro de él, la **frase** que se dice ahí, las **piezas activas** del Estudio y a qué parte del sistema corresponde (subtítulos, títulos, transiciones, recursos, audio o cortes). Usa los tiempos del **video final** (con los cortes), como los ves al reproducir; avisa si caen junto al borde de un clip. **Solo ubica**: no cambia el video ni la selección.
**Guardar con alcance:** añade `--guardar --alcance video|pieza|perfil` (y `--pieza <id>` si el tema es ambiguo): `video` = solo este video; `pieza` = esa pieza del Estudio (por defecto la activa en ese segundo); `perfil` = regla permanente, además se anota en `knowledge/correcciones.md`. Todo va a `tools/estudio/notas.json`. `python3 tools/calidad/reglas.py <slug>` muestra al final las notas que aplican a ese video (las de perfil, siempre). `--listar` y `--borrar <id>` las administran. Si el tema de la nota no se reconoce, lo dice en vez de adivinar.

## Audio: medir y proponer (nunca aplicar solo)
`python3 tools/audio_medir.py <slug> [--copia-prueba]` mide el audio de cada clip con ffmpeg: **sonoridad** (LUFS), **pico real** (dBTP), **recorte**, **ruido de fondo** (percentil 10 de ventanas de 0,1 s) y la **relación voz/ruido**, y propone la ganancia y una cadena de filtros (pasa-altos + ganancia + limitador). También mide archivos sueltos: `--archivo a.wav b.mp4`. **No cambia ningún audio** (tu regla #5: mantener el audio original): con `--copia-prueba` escribe una copia en `videos/<slug>/audio-pulido/` solo para que la escuches; no reemplaza nada ni entra al render. Un clip en silencio total se avisa en vez de romper. Los umbrales (pico −1 dBTP, −20 a −12 LUFS, ruido −50 dBFS, relación 25 dB, objetivo −16 LUFS) son valores iniciales NO medidos en tus videos, en `reglas-edicion.json` → `audio`. El «ruido de fondo» es una estimación: incluye respiraciones y pausas de voz bajas.

## Propuesta de cortes desde la transcripción
`python3 tools/proponer_cortes.py <slug> [--muletillas] [--salida propuesta.json]` marca lo que conviene quitar: **palabras repetidas** («de de»), **tomas repetidas** (se propone quitar la primera, conservar la última; la toma completa, no un pedazo) y **pausas largas** (> 0,8 s, dejando 0,15 s de respiro a cada lado). Cada tramo trae su motivo y una confianza (media = suele ser un error real; baja = a veces es un respiro). **Solo propone**: nunca escribe `cortes.json` ni toca el video; tú revisas y pasas a mano los tramos que quieras. Usa los segundos relativos a cada clip, como `cortes.json`, y no repite lo ya cortado. Los umbrales están en `tools/estudio/reglas-edicion.json` → `cortes` (valores iniciales, no medidos en tus videos).

## Cómo se aplican las recetas y los roles de clip
- **Recetas completas sin arrastre:** al aplicar una receta completa (tanto en `aplicarReceta` de `escena.js` como en `aplicarRecetaPropia` de `panel.js`), `reiniciarEstilo()` devuelve a `DEF` todas las piezas de estilo que la receta no declara, limpia los ajustes finos (`st.tlf`, salvo que la receta los traiga) y reinicia `st.sfxMap`. Así no se heredan piezas ni ajustes de la receta anterior.
- **Detección del clip de CV (`rolCV()`):** en `escena.js`, `rolCV()` busca el clip marcado con `tipo: "cv"` en `estudio-data.json` o el que menciona al menos 3 secciones de un CV (`REG`). El clip inmediatamente anterior toma el rol de tarjetas (`C2`) y el siguiente el de cierre (`C4`). Si no hay clip de CV, no se generan ventanas de CV (`CVW`), ni títulos 2 y 3, ni cierre de CV.
- **Gancho automático sin clip de CV:** si no hay clip de CV y el gancho sigue sin editar (con los textos por defecto de `DEF.texts`), el gancho se arma con las primeras palabras del video (antes de 4,6 s, hasta 7 palabras; si hay al menos 3, las 3 primeras van en mayúsculas y el resto como acento).

## Bordes de las tomas y subtítulos (antes de cortar)

- `python3 tools/recortar_bordes.py <slug> [--aplicar]` mide el silencio del inicio y del final de cada toma en el audio y lo quita. Sin esto, cada unión suma el silencio del final de una toma más el del inicio de la siguiente y el corte se nota. Mueve al borde de la voz las palabras que Whisper ubicó antes de que se dijeran, para que el corte no las borre de los subtítulos. No toca el audio.
- Si cambias `cortes.json` y los subtítulos no se rehacen, borra `estudio-data-cortado.json` (el firmado de cada clip lo reutiliza).
- `.venv-whisperx/bin/python tools/alinear_original.py <slug>` ajusta con el audio los tiempos de `estudio-data.json` (útil cuando una palabra aparece lejos de donde se dice). Si WhisperX no ubica alguna palabra del clip, lo deja como estaba.

## Formato de receta (v2)
Los referentes (`recetas/index.json`) y las recetas propias (`recetas-propias.json`) usan un solo formato; `python3 tools/receta_esquema.py validar` lo comprueba y `migrar` pasa una receta v1 a v2 (lo que ella no declara queda apagado con `null`: una receta solo lleva lo que tiene su reel; los ajustes salen de los valores por defecto y `recurso` queda vacío). El campo opcional `falta` lista lo que el reel hace y el catálogo todavía no tiene. Solo lee, salvo `migrar --escribir`.
- `esquema: 2`, `id`, `nombre`, `origen` (`"referente"` o `"propia"`) y `fuente` opcional (el link, `"video <slug>"` o `"archivo"`).
- `piezas` trae **siempre** las 9 categorías (`sub, title, trans, face, cv, cta, tarj, stk, sfx`) y los 7 ajustes (`base, color, pal, logos, recurso, subY, titleY`). En una categoría, `null` significa **apagada**; en `face` y `sfx`, `null` y `[]` también. Los ajustes no aceptan `null`. `tlf` es opcional (si falta, al aplicar todo queda vacío).
- Al aplicar, el Estudio traduce `null` a la pieza «ninguna» de cada categoría (`NULO` en `nucleo.js` y en `receta_esquema.py`):

| categoría | `null` se guarda como |
|---|---|
| sub, title, cv, cta | `"ninguno"` |
| trans | `"corte-limpio"` |
| face, sfx | `[]` |
| tarj | `"ninguna"` |
| stk | `"ninguno"` |

- Aplicar una receta **completa** fija también `pal`, `logos`, `subY` y `titleY` (pisa la altura ajustada a mano); los botones «Solo …» no los tocan.
- `colores` (opcional): `{<parámetro del catálogo>: "acento"|"fondo"|"texto"|"tinta"}`; se resuelve con la paleta del video (`--kw`, `--card`, `--cardT`, `--deep`). Lo ajustado a mano (`st.tlf`) gana.
- `tiempos` (opcional): `escini` (`gancho_inicio`, `gancho_fin` o `frase_clave` con `palabra` y `clip`, más `desfase_s`) y `momentos` (`cada_n_planos` o `frases`). Si un ancla no se encuentra, se omite y sale en los avisos de gráficos.
- `reglas_medibles` (opcional): `ritmo_plano_s`, `pausa_max_s`, `color_unico`; `reglas.py` las informa como «info».
- **Tipo de clip:** el selector de la pestaña Efectos («Tipo de cada clip») guarda `st.tipoClip[id]` = `cara`, `pantalla` o `b-roll`. Un clip de pantalla no recibe los efectos de cara (zoom, encogimiento, viñeta, temblor); el b-roll sí.
- Pruebas: `python3 tools/calidad/prueba_receta.py` y `node tools/calidad/adaptacion_receta.mjs` (proyecto sintético fuera de `videos/`).
