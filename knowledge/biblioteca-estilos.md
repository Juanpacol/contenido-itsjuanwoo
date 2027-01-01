# Biblioteca de estilos del Estudio

Todo lo que el Estudio ofrece (tools/estudio/estudio.html) y de dónde salió. Cada vez que Juan Pablo comparte un video que le gusta, el analista de referentes saca las técnicas y las agrega aquí y al Estudio, para usarlas en cualquier video.

## Regla del flujo de referentes (no se negocia)
Cuando Juan Pablo comparte un reel, el trabajo es **mirar la referencia, copiar el efecto y dejarlo en el catálogo**. Nada más.
- **Sí:** ver el reel, medir el efecto, crear la pieza y la receta en el catálogo, compararla con la referencia (lado a lado, fondo neutro) y mostrarle esa comparación.
- **No, salvo que lo pida con esas palabras:** aplicar nada al video que está editando, hornear, renderizar, recortar o procesar clips de su video, probar la pieza sobre su video, ni ofrecer "probar el render" o "probarlo en tu video". Tampoco proponer eso como siguiente paso.
- Las pruebas se hacen en una página temporal sobre gris neutro (`tools/calidad/capturar.mjs`, `comparar.py`) o con los clips del propio reel, que son locales y no están en git. Si una prueba necesita un clip de su video, se dice y se pregunta antes.
- Si el código del Estudio cambia y `validar` pide hornear, se deja así y se le avisa en una línea. No se hornea por cuenta propia.
- **Cada pieza nueva guarda su imagen de vista previa** (miniatura) para poder identificarla en el Estudio: `node tools/calidad/miniaturas.mjs <puerto> <categoría>` deja `tools/estudio/miniaturas/<categoría>-<id>.jpg`, y se sube con la pieza. Si una pieza es movimiento y una imagen fija no la distingue, se declara en el catálogo con `"sin_miniatura": "motivo"`. `validar` avisa de toda pieza visual sin miniatura ni motivo.
- Al cerrar cada referente se dice qué quedó en el catálogo, qué no se pudo copiar y qué no se tocó del video.

## Recetas
Cada creador nuevo se guarda como receta en tools/estudio/recetas/index.json. Una receta tiene las piezas (las opciones del Estudio que usa), las reglas (su forma de editar: ritmo de cortes, cuándo entra cada cosa), las medidas tomadas del video y lo que no se pudo medir. En la pestaña Recetas se aplica completa o pieza por pieza.

## Ficha obligatoria de cada referente
Cada receta lleva una ficha con estas 5 partes. Lo que no se pudo medir se dice.
1. **Tipografía:** qué familia (sans, serif, cursiva, mono), peso, espaciado, mayúsculas o minúsculas, cuántas palabras por subtítulo, dónde va, y la jerarquía (cuántos tamaños por pantalla). Se indica la fuente libre con la que la aproximamos.
2. **Colores y contraste:** los colores medidos en los cuadros (hex), en qué va cada uno (subtítulo, palabra clave, fondo, acento) y la regla de contraste que sigue.
3. **Transiciones:** cuáles usa, de qué tipo (mirar los cuadros consecutivos, no solo el brillo; ya nos equivocamos al llamar disuelto a un empuje) y cuánto duran en cuadros (diferencia entre cuadros a 30 fps).
4. **Sonido:** música, efectos y en qué momento caen. Para captar el audio sin que Juan Pablo grabe nada: en Chrome, sobre el reel, `video.captureStream()` con volumen 0,01 (graba el audio real casi sin sonar), MediaRecorder y descarga como .webm; pasarlo a referencias/<creador>.mp4. (WebAudio con createMediaElementSource sale en silencio; un fetch a localhost lo bloquea Instagram.) Con el archivo en referencias/, correr `./tools/escuchar_referencia.sh referencias/<archivo>`: separa voz y efectos (Demucs), lista cada sonido con su segundo y tipo, cuenta cuántos cortes llevan sonido y deja sheet.png. Sin grabación se marca como no medido.
5. **Qué causa el impacto:** por qué retiene (gancho, circuitos abiertos, ritmo de cambios, prueba visual, cierre).

## Regla del Estudio: no crear pestañas por referente
Todo referente nuevo entra en las pestañas que ya existen (Recetas, Estilo, Títulos, Transiciones, Efectos, Sonido). Las piezas se marcan "de @creador" y los sonidos van en un grupo con su nombre dentro de la biblioteca de Sonido. La línea de tiempo del creador va como reglas dentro de su tarjeta de Recetas. Si algo no cabe en una pestaña existente, preguntar antes de crear otra.

Medidas por código: `python3 tools/medidas.py referencias/<nombre>.mp4` escribe `referencias/<nombre>/medidas.json` por capas (solo lee el reel; `--sonido` corre Demucs; PySceneDetect es opcional en `.venv-scenedetect`). Los umbrales de rea-video no están medidos en nuestros reels.

