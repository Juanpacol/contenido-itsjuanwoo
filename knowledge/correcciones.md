# Registro de correcciones

Cada vez que Juan Pablo corrige algo a mano en un video, se anota aquí. Sirve para descubrir reglas: cuando el mismo motivo aparece 3 veces, pasa a `tools/estudio/reglas-edicion.json` (ver knowledge/reglas-edicion.md). Solo se agrega al final; no se borra.

Formato de cada fila: fecha · video · qué se corrigió · por qué (el motivo, no solo el cambio) · ¿ya es regla?

| Fecha | Video | Qué se corrigió | Motivo | ¿Regla? |
|---|---|---|---|---|
| 2026-12-16 | cv-v2 | Subtítulos de estilo dinámico cambiados por el sobrio (tech-bold) | El estilo dinámico se sentía recargado | No (preferencia de estilo; ver memoria "Subtítulos sobrios") |
| 2026-12-17 | Estudio | Al aplicar una receta completa, `reiniciarEstilo` en `escena.js` reinicia a `DEF` lo que no declara y limpia `st.tlf` y `st.sfxMap` | Evitar heredar piezas y ajustes finos de una receta anterior | Sí (comportamiento del Estudio) |
| 2026-12-17 | Estudio | `rolCV()` detecta el clip de CV y sin él no genera ventanas de CV, títulos 2 y 3 ni cierre de CV | Evitar mostrar piezas propias del formato CV en videos que no son de CV | Sí (comportamiento del Estudio) |
| 2026-12-17 | Estudio | Sin clip de CV y con el gancho sin editar, el gancho sale de las primeras palabras del video | Evitar mostrar el texto de ejemplo del video de CV en otros videos | Sí (comportamiento del Estudio) |
