# Orquestación: Claude y Antigravity

**Claude coordina; Antigravity ejecuta; Juan Pablo decide.** Orca es el canal.

## Reglas
- Solo Claude une a `main`, corre la suite y habla con Juan Pablo. Cada unión necesita su OK.
- Antigravity trabaja en su propio espacio y su propia rama. Nunca une, ni hace push, ni toca `main`.
- A Antigravity se le dan tareas acotadas: documentación, resúmenes, trabajo mecánico por lote. Lo que toca el Estudio, el servidor, la suite, las reglas o los videos lo hace Claude.
- Nada de `videos/`, `referencias/`, claves ni servicios externos para el trabajador.
- Todo lo que entrega se verifica contra los archivos reales antes de unirlo. Ya se equivocó una vez (describió mal la suite).

## Instrucciones para el trabajador
`AGENTS.md` en la raíz (Antigravity lo lee solo; `CLAUDE.md` no). Es corto y solo trae lo que cambia para un trabajador; los datos del proyecto siguen en `CLAUDE.md`. Para verificarse sin tus videos: `python3 tools/calidad/suite.py --sin-videos --rapida`.

## Cómo se lanza
`orca orchestration worker-start --spec "<tarea>" --worktree new-top-level --repo path:<repo> --name <nombre> --agent antigravity --model gemini-4-neon-low`

Orca avisa cuando termina (`worker_done`); no se consulta en bucle. Luego: revisar el diff, correr la suite en la carpeta principal, informar y esperar el OK.

## Qué lleva cada tarea
Objetivo, único archivo permitido, lo prohibido (lista de arriba), cómo se verifica, mensaje de commit con la línea `Co-Authored-By: Antigravity <noreply@google.com>`.

## Cuota
Antes y después de una tarea: `agy usage`. Modelo por defecto `gemini-4-neon-low`. Medido: dos tareas de documentación gastaron unos 2 puntos de la semana de Gemini.
