# Registro de correcciones

Cada vez que Juan Pablo corrige algo a mano en un video, se anota aquí. Sirve para descubrir reglas: cuando el mismo motivo aparece 3 veces, pasa a `tools/estudio/reglas-edicion.json` (ver knowledge/reglas-edicion.md). Solo se agrega al final; no se borra.

Formato de cada fila: fecha · video · qué se corrigió · por qué (el motivo, no solo el cambio) · ¿ya es regla?

| Fecha | Video | Qué se corrigió | Motivo | ¿Regla? |
|---|---|---|---|---|
| 2026-12-16 | cv-v2 | Subtítulos de estilo dinámico cambiados por el sobrio (tech-bold) | El estilo dinámico se sentía recargado | No (preferencia de estilo; ver memoria "Subtítulos sobrios") |
| 2026-12-17 | Estudio | Al aplicar una receta completa, `reiniciarEstilo` en `escena.js` reinicia a `DEF` lo que no declara y limpia `st.tlf` y `st.sfxMap` | Evitar heredar piezas y ajustes finos de una receta anterior | Sí (comportamiento del Estudio) |
| 2026-12-17 | Estudio | `rolCV()` detecta el clip de CV y sin él no genera ventanas de CV, títulos 2 y 3 ni cierre de CV | Evitar mostrar piezas propias del formato CV en videos que no son de CV | Sí (comportamiento del Estudio) |
| 2026-12-17 | Estudio | Sin clip de CV y con el gancho sin editar, el gancho sale de las primeras palabras del video | Evitar mostrar el texto de ejemplo del video de CV en otros videos | Sí (comportamiento del Estudio) |
| 2026-12-18 | claude-md | Pantalla de color solo en un momento clave (3.8 s) y no en cada corte; con stickers y estilo manuscrito sobre rojo | En cada corte saturaba; el estilo plano (negro, tipografía fina) no se veía como el referente | No (preferencia) |
| 2026-12-18 | claude-md | Entrada y salida de la pantalla de color con iris y el zoom del video que se asienta | El corte seco al volver a la toma se sentía forzado | No |
| 2026-12-18 | claude-md | La palabra de la pantalla de color conserva los puntos (`CLAUDE.md`) y pasa a un manuscrito grande | La limpieza de texto la dejaba «claudemd», ilegible | Sí (comportamiento del Estudio) |
| 2026-12-18 | claude-md | La pantalla de color cubre hasta el final de la frase | El subtítulo repetía la frase que la pantalla ya había mostrado | No |
| 2026-12-18 | claude-md | Logo blanco de Claude apagado (`logos: no`) y 3 mini stickers discretos | El logo salía en cada mención y se sentía invasivo | No (preferencia) |
| 2026-12-18 | claude-md | Stickers: máximo 4 o 5 elementos y sin repetir iconos entre momentos | Demasiados iconos saturaban y los repetidos cansaban | No (1.ª vez) |
| 2026-12-18 | claude-md | Gancho más pequeño y arriba (ancho que llena 0.62, 3 líneas) | El título gigante tapaba la cara | No (1.ª vez) |
| 2026-12-18 | claude-md | Subtítulos de y=1150 a y=1250 | Tapaban la boca | No (1.ª vez) |
| 2026-12-18 | claude-md | Se cortó el «¡Cada!» en falso del arranque de la toma 3 conservando la consonante, y el gesto de relajarse tras «ventana de contexto» | Repetía «Cada vez» y el gesto parecía el final del video | No (1.ª vez como falla) |
| 2026-12-18 | claude-md | Se quitó el corte del «Claude, Claude» | Era énfasis natural; cortarlo rompía la idea | No (1.ª vez) |
| 2026-12-18 | claude-md | Se recortó la pausa entre «tu» y «archivo» de la toma 9 | Se sentía como un titubeo antes de la frase final | No (1.ª vez) |
| 2026-12-18 | claude-md | Miniatura sin «serie» y con el título como pregunta del tema | No le gustó la pastilla de serie | No (preferencia) |
