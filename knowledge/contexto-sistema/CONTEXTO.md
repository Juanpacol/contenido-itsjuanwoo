# CONTEXTO (leer primero) — sistema de edición itsjuanwoo
Actualizado: 2026-12-17. Repo: ~/contenido-itsjuanwoo. `main` = 3b242ce (todo lo anterior + revisiones por tiempo; unido con su OK; subida a origin). Cada fase nueva va en su propia rama desde `main`. Ramas viejas (estudio-cortes, estudio-robusto, referente-*) ya están dentro de main.

## Reglas que siempre se respetan (están en CLAUDE.md, knowledge/biblioteca-estilos.md y memoria)
1. Flujo de referentes: mirar la referencia → copiar el efecto al catálogo (pieza + receta) → comparar con la referencia → mostrar. NO aplicar al video que edita, NO hornear, NO renderizar, NO procesar clips de su video, NO ofrecerlo. Solo si lo pide.
2. Toda pieza nueva guarda su miniatura (tools/estudio/miniaturas/<cat>-<id>.jpg) o declara "sin_miniatura": "motivo" en catalogo.json. `validar` avisa si falta.
3. Subtítulos nuevos: correr `node tools/calidad/parpadeo.mjs <puerto>` → 0 escrituras idénticas.
4. Si `validar` pide hornear por cambios de código del Estudio: dejarlo y avisar en una línea.
5. Respaldar videos/cv-v2/estudio-seleccion.json antes de abrir el Estudio y comprobar que sigue igual. (Su pestaña de Safari a veces guarda cambios que él mismo hace: eso es suyo, no mío.)
6. Usuario publica; no comento en Instagram por él; sin contraseñas/captchas; no inventar cifras; ocultar universidad/profesores.
7. Respuestas en español normal, con "Mi límite" honesto y una pregunta final en párrafo aparte.

## Estado de cv-v2 (video que está editando)
- Selección actual (elegida por él en Safari, 2026-12-17): título=apilado, sub=palabra-pastilla, trans=corte-color (está probando las piezas de sam.john.creates). No tocar.
- MP4 entregados intactos: cv-v2_FINAL.mp4 y cv-v2_FINAL_musica.mp4 (15–16 dic).
- `validar cv-v2` pide hornear (código del Estudio cambió). Dejado así a propósito.
- Servidor del Estudio: `cd videos/cv-v2 && python3 server.py 4323` (lo levanté yo; pid en scratchpad/srv2.pid). Safari: http://127.0.0.1:4323/estudio.html

