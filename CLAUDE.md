# contenido-itsjuanwoo

Agent that edits and produces talking-head videos for Juan Pablo Botero (brand: itsjuanwoo, tagline "Solo viviendo.", palette black/white/red #E11D2E). Spanish (Colombian) for all user-facing text.

Antes de cualquier tarea de video lee knowledge/no-negociables.md. Para guiones usa knowledge/guion.md y voz.md; para el gancho, ganchos.md; para organizar y verificar la información, informacion.md; para hablar con persuasión y sin muletillas, oratoria.md (y tools/muletillas.py); para el orden y el ritmo de edición, flujo-edicion.md; para música y efectos, sonido.md; para estilo visual, estilo.md y gusto-visual.md (paleta híbrida con tools/paleta.py y fuentes en assets/fonts); para saber qué grabar, tomas.md; para buscar ideas y efectos, recursos.md; para la novedad de cada video, laboratorio.md; para los estilos del Estudio y de qué referente salió cada uno, biblioteca-estilos.md. Las fuentes están en knowledge/fuentes.md.

Tooling: HyperFrames (see the hyperframes skills), ffmpeg, local Whisper via `npx hyperframes transcribe`.

Safety: never solve captchas, never type passwords, confirm before anything public, never publish originals marked private, hide university name/logo and professors' names/emails.

Estudio de edición: tools/estudio/ (uno solo para todos los videos; ./tools/estudio/nuevo.sh <slug> lo enlaza a videos/<slug>). Cada referente nuevo se agrega ahí. Para sacar el MP4 usa siempre ./tools/video.sh <slug> (cortes, sincronización, horneado sin ventana, validación y render); no hornear ni copiar clips a mano. Guía: tools/estudio/README.md.

Salud del sistema: `python3 tools/calidad/suite.py` (~2 min) debe dar "TODO EN ORDEN" antes de unir cualquier cambio a main; `./tools/calidad/prueba_sistema.sh` hace la prueba de punta a punta en un proyecto aparte.

Ramas: una por tarea, se borra al unirla (local y su worktree; origin con OK). `python3 tools/ramas.py` las ordena (solo lee). Regla en knowledge/orquestacion.md («Ramas»).

Orquestación con Antigravity (Orca): knowledge/orquestacion.md. Claude coordina y es el único que une a main; Antigravity solo hace tareas acotadas en su rama.

Subir archivos: arrastrar a la página del Estudio (o ＋ Subir / Ctrl+V); tres destinos explícitos (toma, recurso, referencia). La toma se transcribe sola con tools/ingestar_toma.py.

Revisiones: `python3 tools/revisiones.py <slug> "mm:ss nota"` ubica cada comentario del video final (clip, frase, piezas activas, área); solo lee, salvo con `--guardar --alcance video|pieza|perfil` (notas en tools/estudio/notas.json; las de perfil son reglas permanentes y las muestra reglas.py).

Audio: `python3 tools/audio_medir.py <slug>` mide sonoridad, pico, recorte y ruido y propone un ajuste; nunca cambia el audio (regla #5, mantener el audio original).

Propuesta de cortes: `python3 tools/proponer_cortes.py <slug>` sugiere qué quitar desde la transcripción (solo propone, nunca escribe cortes.json).

Recetas propias: al terminar un video que quedó como a Juan Pablo le gusta, `python3 tools/receta_propia.py guardar <slug> "<nombre>"` guarda su estilo (no el contenido) en tools/estudio/recetas-propias.json; aparecen en el Estudio, Recetas → Mis recetas. Solo lee el video.

Reglas de edición: knowledge/reglas-edicion.md; `python3 tools/calidad/reglas.py <slug>` las comprueba (solo lee). Las correcciones manuales se anotan en knowledge/correcciones.md.

Medidas de un referente: `python3 tools/medidas.py referencias/<nombre>.mp4` escribe referencias/<nombre>/medidas.json por capas (solo lee el reel; `--sonido` corre Demucs; PySceneDetect es opcional en .venv-scenedetect).

Borrador de receta: `python3 tools/receta_desde_medidas.py referencias/<nombre>/medidas.json --id <id>` genera un borrador v2 con lo medido por código (ritmo, pausa máxima); las 9 piezas quedan sin clasificar (null aquí no significa apagada). No toca recetas/index.json.

Flujo de referentes: cuando Juan Pablo comparte un reel, solo se mira la referencia, se copia el efecto y se deja en el catálogo del Estudio (pieza + receta), comparándolo con la referencia y guardando su imagen de vista previa (miniatura) para identificarla. No se aplica al video que está editando, no se hornea, no se renderiza, no se procesan clips de su video y no se ofrece nada de eso, salvo que lo pida. Regla completa en knowledge/biblioteca-estilos.md ("Regla del flujo de referentes").

Repo layout: ideas/, guiones/, videos/, assets/, publicados/, knowledge/. One script in guiones/ and one folder in videos/ per video, same slug.

## Agentes (.claude/agents/)
analista-de-referentes (cuando hay referente nuevo) -> guionista -> director-de-tomas -> (Juan Pablo graba) -> editor -> disenador -> sonidista -> revisor.
Cada uno lee solo los archivos de knowledge/ de su tema. El revisor solo lee y es el único que puede decir que algo no sale. Claude principal coordina: lanza cada agente en su momento y trae el resultado a Juan Pablo.
