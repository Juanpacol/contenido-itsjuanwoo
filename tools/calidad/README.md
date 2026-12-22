# Ciclo de calidad de piezas

Mide qué tan fiel es una pieza del Estudio frente al cuadro del reel del que salió, y ajusta un parámetro hasta que coincidan. No toca ninguna selección de video: todo se dibuja en una página temporal con el autoguardado apagado.

## Comparar una pieza
`python3 tools/calidad/comparar.py <caso> [--ajustar parametro:metrica] [--lado]`

- Sin `--ajustar`: dibuja la pieza y muestra original, nuestra y diferencia en ancho, alto (relativo al ancho del cuadro) y posición. "ok" = dentro de ±5 %.
- Con `--ajustar gtam:ancho`: repite hasta 5 veces cambiando `gtam` (de `TLF0` en `estudio.html`) hasta que el ancho coincida con ±3 %, e imprime el valor recomendado. Hay que pasarlo a mano al valor por defecto.
- `--lado`: deja `referencias/comparacion_<caso>.png` con el original a la izquierda y nuestra pieza a la derecha.
- `--superponer`: deja `referencias/superposicion_<caso>.png` con las dos siluetas una sobre otra (rojo: solo el original, azul: solo la nuestra, blanco: coinciden) y una mezcla al 50 % de los recortes. Imprime el solape (IoU). Se alinean por la esquina de la caja y el ancho, así que mide forma y distribución, no posición; una tipografía distinta lo baja aunque el tamaño coincida. Úsalo para ver *dónde* difiere (alineación de líneas, grosor, interlineado), no como nota única.

## Un caso (`tools/calidad/casos/<caso>.json`)
- `referencia`: video, segundo, caja `[x0,y0,x1,y1]` (fracciones) y color de la tinta (`azul`, `oscuro`, `naranja`, `claro`).
- `nuestro`: color de nuestra tinta (`rojo`, `oscuro`…) y, si hace falta, su `caja`. `color_marca: true` si el color se adaptó a la marca.
- `estado`: cambios a la selección (solo en la página), `tlf`: ajustes de la pieza, `palabras`: texto de prueba `[[inicio, fin, "texto"]]`, `t`: segundo a dibujar.
- `fondoNeutro: true` oculta el video y pone gris, para medir solo la pieza.

## Qué fuente se parece
`python3 tools/calidad/fuentes.py <video> <segundo> <texto> <x0,y0,x1,y1> <color>`
Prueba todas las fuentes instaladas en este equipo y ordena por parecido de forma. Marca aparte las fuentes libres (las que sí podemos empaquetar con el video). Las del sistema de Apple no se copian al proyecto.

## Límites
- Compara forma, tamaño y color, no si se ve bien en tu video: eso lo decides tú sobre la imagen lado a lado.
- La tipografía exacta del creador no se puede saber; se elige la libre más cercana.
- No compara sonido ni movimiento todavía.

## Capturas de la interfaz del Estudio
`node tools/calidad/captura_estudio.mjs [carpeta]` guarda una imagen de la pantalla completa por pestaña (por defecto en `referencias/ui-capturas`, fuera de git), sobre un proyecto sintético. Sirve para comparar antes y después de un cambio de interfaz. `--verificar` es la comprobación de la suite.

## Prueba anti-parpadeo de subtítulos
`node tools/calidad/parpadeo.mjs <puerto> [estilo ...]` simula 15 s de reproducción con cada estilo de `piezas.sub` y cuenta las reescrituras de `#cap` con HTML idéntico al anterior. Esperado: 0 en todos (sale con código 1 si no). Correrla cada vez que se agregue un estilo de subtítulo nuevo. Origen: el Estudio reescribía el grupo de palabras completo en cada palabra y reiniciaba animaciones (`caption-clip-wipe`: 24 de 38 escrituras idénticas).

## Las pruebas parten de un estado limpio
`capturar.mjs`, `miniaturas.mjs` y `parpadeo.mjs` empiezan siempre del estado por defecto del Estudio (`DEF`), no de la selección guardada del video: así el resultado no cambia según lo que estés probando en tu video. `comparar.py` reintenta hasta 3 veces si la página del Estudio carga lenta.

## Suite de salud del sistema
`python3 tools/calidad/suite.py` (~2 min, solo cómputo local, no toca ningún video tuyo) corre todo junto y sale con código 1 si algo falla: sintaxis de todo, JSON del catálogo, resolver las marcas del reel, la prueba de punta a punta (`prueba_sistema.sh`: `video.sh` con render en un proyecto aparte), `validar`, el comprobador de reglas, la carga del servidor bajo ráfaga, el anti-parpadeo de los estilos y los casos de calidad contra su línea base (`linea-base.json`: falla si ancho o alto se mueven más de 2 puntos). `--rapida` salta la prueba de punta a punta y los casos. `--actualizar-base` guarda las cifras actuales como línea base: solo después de verificar a mano que están bien. **Correrla antes de unir cualquier cambio a `main`.**
Verificado que detecta: se sabotea a propósito el alto de "Texto detrás de ti" y falla con «alto_w −0,6 % → +14,7 %»; se vuelve al servidor sin el arreglo de la cola de conexiones y falla con 157 de 400 peticiones.

