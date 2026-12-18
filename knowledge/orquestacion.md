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

## Ramas: cuál usamos y cuándo se borra
Hay demasiadas ramas huérfanas (al 2026-12-18: 45, de las cuales 38 ya estaban unidas a main). Reglas:
1. **Una rama por tarea, no por paso.** Cada tarea nace de `main`, con nombre claro (`Juanpacol/<tema>`) y su propia carpeta de trabajo (worktree). Los pasos pequeños de una misma tarea son commits de esa rama, no ramas nuevas.
2. **Cuál usamos:** la rama de la tarea en curso. Antes de empezar algo nuevo, se comprueba que no exista ya una rama abierta del mismo tema.
3. **Se borra en el mismo momento en que se une.** Al unir a `main` (con el OK de Juan Pablo) se borra la rama local, se quita su worktree y, si Juan Pablo lo aprueba, se borra la de `origin`. No se deja «para después».
4. **Ramas de Antigravity:** al recibir su entrega se verifica y se decide en la misma sesión: unir (y borrar) o descartar (y borrar). Ninguna queda abierta de un día para otro sin dueño.
5. **Lo que no se unió** y lleva más de 7 días sin tocarse se avisa a Juan Pablo para decidir: unir o descartar. Nunca se borra trabajo sin unir sin su OK.
6. **Al empezar y al cerrar cada sesión:** `python3 tools/ramas.py` (solo lee) separa las ramas unidas, las que tienen trabajo sin unir y las que están en uso por otra carpeta. `--borrar` borra las ya unidas (nunca `main`, la rama actual, ni carpetas con cambios sin guardar); `--remoto` suma `origin` y requiere el OK de Juan Pablo.

