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

## Lista de recursos: de las marcas a la pantalla (hecho)
Tres piezas del catálogo (pestaña Efectos → "Recursos recomendados"): **Recurso recomendado** (captura real + título + canal + vistas), **Contador de la lista (1/3)** y **Etiquetas bajo el recurso** (aparecen una tras otra). No confundir con **Pruebas en pantalla** (antes "Tarjetas de evidencia"): esas son capturas sueltas sobre tu cara que prueban lo que dices; estas presentan algo que recomiendas. Mientras hay una sección activa, **los subtítulos suben** por encima del contador para no taparse (como en el reel).
Cómo se alimentan:
1. Escribe el guion con marcas (`ejemplo-lista-de-recursos.txt`) y una lista de datos por id (`ejemplo-recursos-datos.json`: título, canal, vistas, duración, captura).
2. `python3 tools/plantillas/marcas.py <marcas.txt> <transcripción> --plantilla lista-de-recursos --recursos recursos.json --datos datos.json --video-dir videos/<slug>` calcula los tiempos y escribe `recursos.json` donde le indiques. Con `--video-dir` comprueba que cada captura exista en `videos/<slug>/assets/recursos/`; si no, la tarjeta sale como «captura pendiente» y **no entra al render** (solo contenido real).
3. El Estudio dibuja las piezas **solo si el video tiene `videos/<slug>/recursos.json`**; sin ese archivo no cambia nada. Colocar ese archivo en un video es decisión de Juan Pablo.
Las piezas viven en `tools/estudio/piezas-recurso.js`; el horneado guarda la capa `recurso` y `armar_render.py` copia `assets/recursos/` al render. Sus controles (altura, ancho, tamaños) están en el catálogo.

## Lo que falta
- **Probar el camino completo con un video real** (hornear y renderizar con un `recursos.json`): hasta ahora solo se probó la lógica en el Estudio y que el horneado capture la capa.
- **Capturas reales** de las tarjetas (las que acompañan a los datos).
- **Desfase por tipo:** en el reel las etiquetas aparecen ~1,5 s después de decir la palabra y la tarjeta ~0,8 s después de la sección; hoy todo entra en el instante en que se dice.
- La tipografía de la tarjeta es Inter (la de YouTube es otra); posiciones adaptadas para quedar dentro de la zona segura de Instagram (el reel las deja casi en el borde inferior).
