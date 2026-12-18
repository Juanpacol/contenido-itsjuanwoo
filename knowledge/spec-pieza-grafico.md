# Spec: pieza «Gráfico» del Estudio

Estado: **por aprobar** (Juan Pablo). Insumo verificado: `knowledge/diagnostico-pieza-grafico.md` (Antigravity; citas comprobadas contra el código) y una prueba propia (2026-12-18): `hyperframes render` compone sin problema una toma + `.webm` con alfa + persona recortada `.webm`, con la voz original y 7.1 s de render en 9 s.

## Objetivo
Colocar, quitar y mover gráficos animados (las plantillas de `tools/plantillas/graficos/`) sobre una toma, anclados a una palabra, y que salgan en la vista previa del Estudio y en el render final, en tres modos: `pantalla` (opaco a pantalla completa, la voz de la toma sigue), `delante` (transparente sobre la persona) y `detras` (gráfico entre la toma y la persona recortada).

## Fuera de alcance (ahora)
Arrastrar el gráfico sobre la línea de tiempo; audio propio del gráfico; que una receta coloque gráficos; el modelo de «lista única de piezas» (esto se diseña para migrar a él, no lo adelanta).

## Contratos
- **Plantilla** `tools/plantillas/graficos/<id>/` + `grafico.json` (id, nombre, modo por defecto, duración, términos que explica). Su render va a `videos/<slug>/assets/graficos/<id>.webm|mp4` con `tools/render_grafico.py <id>` (caché por hash del código fuente; no se versionan binarios).
- **Instancia** en `estudio-seleccion.json`: `"graficos": [{"id","grafico","modo","ancla":{"clip","palabra","ocurrencia","desfase"},"dur"}]`. El ancla es clip + palabra, no segundos, para sobrevivir a nuevos cortes. Vacío por defecto: los videos viejos no cambian.
- **Render**: `armar_render.py` emite un `<video class="clip">` por gráfico (pistas 11 y 12 para gráfico y persona; `z-index` 4 y 5), mudo, con la voz de la toma intacta (regla #5). El horneado exporta los gráficos ya resueltos a segundos.
- **Persona** (solo modo `detras`): `tools/persona_recorte.py` genera `assets/personas/<clip>.webm` con `hyperframes remove-background` (local) para la toma completa, con caché por la firma de `aplicar_cortes.py`; se regenera solo si esa toma se re-corta. Coste medido: ~2.4 s de cómputo por segundo de toma.
- **Vista previa**: dos `<video>` ocultos en `#st` (`#vg`, `#vp`) sincronizados en `frame()`, `seek()`, `tick()` y pausa; corrige la deriva solo si pasa de 0.15 s.
- **Validación**: ancla no encontrada, archivo faltante y firma de persona vencida cortan el render (`validar.py`); la huella incluye el manifiesto de gráficos y su render.

## Fases (cada una en su commit, suite en verde y el video del CV idéntico antes y después)
1. **Contrato y datos** (bajo riesgo): `graficos: []` en `DEF`; `rebuild()` resuelve anclas; `hornear.js` los exporta. Sin gráficos, `bake.json` idéntico.
2. **Render, huella y validación** (medio): `armar_render.py`, `huella.mjs`, `validar.py`, `render_grafico.py`. Prueba con la toma 05 y el gráfico de `CLAUDE.md`.
3. **Vista previa y panel** (medio): `server.py` sirve los renders; `#vg`/`#vp`; pestaña «Gráficos» con `+ Aquí`, estilo/modo, duración y ✕.
4. **Detrás de la persona** (medio-alto): `persona_recorte.py`, paso condicional en `video.sh`, desfase con `#inner` (el recorte debe recibir el mismo zoom que la toma).

## Criterios de aceptación
- Sin gráficos: el video del CV y `claude-md` salen idénticos (bake y render).
- Un gráfico de cada modo se ve igual en el Estudio y en el render, con la voz original sin cambios.
- Quitar una palabra ancla con un corte avisa con claridad y no deja el gráfico en otro sitio.
- Las recetas propias no guardan gráficos (son de un video).
- La regla de peso alto «lo que nombras se explica en pantalla» reconoce los gráficos colocados sin editar `mostrar.json`.

## Decisiones que necesito de ti
1. ¿Recorto la toma **completa** (simple, se cachea, ~24 a 72 s por toma una vez) o solo la **ventana** del gráfico (más rápido, pero se rehace al moverlo)? Recomiendo la toma completa.
2. ¿El gráfico solo se coloca desde el Estudio, o también desde el guion con una marca `[gráfico: id]`? Recomiendo solo el Estudio ahora.
3. ¿Empiezo por las fases 1 y 2 (el render funciona y se prueba con un archivo a mano) y luego la interfaz? Recomiendo sí: así el riesgo mayor se cierra primero.

## Reversión
Cada fase es un commit; `graficos: []` apaga todo el comportamiento.