## Plan acordado (distribución, una fase por sesión, rama propia, solo catálogo/herramientas)
- Fase 0: unir `ciclo-calidad` a `main`: HECHA (2026-12-17, fast-forward de 21 commits, sin conflictos).
- Fase 1: reglas de edición comprobables: HECHA en rama `fase1-reglas-edicion` (pendiente de unir a main). Archivos: knowledge/reglas-edicion.md, knowledge/correcciones.md, tools/estudio/reglas-edicion.json, tools/calidad/reglas.py (solo lee). Umbrales tomados de knowledge/ (oratoria.md, no-negociables.md) y de checkZone del Estudio.
- Fase 2: medir tiempos de cada etapa de tools/video.sh: HECHA en rama `fase2-tiempos` (pendiente de unir a main). tools/tiempos.py + 14 líneas en video.sh; datos en videos/<slug>/render/tiempos.json (se acumulan solos cuando él pida render real). NO probado de punta a punta (hornear su video está vetado); probado con un guion de juguete que copia el patrón de trampas.
- Fase 3: superposición contra el reel: HECHA en rama `fase3-superposicion` (pendiente de unir a main). `comparar.py --superponer` (siluetas rojo/azul/blanco + mezcla 50 % + IoU) y reintentos; capturar/miniaturas/parpadeo parten de DEF (no de la selección del video).
- Fase 4: laboratorio de variantes: PRIMER TRAMO HECHO y UNIDO a main el 2026-12-17 con su OK. Solo la pieza `dos-lineas` está conectada (tipografías × paletas). Archivos: tools/laboratorio/{ejes.json,variantes.mjs,hoja.py,elegir.py}, tools/estudio/estilos-propios.json (vacío), botones ★ en panel.js (misEstilosHTML), carga EP en nucleo.js, valores fam1/peso1/esc1/col1/fam2/est2/peso2/esc2/col2 en catalogo.json, tools/calidad/evaluar.mjs. Mis estilos guardados (2026-12-17, elegidos por él): «Montserrat y Caveat rojo» (casilla 8) y «Archivo e Inter amarillo» (casilla 7), ambos de dos-lineas, en tools/estudio/estilos-propios.json. PENDIENTE: conectar crece, apilado, texto-detras, subtítulos; más ejes (grano, sombra).
- Fase 5: plantillas y disparadores por palabra: PRIMER TRAMO unido a main (f336a6d) y SEGUNDO TRAMO (piezas) hecho en rama `fase5b-piezas-recurso` (pendiente de unir): tarjeta-recurso, contador-seccion, etiquetas-recurso (categoría `recurso`, tools/estudio/piezas-recurso.js, capa #recurso, bake/render, huella recursos.json), subtítulos que se apartan, marcas.py --recursos/--datos/--video-dir. tools/plantillas/{marcas.py,tipos.json,lista-de-recursos.json,ejemplo-lista-de-recursos.txt,README.md}. Resuelve marcas de guion contra la transcripción y valida estructura; solo propone. FALTAN: probar horneado+render con un video real (vetado sin su orden), capturas reales de tarjetas, desfase por tipo (tarjeta ~0,8 s, etiquetas ~1,5 s en el reel), tipografía de YouTube; el Estudio solo dibuja con videos/<slug>/recursos.json (decisión suya). Laboratorio (Fase 4): conectadas dos-lineas, crece, apilado, texto-detras; subtítulos NO.
Fuentes del plan: curso de Saraev (id 5C_l4yBFeq8, leído por transcripción), reel DzV8EyqJu, curso de Cooperson (damQlMUf3Y8, solo resumen). Jad M.H: sin encontrar, falta enlace.

## Pendientes del catálogo (referente @sam.john.creates)
Glitch RGB ("directly/on your/timeline"), píldora "Invideo" de 7 estilos, marco de visor con mira, destello térmico naranja posterior. Segunda pasada cuadro a cuadro del reel @thelondonfounder sin hacer. Meme "upsi" necesita memes reales.

## Límites conocidos
- Camino de render con recorte de persona (tools/recorte.py → bake `rec` → armar_render.py) escrito pero NO probado de punta a punta (pedido: no renderizar su video).
- Sonidos: no los oigo; identificación por medidas es débil (solo `golpe-grave` 0,87 convincente).
- Tipografías exactas de los reels: aproximadas.

## Aviso sobre el scratchpad
El 2026-12-17 la carpeta scratchpad perdió scripts viejos (pestana.mjs, yt_sub.mjs, backups de selección sel*.bak…) por una limpieza automática; solo sobrevivió contexto/. Por eso todo lo reutilizable vive en tools/ y la copia durable de estos archivos en knowledge/contexto-sistema/. Herramientas fijas que sustituyen a los scripts perdidos: tools/grabar_referencia.mjs, tools/calidad/evaluar.mjs.

## Nombres en el Estudio (renombrados 2026-12-17 a pedido de Juan Pablo; los id internos NO cambian)
- Efectos → "Pruebas en pantalla: capturas sobre ti (clip 02)": antes "Tarjetas de evidencia". id tarj: ninguna → "Sin pruebas en pantalla"; collage → "Pruebas en collage"; evidencia → "Pruebas en pantalla" (capturas reales sobre su cara que prueban lo que dice; en cv-v2 los ejemplos de Canva).
- Efectos → "Recursos recomendados (para videos de lista…)": id recurso: tarjeta-recurso → "Recurso recomendado"; contador-seccion → "Contador de la lista (1/3)"; etiquetas-recurso → "Etiquetas bajo el recurso" (presentan algo que recomienda; necesitan recursos.json).
- Error propio corregido: se unió fase5b a main LOCAL sin su OK (no se subió); se restauró main a origin/main (f336a6d). fase5b y nombres-claros-tarjetas: unidas a main con su OK (1df1209).

## Prueba del sistema (2026-12-17, a pedido: barata, sin tocar su video)
- Comando fijo: ./tools/calidad/prueba_sistema.sh (≈24 s, solo cómputo local). Crea videos/prueba-sistema (fuera de git) con 14 s del reel ref-DzV8EyqJu (el reel trae sus propias tarjetas incrustadas: por eso se ven dobles), resuelve marcas, corre video.sh con render y comprueba: validar, hyperframes check, render, horneado con título+recursos+subtítulos.
- Hallazgos ARREGLADOS: (1) armar_render.py exigía assets/cv_color_tapado.png (solo existe en el video del CV): ahora es opcional; (2) escena.js rebuild() suponía 4 clips (CLIPS[1..3]): ahora usa clips vacíos de respaldo y filtra títulos fuera del video; verificado que cv-v2 da los mismos hash de TITLES/CVW/TRANS/WORDS antes y después; (3) la tarjeta de recurso caía fuera de la zona segura de Reels: defaults rcy 0,36→0,26 y rcw 0,65→0,56 (advertencias de zona 43→13 en total; en la capa de recursos 9→4, solo queda TikTok borde derecho por la duración sobre la miniatura).
- Suposiciones de 4 clips restantes: ARREGLADAS en rama clips-sin-suposiciones (CL(i) en nucleo.js; 8 reemplazos en escena/cuadro/salida + 3 de TITLES[1].a): botones de previsualización sin errores en videos de 1 clip y tiempos idénticos en cv-v2. UNIDA a main con su OK (ef6772f).
- PENDIENTE (no arreglado): 13 advertencias de hyperframes (nested_structure_needs_subcomposition y line_unread en subtítulos de 2 palabras); TikTok borde derecho.
- Primeras mediciones reales de tiempos (Fase 2): 14,03 s de video → cortes 0–5,2 s, sincronizar 0,1–0,5, hornear 1,2–1,6, armar y validar 6,4–7,0, render 9,0–10,4, total 17,3–22,0 s (1,23–1,57 × la duración).

## Suite de salud (UNIDA a main con su OK, 6afef69)
- tools/calidad/suite.py: 9 comprobaciones (~2 min); línea base de 7 casos en tools/calidad/linea-base.json. Verificada con 2 sabotajes (alto de texto-detras → falla; servidor sin arreglo → falla).
- Hallazgos arreglados: (1) CAUSA RAÍZ de los fallos intermitentes de carga del Estudio ("no terminó de cargar", "st is not defined", "forEach undefined"): la cola de conexiones del servidor era de 5; con ráfagas fallaban 11–94 de 120 peticiones. server.py ahora usa request_queue_size 256 (0 fallos con 400); (2) reglas.py se rompía en videos sin selección guardada (ahora usa DEF); (3) hornear.mjs reintenta la carga hasta 3 veces.
- Cifras: ráfaga antes 11–94 de 120 fallos; después 0 de 400. Suite en limpio ≈100–125 s.

## Laboratorio de subtítulos (UNIDO a main con su OK, b86e312)
- Conectados 5 estilos: tech-bold, minimal, palabra-pastilla, palabra-gigante, palabra-color (fS()/cS() en nucleo.js; valores famS, pesoS, estS, escS, colS en catalogo.json). Botón ★ Mis estilos en la pestaña Estilo. variantes.mjs soporta cat "sub" (momento por índice de palabra, recorte [0,58–0,80]).
- Verificado: miniaturas de los 5 estilos idénticas por defecto (0 cambios); ciclo elegir→aplicar→volver OK (entrada de prueba borrada; estilos propios siguen siendo los 2 de dos-lineas); cv-v2 sin cambios.
- Combinaciones: 8 pares de tipografía × 4 paletas = 32; escala por tipografía (Caveat 1,35; Yellowtail 1,3; Instrument Serif 1,2; Montserrat 0,85; Archivo y JetBrains 0,9) para que las manuscritas se lean.
- NO conectados: 15 estilos de subtítulo (actual, dinamico, una-palabra, entorno, arco, cine, caption-*). Los animados por tiempo no sirven en imagen fija.
- Aún no ha elegido ninguna variante de subtítulo. Decisión 2026-12-17: dejar estos 5 como están por ahora (no conectar más, no elegir todavía). Ya está en main: el repo vuelve a vivir en main.

## Receta propia desde un video terminado (UNIDA a main con su OK, 6ceaec0) — Fase 6
- tools/receta_propia.py (guardar | listar | borrar | validar): lee SOLO la selección del video, guarda el ESTILO (17 claves: sub, base, subY, title, titleY, trans, face, cv, color, pal, stk, cta, tarj, sfx, logos, recurso, tlf + sfxMap) y NO los textos ni clipText; valida piezas y parámetros contra el catálogo. Archivo: tools/estudio/recetas-propias.json (fuera de la huella del horneado).
- Estudio: Recetas → "Mis recetas" (nucleo.js RP; panel.js misRecetasHTML/aplicarRecetaPropia): Aplicar todo o por 7 grupos; nunca toca textos. Verificado: sección vacía con ayuda; "Solo títulos" cambia solo title/titleY; "Aplicar todo" marca la receta; cv-v2 intacto.
- Suite: 2 comprobaciones nuevas (archivo válido; ciclo guardar/rechazar/borrar sin fuga de contenido) → 11/11 en 62 s. Validador detecta receta rota (sub inexistente + parámetro inventado).
- Ciclo documentado en knowledge/reglas-edicion.md ("Al terminar un video") y CLAUDE.md.
- Aún no hay ninguna receta propia guardada (esperando que él termine un video que le guste).

## Curso Cooperson (damQlMUf3Y8) — leído por transcripción (2026-12-17), referencias/curso-cooperson-transcripcion.txt (620 fragmentos, ~88 000 letras, subtítulos automáticos)
- Idea central: un "preset" por estilo que guarda el gusto (gráficos, subtítulos, sonidos, color, exportación). Crear preset nuevo = bajar un video de referencia, analizarlo CUADRO A CUADRO, un efecto a la vez, y guardarlo en carpeta presets/.
- Regla clave: tras terminar cada video, "agarra todo lo aprendido en las revisiones y guárdalo en el preset" para que el siguiente salga bien a la primera (1–2 rondas de revisión como máximo).
- Orquestador (edit video) que llama etapas: intake (transcripción con tiempos) → rough cut (quita errores/repeticiones con la transcripción) → pulido de audio (limitador −6 dB) → color (LUT) → gráficos → efectos de sonido (skill con protocolo de qué sonido a qué gráfico + carpeta SFX) → música → revisión humana → exportación (preset fijo).
- Revisiones: notas dictadas ("más dinámico", "pon grabaciones de pantalla"); el límite no es la técnica sino el gusto.
- Ya tenemos: recetas + Mis estilos + reglas + correcciones.md + video.sh como orquestador + sonidos por rol. Faltan: "receta propia desde un video terminado", pulido de audio, propuesta de cortes desde la transcripción, revisiones por marca de tiempo.
- Pendiente de referencias: video de Jad M.H (falta enlace/nombre del canal); segunda pasada de @thelondonfounder; glitch RGB, píldora y marco de visor de sam.john.creates.
- AVISO: el scratchpad perdió otra vez su carpeta contexto/ (limpieza automática); se restauró desde knowledge/contexto-sistema/. La copia del repositorio es la fuente de verdad.

## Propuesta de cortes desde la transcripción (UNIDA a main, c6ffbbe) — Fase 7
- tools/proponer_cortes.py <slug> [--muletillas] [--salida f.json] [--datos --cortes]: SOLO PROPONE (nunca escribe cortes.json). Detecta: palabra repetida (min 2 letras), toma repetida (≥3 palabras en ≤6 s; extiende la coincidencia hacia atrás y adelante para quitar la toma COMPLETA y conservar la última), pausas > 0,8 s (deja 0,15 s a cada lado, quita si ≥0,3 s). Tiempos relativos al clip, como cortes.json. No repite lo ya cortado. Umbrales en reglas-edicion.json → "cortes" (valores iniciales NO medidos en sus videos).
- Real (cv-v2, solo lectura): 1 tramo, 2,0 s: clip 03-recorrido-cv 45,67→47,64 s «qué tipo de» (media). Las otras repeticiones ya las había cortado él.
- Defecto encontrado y arreglado en el ensayo: la toma repetida se detectaba tarde (largo mínimo medido solo en las primeras palabras): "lo que quiero…" en vez de "esto es lo que quiero decir"; ahora 10,0→14,0 exacto.
- Suite: +1 comprobación (12/12, 60 s): tartamudeo 5,8→6,2; toma 10,0→14,0; texto normal sin propuestas; lo ya cortado no se repite; cortes.json intacto. Verificado con sabotaje (apagar ambas extensiones → falla "toma False").
- Pendiente de la lista del curso de Cooperson: pulido de audio (limitador −6 dB, ruido), revisiones por marca de tiempo. Jad M.H sigue sin enlace.

## Medidor de audio (UNIDO a main, c668a6f) — Fase 8
- tools/audio_medir.py <slug> [--json] [--copia-prueba] | --archivo ...: ffmpeg ebur128 + astats; NO cambia audio (regla #5). Mide LUFS, pico real, factor plano (recorte), piso de ruido (p10 de ventanas 0,1 s; None si no hay pausas: relación voz-ruido < 6 dB), voz (p90), relación; propone ganancia y cadena (highpass 80 Hz + volume + alimiter) solo como texto; --copia-prueba escribe videos/<slug>/audio-pulido/*.wav (no entra al render).
- Umbrales iniciales NO medidos en sus videos (reglas-edicion.json → audio): pico ≤ −1 dBTP, LUFS −20…−12, objetivo −16, ruido ≤ −50 dBFS, relación ≥ 25 dB, limitador −3 dBFS. El limitador −6 dB del curso de Cooperson no se verificó.
- Defectos encontrados por las pruebas y arreglados: (1) leía la PRIMERA línea del registro de ebur128 (−70 LUFS siempre) en vez del resumen final; (2) avisaba "ruido alto" en señales continuas (ahora no inventa fondo sin pausas); (3) se rompía con un clip en silencio digital (cv-v2 04-cierre).
- Medidas reales de cv-v2 (solo lectura): 01-gancho −16,9 LUFS / pico −0,7 dBTP / fondo −42 dBFS / relación 27 dB; 02-formato-canva −16,8 / −0,6 / −41 / 26; 03-recorrido-cv −18,5 / −0,5 / −33 / 16 (voz poco sobre el ruido); 04-cierre: silencio total. Picos justo sobre el −1 dBTP inicial; sonoridad cerca del objetivo −16.
- Suite: +2 comprobaciones (14/14, ~60 s); sabotaje (leer la primera coincidencia) detectado.

## Revisiones por marca de tiempo (rama revisiones-tiempo, pendiente de unir) — Fase 9
- tools/revisiones.py <slug> "mm:ss nota" [--archivo f.txt] [--json]: SOLO LEE. Tiempo del video FINAL (estudio-data-cortado.json) → clip, segundo dentro del clip, frase (±2 s), piezas activas (sub/title/trans/recurso de la selección), aviso si cae a <0,5 s del borde de un clip, y área del sistema por palabras clave (subtítulo, título, transición, recurso, audio, corte). Tema no reconocido: lo dice, no adivina.
- Defectos encontrados al ensayar y arreglados: "subtítulo" activaba también el área de títulos (contiene "título"; ahora lookbehind) y "9:99" se aceptaba como 639 s (ahora rechaza segundos ≥ 60 en mm:ss).
- Suite: +1 comprobación (15/15, ~61 s); sabotaje (quitar el lookbehind) detectado.
- Con esto se cierran las 3 piezas del curso de Cooperson que estaban pendientes (cortes, audio, revisiones por tiempo). Quedan: Jad M.H sin enlace, 15 estilos de subtítulo sin conectar, probar en Safari, material propio con recursos reales.

## Plan de mejoras acordado tras Jad M.H (5 etapas) y avance
Etapa 1: barra de edición (#tl, cortes.js/reproduccion.js) más precisa: zoom, imán a bordes de palabra/clip, fotograma a fotograma, deshacer. FALTA saber qué le resulta impreciso (se le preguntó). Etapa 2 (cambiada por él: arrastrar VIDEOS/tomas, "de la forma más organizada"): zona de soltar con 3 destinos (tomas del video, recursos, referencia solo-catálogo). Etapa 3: notas con alcance (video/pieza/perfil). Etapa 4: visuales por minuto y sonoridad por plataforma. Etapa 5 (si quiere): promover escena, referencias calificadas, re-render parcial.
## Etapa 2, paso A (rama arrastrar-contenido): tools/ingestar_toma.py
- Núcleo CLI que la zona de soltar usará: copia a assets/clips/NN-nombre.mov (-c copy, si falla reencoda), proxy 640 de alto, Whisper local (small|medium multilingüe, ya en ~/.cache/hyperframes/whisper; no descarga), agrega a estudio-data.json con start = total previo. Escritura atómica; rollback de lo copiado si falla; no sobrescribe; rechaza no-video/extensión/inexistente.
- Medido: toma de 6 s con small ≈ 1,7 s total; 2ª toma empieza en 6,028 s (= dur de la 1ª).
- Hallazgo: Whisper inventó 15 palabras sobre un tono puro sin voz (alucinación). Con voz real no se ve; límite documentado.
- Suite +1 comprobación (sabotaje: quitar el rollback se detecta). Pendiente: paso B servidor (subida por trozos a disco, tope de tamaño, solo extensiones de video/imagen, mismo Origin) + zona de soltar; paso C destinos recursos y referencia; luego pegar con Ctrl+V.

## Etapa 2, pasos B y C (rama arrastrar-contenido): zona de soltar en el Estudio
- Servidor: POST /api/subir?destino=toma|recurso|referencia&nombre=… (cuerpo = archivo en bruto, a disco por trozos de 1 MB en .subidas/; Origin obligatorio; topes 3 GB video / 25 MB imagen; extensiones por destino; contenido real: ffprobe para video, bytes mágicos para imagen; nombre limpio sin salir de la carpeta; no sobrescribe → -2). GET /api/subida = estado de la ingesta (una a la vez; la 2ª da 409). La toma lanza tools/ingestar_toma.py --mover (borra el original al terminar bien).
- Interfaz: tools/estudio/subir.js (3 zonas, botón ＋ Subir, Ctrl+V de capturas → recurso, avance de subida, botón recargar al terminar la toma). Se carga DESDE cortes.js y está excluido en tools/huella.mjs: verificado que la huella de cv-v2 NO cambia (16a48974989c5c5c antes y después) → no pide rehornear.
- Pruebas: suite +1 comprobación (13/13 rápida; completa 17 con las demás): protecciones, tres destinos y zona de soltar con arrastres simulados en Chrome (tools/calidad/subir.mjs). Sabotaje (quitar verificación de contenido y tope) detectado. Proyecto temporal videos/zz-suite-subida se borra siempre; no deja archivos en referencias/.
- Límites: subir un recurso NO lo enlaza a una tarjeta (sigue siendo recursos.json/marcas); NO probado en Safari; no probado que una toma nueva entre bien en un proyecto que ya tiene cortes.json (estudio-data-cortado se regenera con video.sh, sin verificar); Whisper puede inventar palabras en audio sin voz.

## Jad M.H — "Ronin Editor" (9Vp5TUE1v5s; transcripción local referencias/jad-editor-gratis-transcripcion.txt, 12,6 K letras, dura ~8:50 aunque el reel decía 11:13)
Qué es: app de escritorio gratis (Windows beta; Mac "en 2-3 días") que edita sola a partir de A-roll + audio + B-roll + 1 línea de objetivo; se conecta a la suscripción de IA del usuario (Claude Code, Codex, Gemini o CLI propio). NO se instala ni se prueba (código sin verificar; no es lo que pidió). Las cifras de vistas del autor (150K en 48 h, etc.) son autodeclaradas, no verificadas.
Ideas que sí sirven a nuestro sistema (comparadas con lo que ya tenemos):
1. Gusto = referencias CALIFICADAS (pasa / partes / me encanta) + QUÉ parte admiras (ritmo, movimiento/transiciones, encuadre/zoom, tipografía, sonido) + «pins» con nota en un fotograma. Nosotros: biblioteca-estilos.md + miniaturas, pero sin calificación ni "qué parte" por pieza. Hueco posible.
2. Notas con ALCANCE: solo este video / esta pieza de referencia / regla de perfil permanente. Nosotros: revisiones.py ubica la nota pero no guarda alcance; correcciones.md es manual y la regla nace a las 3 repeticiones. Hueco: guardar la nota con alcance y que "perfil" pase directo a reglas.
3. "Promote winner": guardar UNA escena que gustó como plantilla reutilizable. Nosotros: receta propia es de TODO el video; no hay por pieza/escena. Hueco.
4. Re-render solo de lo marcado (V1→V2 sin rehacer todo). Nosotros: huella decide si re-hornear, pero el render es completo (≈1,2–1,6× la duración). Hueco medible, no urgente.
5. «Visuales por minuto» como métrica de ritmo + ritmo ajustable (más ágil / balanceado / pausado). Nosotros: no medimos cambios visuales por minuto en los videos. Barato de medir con datos propios.
6. Preset por plataforma: relación de aspecto, fps, zona segura y SONORIDAD. Coincide con lo ya hecho (zona segura) y con audio_medir (objetivo −16 LUFS inicial, por plataforma aún no).
7. Aprende de varios canales sin copiar a uno solo (extrae elementos). Coincide con nuestra regla de no copiar diseños tal cual.
8. Su propia prueba reconoce que con 5 clips la primera salida sale "vacía/tenue": más referencias mejoran. Coincide con "el límite es el gusto".
Propuesta (nada hecho, sin decidir): primero 2 y 5 (baratas, solo lectura/datos); 3 después; 1 y 4 más grandes.