## Cómo se agrega un referente
1. Ver el video en el navegador sin iniciar sesión y sacar cuadros cada pocos segundos, con primeros planos donde haya texto o efectos. Para grabarlo con su audio: `node tools/grabar_referencia.mjs <url> <nombre>` (queda en referencias/<nombre>.mp4, local y fuera de git). Para un video de YouTube largo (curso, tutorial) basta su transcripción pública: `node tools/transcribir_youtube.mjs <url o id> <nombre>` (queda en referencias/<nombre>-transcripcion.txt; no descarga el video).
2. Anotar por categoría: subtítulos, títulos, transiciones, efectos sobre la cara, efectos sobre pantallas o documentos, color, stickers u overlays y sonido. Decir qué no se pudo medir (por ejemplo, el audio).
3. Adaptarlo a la marca: tipografías de assets/fonts, colores con la paleta híbrida (gusto-visual.md). No copiar un diseño ajeno tal cual.
4. Medir la forma de editar: cortes (diferencia entre cuadros cada 0,2 s), duración de cada toma, cuándo entra cada texto o tarjeta.
5. Agregarlo (con su miniatura) como opción nueva en el arreglo OPT del Estudio (sub, title, trans, face, cv, color, sfx, stk) y escribir su fila abajo.
6. Escribir la receta en tools/estudio/recetas/index.json con el creador, el link, las piezas, las reglas y las medidas.
7. Mostrarle capturas de la pieza en el Estudio (vista previa sobre gris neutro o página temporal). No se prueba sobre su video: ver la regla del flujo arriba.
8. Antes de darlo por bueno: crear un caso en tools/calidad/casos/ y correr `python3 tools/calidad/comparar.py <caso> --lado --superponer` (y `fuentes.py` para la tipografía). Ajustar los valores por defecto hasta que ancho y alto queden dentro de ±5 % y mostrarle a Juan Pablo la imagen lado a lado. Guía: tools/calidad/README.md.
9. Si el estilo es un subtítulo, correr `node tools/calidad/parpadeo.mjs <puerto>` (servidor de un video corriendo): debe dar 0 escrituras idénticas en todos los estilos. Un estilo que reescribe el mismo HTML reinicia sus animaciones y parpadea en cada palabra.

## Referentes analizados
| Fecha | Referente | Qué se tomó | Dónde quedó en el Estudio |
|---|---|---|---|
| 2026-12-15 | nicolebrener_digital (Estudio de reels) | Línea de tiempo con marcadores, zona segura de Instagram, avisos, deshacer y rehacer, estilos base Pop/Clean/Bold/Impacto, subtítulos Arco y Cine, color de imagen, stickers | Estructura del Estudio; Estilo; Color; Títulos (stickers) |
| 2026-12-15 | _arianmy (edición con Claude) | Archivo de gusto visual, paleta tomada del entorno, sans blanca más una palabra en serif cursiva, etiqueta espaciada con título serif grande | Paleta; subtítulo "Entorno"; título "Etiqueta espaciada + serif grande"; knowledge/gusto-visual.md |
| 2026-12-15 | danie1q (CV para diseño de producto) | Subtítulos mínimos, nota escrita letra por letra, documento sobre fondo difuminado, logos reales al nombrar empresas (pendiente) | Subtítulo "Minimal limpio"; título "Nota escrita"; CV "Hoja sobre fondo difuminado"; pestaña Sonido |
| 2026-12-15 | kovaksl (TikTok, sonido con Claude Code) | Earshot, Openverse y el método de Real SFX | Pestaña Sonido: momento por sonido y biblioteca |
| 2026-12-15 | allenvert (system design en 3 pasos) | Receta completa: subtítulo Tech blanco, encabezado del paso en serif, gancho con cursiva amarilla, disuelto corto, hojas de notas de campo, cierre con visor | Pestaña Recetas; Estilo; Títulos; Transiciones; Efectos (CV) |
| 2026-12-15 | heigijeong · ElevenLabs (cómo editar captions) | Estilo de título 'Dos líneas': línea corta en sans blanca + palabra clave grande en serif cursiva, escrita letra por letra (~16 letras/s, medido ~12), con stickers que aparecen al final (corazón, carpeta, cursor). Entrada del tipo máquina de escribir, sin rebote | Pestaña Títulos (estilo 'Dos líneas: sans + serif grande'); colores de marca (blanco + amarillo) |
| 2026-12-15 | pikacodes (IA para lo aburrido, parte 3) | Receta completa: títulos en dos líneas, subtítulo de 2 a 4 palabras, pantalla dividida, 18 cortes en 39,6 s y 3 sonidos extraídos (swish, campanita, cristal); cierre sobre negro con frase en dos líneas, sticker animado y chispas (cta-negro) | Recetas; Sonido (campanita y cristal nuevos); swish como mapa de 'whoosh' |
| 2026-12-17 | anyway.julia (100 días siendo influencer) | Tres pantallas que ALTERAN el video: giro en gris desenfocado con texto que se acumula, franja de video con palabra gigante y golpe a blanco y negro con una palabra en mayúsculas. Ficha escrita por Antigravity y verificada contra mediciones, más el encogimiento escalonado del video (lote 2). y los íconos con rebote (lote 3, tras corregir que los stickers no llegaban al render). 2 efectos más quedaron anotados sin construir | Transiciones: «Quiebre en gris con texto», «Video en franja con palabra gigante», «Golpe a blanco y negro»; Efectos sobre ti: «Encogimiento escalonado»; Títulos → stickers: «Íconos con rebote»; receta «anywayjulia-100-dias» |

