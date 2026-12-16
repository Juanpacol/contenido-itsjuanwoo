# Estudio de edición

Un solo Estudio para todos los videos. Se elige el estilo en el navegador y un comando lo convierte en MP4.

## Flujo de un video

1. Preparar el video (una vez): `./tools/estudio/nuevo.sh <slug>`.
   Requiere `videos/<slug>/assets/proxy/*.mp4` y `videos/<slug>/estudio-data.json` (clips y palabras).
2. Cortes: editar `videos/<slug>/cortes.json` (por clip: `quitar`, `quitar_datos`, `congelar_final`, `negro_final`, `solo_negro`).
3. Elegir el estilo en el Estudio:
   `cd videos/<slug> && python3 server.py 4323`, abrir `http://127.0.0.1:4323/estudio.html?cortado=1` y pulsar Guardar.
   La selección queda en `videos/<slug>/estudio-seleccion.json`.
4. Sacar el video: `./tools/video.sh <slug>`.
   - `--sin-render`: llega hasta la validación, sin renderizar (unos 20 s).
   - `-o nombre.mp4`: nombre del archivo; si no, usa el siguiente `<slug>_borradorN.mp4`.
   Deja el MP4 y una versión `_ligero` en `videos/<slug>/render/renders/`.

## Qué hace `tools/video.sh`

| Paso | Herramienta | Qué hace |
| --- | --- | --- |
| 1. Cortes | `tools/aplicar_cortes.py`, `tools/realinear.py` | Solo si `cortes.json` o los datos cambiaron. Guarda las palabras anteriores en `estudio-data-cortado.json.antes` y realinea los subtítulos con el audio (WhisperX). |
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

Avisa, sin cortar, si una receta usa una pieza que no existe en el catálogo del Estudio.

## Agregar un referente nuevo

1. Agregar sus estilos al catálogo `OPT` de `estudio.html` (cada opción: `[id, nombre, descripción, visible]`) y su dibujo en `capHTML` o `titleHTML`.
2. Sonidos en `assets/sfx/earshot/<creador>/` y su mapa en `SFXF` de `tools/armar_render.py`; luego `python3 tools/sfx_index.py`.
3. Receta en `recetas/index.json` y fila en `knowledge/biblioteca-estilos.md`.
4. `./tools/video.sh <slug> --sin-render` para confirmar que valida.

## Límites conocidos

- `armar_render.py` usa `assets/cv_color_tapado.png` fijo: sirve para videos con CV; otros videos necesitan ajustarlo.
- Si se corren los cortes de nuevo, las palabras se recalculan desde cero; las correcciones a mano de subtítulos se pierden (queda la copia `.antes`).
- El horneado necesita Google Chrome instalado (o la variable `CHROME` con la ruta del ejecutable).
