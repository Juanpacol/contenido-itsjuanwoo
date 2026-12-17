# Plantillas y marcas de guion (Fase 5)

Idea: en vez de arrastrar elementos en la línea de tiempo, escribes en el guion **dónde** va cada cosa y el sistema calcula **cuándo** lo dices.

## Resolver marcas (hecho)
`python3 tools/plantillas/marcas.py <marcas.txt> <transcripción> [--plantilla lista-de-recursos] [--json] [--salida archivo.json]`
- `<marcas.txt>`: una marca por línea, `[tipo argumento] @ "frase que dices"`, en orden. Ejemplo completo: `ejemplo-lista-de-recursos.txt`. Los tipos (`titulo`, `agenda`, `seccion`, `tarjeta`, `etiqueta`, `sonido`, `efecto`, `cierre`) están en `tipos.json`.
- `<transcripción>`: un `transcript.json` de `hyperframes transcribe` o un `videos/<slug>/estudio-data-cortado.json`.
- Solo calcula y propone: no modifica ningún video, selección ni archivo (solo escribe si pasas `--salida`).
- La coincidencia tolera errores de transcripción (la transcripción oyó «Sarayev» y la marca decía «Saraev»). Estados: **ok** (≥ 0,90), **aprox** (≥ 0,75, revisar), **NO** (no la encontró; muestra el mejor candidato). Las frases se buscan hacia adelante: si una marca apunta a algo anterior, no la inventa.
- Con `--plantilla` también comprueba la estructura: cuántas marcas de cada tipo, secciones numeradas 1/N … N/N en orden, y que cada sección lleve lo que la plantilla pide (por ejemplo una tarjeta). Sale con código 1 si algo falla.
- Probado con la transcripción del reel DzV8EyqJu: las 14 marcas se resuelven en ok; las secciones caen a los 5,1 s, 18,6 s y 27,0 s, y yo las había medido a ojo en ~5,3, ~18,7 y ~27,3 s.

## Plantillas de estructura
`lista-de-recursos.json` (gancho, agenda opcional, N secciones numeradas con su tarjeta, cierre). Para otra estructura, copiar ese archivo y cambiar `marcas`, `cada_seccion_lleva` y `opcional_por_seccion`.

## Lo que falta (en este orden)
1. **Piezas del catálogo** que hoy no existen: tarjeta de recurso (miniatura + título + canal), contador de sección (1/3), etiquetas que aparecen en secuencia.
2. **Que el Estudio lea las marcas resueltas** y coloque cada elemento en su momento. Es el paso que toca un video, así que solo se hace cuando Juan Pablo lo pida para un video concreto.
3. **Subtítulos que se apartan** de las tarjetas (diseño automático de capas).
Una marca da el momento en que se *dice* la frase; el reel de origen a veces retrasa una etiqueta ~1 s respecto de la palabra. Ese desfase se ajustará por tipo cuando exista el paso 2.