## Recursos
- **Logos (assets/logos):** de Simple Icons (licencia CC0), salvo aws.svg y linkedin.svg, que vienen de Wikimedia Commons. Son marcas de sus dueños: se usan solo para nombrar la herramienta, nunca como si fueran patrocinio. Falta Canva (no estaba disponible). El Estudio los muestra cuando dices el nombre (tabla LOGO en estudio.html).
- **Efectos de sonido (assets/sfx):** son 43 y el Estudio los lista desde index.json. Después de agregar sonidos, correr `python3 tools/sfx_index.py`.
  - `earshot/film` y `earshot/itsjuanwoo`: hechos con Earshot (MIT, github.com/Leonxlnx/earshot), instalado en `.venv-earshot`. Para uno nuevo: `.venv-earshot/bin/earshot make "descripción en inglés" -o assets/sfx/earshot/itsjuanwoo/nombre.wav`. Earshot no entiende todas las palabras; revisa lo que imprime.
  - `openverse`: grabaciones reales CC0 de Freesound encontradas con Openverse (créditos en openverse/CREDITOS.md). Buscar solo con license=cc0.
  - Raíz de la carpeta: los primeros sonidos, hechos por nosotros con código.
  - Método tomado de Real SFX (Clipwing, sin licencia, no instalado): detectar los momentos del video, poner cada sonido en el cuadro exacto, mezclarlo debajo de la voz y entregar también la pista de efectos por separado.

## Pendientes
- Logo de Canva.

- **allenvert · camino** (segunda receta, reel de 53 s): voz en off sobre un plano fijo, una palabra grande abajo, tarjetas reales de evidencia arriba, 20 cortes secos de 1 cuadro, música lo-fi 10 dB bajo la voz. Efecto 'Tarjetas de evidencia' (pestaña Efectos, clip 02): medido cuadro a cuadro, las tarjetas entran a corte seco (sin animación, 1 cuadro) en un grupo que se acumula sobre la cabeza y se solapa, cada una pegada a una palabra; sonido: burbuja suave a ~1,37 s y swish de 0,25 s, extraídos a assets/sfx/earshot/allenvert-camino/. Las imágenes salen de videos/<slug>/tarjetas.json (solo capturas reales; sin imagen se ve un marcador y no entra al render).
| 2026-12-16 | thelondonfounder (cómo desarrollar buen gusto) | Receta completa: gancho que se apila palabra por palabra, subtítulo de una palabra en bloque de color, corte a pantalla de color con palabra manuscrita, collage que se llena de a uno; 4 sonidos (clic por palabra, latigazo, obturador, gota). Color adaptado de azul #2D4BF7 a rojo de marca | Recetas; Estilo (palabra-color); Títulos (apilado); Transiciones (corte-color); Efectos (collage); Sonido (grupo thelondonfounder); fuente Caveat |
| 2026-12-16 | sam.john.creates (motion graphics con Claude) | Receta: palabra gigante con sombra sobre cámara, pantalla de papel crema con palabra negra gigante, formas de marca (círculo, cuadrado, triángulo); 4 sonidos (whoosh grave, subida corta, golpe seco, whoosh de pantalla). Pendientes: caja de texto con cursor, grabación con zoom, cuadrícula final | Recetas; Estilo (palabra-gigante); Transiciones (corte-papel); Títulos (formas); Sonido (grupo samjohncreates) |
| 2026-12-16 | sam.john.creates (segunda pasada, cuadro por cuadro) | Piezas nuevas: Pastilla de color (Estilo), Letras que crecen (Títulos), pantalla de color gruesa con estilos naranja/negro y Montserrat Black (Transiciones). Pendientes: texto detrás del sujeto, glitch RGB, destello térmico | Estilo; Títulos; Transiciones |
| 2026-12-16 | sam.john.creates (texto detrás del sujeto) | Pieza nueva: Texto detrás de ti (Títulos) + tools/recorte.py (recorte de persona con modelo local). Pendiente: el destello térmico amarillo/morado | Títulos |
| 2026-12-17 | reel de 3 cursos (DzV8EyqJu, toma única) | Piezas nuevas: Recurso recomendado, Contador de la lista y Etiquetas bajo el recurso (Efectos → Recursos recomendados; las antiguas "Tarjetas de evidencia" pasan a llamarse "Pruebas en pantalla"), con subtítulos que se apartan; guion con marcas (tools/plantillas). Pendiente: desfase por tipo, tipografía de YouTube, camino completo con un video real | Efectos |

## Pintura y collage (propia)
Video de imágenes con música, sin persona a cámara: `knowledge/receta-pintura-cafe.md`.
