# Reglas de edición

Las reglas que un video debe cumplir, separadas por cómo se comprueban. La lista con sus umbrales vive en `tools/estudio/reglas-edicion.json`; para cambiar un umbral se edita ese archivo, no el código.

## Comprobar un video
`python3 tools/calidad/reglas.py <slug>` (solo lee: no modifica, no hornea, no renderiza). Con `--json` entrega el resultado para otras herramientas.

Estados: **ok**, **AVISO** (incumple un umbral), **info** (solo informa) y **manual** (lo revisa una persona).

## Reglas que se comprueban solas
- **Muletillas en todo el video:** no más de 1 cada 18 palabras (punto de partida, oratoria.md).
- **Muletillas en el gancho y el cierre:** no más de 1 cada 40 palabras (meta, oratoria.md).
- **Tartamudeos y palabras repetidas:** una palabra dos veces seguida, o 3 palabras repetidas en menos de 6 s (no-negociables.md #4). Son candidatos: a veces la repetición es intencional.
- **Texto gancho:** el título de gancho existe, tiene texto y un estilo elegido (no-negociables.md).
- **Zona segura de Instagram:** subtítulos y títulos entre el 9 % y el 74 % del alto del cuadro y sin encimarse. Es el mismo cálculo del aviso "fuera de zona" del Estudio.

## Reglas de peso alto (bloquean el render)
- **Lo que nombras se explica en pantalla (⛔):** la primera vez que dices cada término clave (por defecto `CLAUDE.md`, `/init`, «ventana de contexto») tiene que haber un apoyo visual a pantalla completa, de 0.5 s antes a 3 s después: una captura real o un gráfico explicativo creativo y veraz (esquema, diagrama, texto animado), es decir un clip marcado `"tipo": "pantalla"` en `estudio-data.json`, una ventana de CV, o un tramo en `videos/<slug>/mostrar.json` (`{"cubiertos": [[ini_s, fin_s]], "terminos": [...]}` en segundos del video final). Si falta, `reglas.py` sale con error y `./tools/video.sh <slug>` no renderiza (con `--sin-render` sigue; con `--forzar` renderiza igual y lo avisa). Origen: no negociables #1 (reformulado) y #2 y la regla de ritmo de explicación técnica.
- **Revisión manual de peso alto:** una idea a la vez (pausa de 0.3 a 0.5 s antes de la captura y de vuelta a cámara entre capturas) y lo mostrado sin rutas personales, claves ni datos de terceros.
- **Etiqueta corta (peso medio, manual):** el texto sobre el contenido mostrado nombra lo que se ve; no repite los subtítulos.

## Reglas que solo informan
- **Cadencia de cortes:** objetivo de uno cada 1 a 2 s en tomas de cara. No es fallo, porque los clips de pantalla del CV no se cortan así.
- **Pausa entre palabras:** informa las pausas de más de 0.30 s dentro de un clip ya cortado. La cifra viene del reel de @santanacut_ («máximo 0.30 s entre frases»), no está medida en tus videos. No es fallo: las pausas de respiro de explicación técnica y momento emocional se conservan. Si te sirve, se sube a AVISO.
- **Ritmo de habla:** palabras por minuto de cada clip. No hay un rango aprobado todavía: cuando Juan Pablo lo defina, pasa a regla con umbral.

## Reglas que revisa una persona
Cara y contenido alternan a pantalla completa sin PiP · evidencia real y gráficos explicativos veraces · nunca cortar una frase a la mitad · se mantiene el audio original · universidad, logo y profesores ocultos · el gancho se lee grande y claro · subtítulos de una o dos palabras en caja oscura (**posible regla desactualizada**: se eligió el estilo sobrio tech-bold; confirmar).

## Al revisar un video terminado
`python3 tools/revisiones.py <slug> "mm:ss nota"` ubica cada comentario (clip, frase, piezas activas, área del sistema). Solo ubica; el arreglo lo decides tú, y lo corregido a mano se anota en `knowledge/correcciones.md`.

## Antes de mezclar el audio
`python3 tools/audio_medir.py <slug>` mide sonoridad, pico, recorte y ruido de cada clip y propone un ajuste. Solo mide y propone: el audio original no se cambia sin decisión tuya (no-negociables.md #5). Si decides aplicar algo, primero escucha la copia de prueba (`--copia-prueba`).

## Antes de cortar
`python3 tools/proponer_cortes.py <slug>` propone qué quitar a partir de la transcripción (palabras repetidas, tomas repetidas y pausas largas), con su motivo. Solo propone: revisas y decides. Nunca se corta una frase a la mitad (no-negociables.md #4): de una toma repetida se quita la primera y se conserva la última.

## Al terminar un video (el ciclo que hace robusto el sistema)
1. Pasa `python3 tools/calidad/reglas.py <slug>` y revisa a mano la lista «para revisar tú».
2. Anota cada corrección que hiciste en `knowledge/correcciones.md`, con su motivo.
3. Si el video quedó como te gusta: `python3 tools/receta_propia.py guardar <slug> "<nombre>"` guarda su estilo como tu receta (Recetas → Mis recetas). Así el siguiente video parte de tu gusto y necesita menos rondas de revisión.

## Cómo crece esta lista
1. Cada corrección manual que Juan Pablo hace en un video se anota en `knowledge/correcciones.md` con su motivo.
2. Cuando el mismo motivo aparece 3 veces, se convierte en regla (`auto` si se puede medir, `manual` si depende del ojo) en `reglas-edicion.json`.
3. Una regla nueva `auto` lleva su umbral y su origen (de qué archivo o corrección sale).
