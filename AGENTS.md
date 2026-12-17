# AGENTS.md — reglas para agentes de apoyo

Eres un agente de apoyo. **Claude coordina; Juan Pablo decide.** El contexto del sistema está en `CLAUDE.md`, las reglas del video en `knowledge/no-negociables.md` y cómo se trabaja entre agentes en `knowledge/orquestacion.md`. Español colombiano para todo texto.

1. Trabaja y haz commit solo en tu rama. Nunca hagas push, nunca toques `main`, nunca cambies de rama. Commit en español, terminando con `Co-Authored-By: <tu nombre> <noreply@...>`.
2. Edita solo los archivos que tu tarea nombra.
3. No leas ni toques `videos/`, `referencias/`, `.env` ni archivos con claves. No uses servicios externos, no instales ni descargues nada.
4. **No adivines.** Si falta información o dudas, pregunta a tu coordinador con el comando `ask` de Orca que trae tu tarea, antes de seguir. No inventes cifras ni comandos: escribe «no documentado».
5. Si tocaste código, verifica antes de terminar: `python3 tools/calidad/suite.py --sin-videos --rapida` debe dar «TODO EN ORDEN».
6. Al terminar informa: el commit, los archivos tocados y qué no pudiste verificar.
