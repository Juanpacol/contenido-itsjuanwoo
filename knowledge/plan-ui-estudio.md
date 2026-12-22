# Plan del rediseño de la interfaz del Estudio (2026-12-22)

Tema: solo oscuro (decidido por Juan Pablo). Dirección visual: `estilo-ui-estudio.md`. Análisis de la referencia: `ui-referencia-estudio.md`.

## Reglas para cada cambio
- Una solicitud de cambios (PR) por paso, en su rama `Juanpacol/ui-NN-nombre`, con commits pequeños: cada commit deja el Estudio funcionando.
- Para unir: `python3 tools/calidad/suite.py` en «TODO EN ORDEN», capturas antes y después en la descripción del PR (sin datos privados) y OK de Juan Pablo. Claude une; al unir se borra la rama.
- Solo cambia el marco del Estudio. El cuadro de 324×576, los estilos de las piezas y el MP4 no cambian.
- Cada paso se puede revertir solo, revirtiendo su unión.
- Un paso no empieza hasta que el anterior esté unido.

## Pasos
| # | Rama | Cambio | Commits | Toca | Listo cuando |
|---|---|---|---|---|---|
| 0 | `ui-00-linea-base` | Captura de la pantalla completa del Estudio, pestaña por pestaña, sobre un video de prueba | herramienta de captura; prueba | `tools/calidad/` | hay capturas de las 9 pestañas y repetir da lo mismo |
| 1 | `ui-01-tema` | `tema.css` (colores, radios, sombras, curva, duraciones, `.vidrio`, `.pastilla`, `.tarjeta`, `.entra`, `prefers-reduced-motion`) y TODOS los cambios de `estudio.html`: enlace, estilos base, cabecera sin «CV v2», zonas para los pasos 3 y 6 | variables; estilos base; cabecera y contenedores | `tema.css`, `estudio.html`, `server.py` si no sirve CSS, `tools/huella.mjs` | se ve con el tema, contraste de texto ≥ 4,5:1, huella incluye `tema.css` solo si afecta al horneado (se verifica) |
| 2 | `ui-02-componentes` | Los colores y estilos escritos en el código pasan a las clases del tema | un commit por archivo | `panel.js`, `cortes.js`, `linea.js`, `subir.js` | no quedan colores sueltos en esos archivos |
| 3 | `ui-03-fases` | Las 9 pestañas agrupadas en Cortes · Estilo · Exportar, con indicador deslizante | agrupación; indicador | `panel.js`, `cortes.js` | todo lo que hoy se hace se puede hacer, en máximo un clic más |
| 4 | `ui-04-ruido` | Atajos y textos de ayuda detrás de `?`; favoritos y ocultos en un menú; tarjetas con miniatura y ★ ✕ al pasar el mouse | ayuda; menú; tarjetas | `panel.js`, `linea.js` | todo sigue accesible también con teclado |
| 5 | `ui-05-movimiento` | Entradas de panel y tarjetas, acordeones, cambio de fase y progreso de render por etapas | entradas; acordeones; progreso | `panel.js`, `cortes.js`, `tema.css` | sin saltos, apagado con `prefers-reduced-motion`, la reproducción no se frena |
| 6 | `ui-06-linea-tiempo` | Línea de tiempo abajo a todo el ancho, una pista por color | disposición; dibujo de pistas | `linea.js`, `tema.css` | cortar, deshacer y guardar cortes funcionan igual |

## Riesgos
- `estudio.html` está en la huella del horneado: cambiarlo obliga a volver a hornear. Se concentra en el paso 1; si un paso posterior necesita tocarlo, se avisa antes. No hacer el paso 1 con un video a medio exportar.
- Las pruebas actuales miran el contenido del video, no la interfaz: por eso el paso 0 va primero y cada PR lleva capturas. Antes del paso 3 se añade una comprobación de que cada control sigue existiendo.
- El vidrio (`backdrop-filter`) puede frenar la reproducción: se mide en el paso 1 y, si frena, los paneles quedan opacos.

## Supuestos que Juan Pablo puede cambiar
Línea de tiempo abajo a todo el ancho; 3 fases con «Recetas» como primera opción dentro de Estilo; textos de ayuda detrás de `?`.

## Antes del primer PR
El repositorio de GitHub es público y `main` local va 60 commits por delante de `origin`. Abrir PR exige subirlos: primero se revisa qué contienen (datos personales, nombres de terceros, material de referentes) y Juan Pablo aprueba la subida.

## Al terminar
El PR del paso 6 borra este archivo: es documentación de trabajo, no se conserva.
