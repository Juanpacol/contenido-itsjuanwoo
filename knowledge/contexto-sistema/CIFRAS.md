# CIFRAS CLAVE (medidas reales de esta sesión; no inventar otras)

## Reel @sam.john.creates (referencias/samjohncreates.mp4)
- 49,4 s, 960x720, ~95 BPM. Cortes: 42 con `hyperframes measure events` (43 tramos); una medición manual anterior dio 55.
- Pantallas de color con texto: 9 de 43 tramos (0,1,2,3,4,8,13,30,37) tras descartar 5 falsos (interfaz/cara: ≥9 líneas de tinta).
- "the problem": fondo #FC6100, texto #333331, ancho 75 % (el automático da 83 %: usar el manual). "with": fondo #24251E, texto #E8E8E7.
- Letras que crecen (tramo 0, 0–0,57 s): fondo crema #EEEDE7, texto #1D1D1C; destello 2 cuadros fondo #B6B412 + texto #FA7101; 1 cuadro texto azul #264877. Ancho final 0,892; nuestra pieza 0,894 (+0,2 %), alto +4,9 %.
- Texto detrás del sujeto "THISSSSS" (≈4,27–5,0 s): color #E0E0E0, una S cada ~0,1 s, desliza ~0,2 del ancho en ~0,5 s. Ancho 0,536 / alto_w 0,097; nuestra pieza −0,6 % / −0,6 %.
- Destello térmico (cuadros 128–129, 2 cuadros): ámbar #FDB100 → amarillo #F2F501; texto #FB7300; persona #42017D con borde #C601CD.

## Calidad / rendimiento
- Tolerancia del ciclo de calidad: ±5 % en ancho y alto.
- Parpadeo de subtítulos: 38 escrituras por 37 palabras en 15 s; 18–30 de 38 eran idénticas (24 en caption-clip-wipe) → arreglo a75e7a5 → 0.
- remove-background (u2net, CoreML): 60 cuadros en 4,7 s ≈ 78 ms/cuadro; tarea completa recorte.py de 2 s ≈ 13 s. Modelo ~176 MB ya en ~/.u2net/.
- Miniaturas: 53 imágenes ≈ 428 KB; 27 piezas marcadas "sin_miniatura" a propósito.
- Horneado cv-v2: 132,38 s de video; 299–344 cambios de estado según selección (863 con título crece sin cambiar de código).

## Reel de referencia DzV8EyqJu (referencias/ref-DzV8EyqJu.mp4)
- 39,4 s, 720x1280, 22 MB webm grabado, toma única (0 cortes), 153 palabras ≈ 234 pal/min.
- Estructura: gancho+rejilla de avatares 0–5 s; 1/3 ≈5–18 s; 2/3 ≈19–27 s; 3/3 ≈27–39 s. Tiempos ±0,7 s (hoja a 1,5 cuadros/s).

## Curso Saraev (5C_l4yBFeq8)
- 56:50. Capítulos: 1:58 cuatro clases; 7:22 pasos; 13:38 recrear un estilo; 23:44 iteración y gusto; 30:54 automatizar; 36:20 cómputo; 46:01 dinero; 54:30 publicar.
- Cifras que él dice (sin verificar): 30 M de vistas en 30 días; 20–50 centavos por short en la nube; benchmark 45,8 s → 68,6 s de la edición.
- Transcripción local: referencias/curso-saraev-transcripcion.txt (442 fragmentos, ~79 600 caracteres, subtítulos automáticos con errores).
## Curso Cooperson (damQlMUf3Y8): 1:19; capítulos del creador: 21:15 setup, 29:11 rough cut, 33:08 audio (limitador −6 dB), 40:05 gráficos, 54:26 guardar como skill, 55:16 SFX, 1:01:45 revisiones.

## Commits clave (rama ciclo-calidad)
84e0c70 modular+catálogo en datos · a41541d analizar_reel/pantallas/sonidos · 60d3340 miniaturas · 0b09c05 miniaturas CV/Cierre · 9cb4910/de94846 pestaña Sonido · e8b23ed guarda de tiempo · a75e7a5 anti-parpadeo (arreglo real) · b46750c prueba parpadeo · cbf621e/d064fbb letras que crecen · 0f42e5f texto detrás + recorte · 302ca84 regla del flujo · d6206b2 regla de miniaturas · ad815b8 destello térmico · 2ae256b grabar_referencia.

## Fase 1 — resultado del comprobador sobre cv-v2 (solo lectura, 2026-12-17)
- Muletillas: 9 en 326 palabras = 1 cada 36 (límite de partida 1 cada 18: ok). Gancho: 0 en 31 palabras (ok). Cierre: sin palabras transcritas (3 s).
- Palabras repetidas: 3 candidatos («se ve muy» 24,4 s; «en la parte» 71,1 s; «que tipo de» 89,0 s).
- Zona segura: AVISO real, subtítulos en y=1300 px (capY 390 + 46 > 426,2 = 74 % de 576). Coincide con el "⚠ 1 fuera de zona" del Estudio, que antes no se explicaba.
- Cadencia de cortes: gancho 1 cada 4,1 s; formato-canva 9,2 s; recorrido-cv 13,4 s (objetivo 1–2 s, informativo).
- Ritmo: 148 pal/min en total (153 / 157 / 150 por clip). Referencia del reel DzV8EyqJu: 234 pal/min.
- Umbrales: muletillas 1/18 (general) y 1/40 (gancho y cierre); zona 9 %–74 % del alto; separación mínima título–subtítulo 70 px de vista previa.

## Fase 2 — medición de tiempos
- Sin cifras reales todavía: video.sh aún no ha corrido con el medidor (cv-v2 no se hornea sin su orden). Primera línea real: la próxima vez que pida render.
- Prueba de juguete (carpeta temporal): 3 corridas (con render, sin render, con fallo) → se guardan las 3; el fallo conserva código 1; sin procesos colgados.
- Se guardan las últimas 50 corridas; razón = tiempo total / duración del video (cv-v2 dura 132,38 s).

## Fase 3 — superposición
- Pruebas de sentido común de superponer(): mismo contra sí mismo 100 %; misma forma desplazada 100 % (se alinea por caja); forma con un trozo menos 75 % (coincide con la cuenta a mano: 7200/9600).
- Caso real sam-letras-crecen: solape de siluetas 65 % con ancho +0,2 % y alto +4,9 %. La imagen muestra la 1.ª línea casi alineada y la 2.ª desplazada (nosotros centramos, el reel la pega a un lado).
- Hallazgo: las capturas heredaban la selección guardada del video (con trans=corte-color salía una pantalla roja entera). Arreglado partiendo de DEF.
- Fallo intermitente conocido: la página del Estudio a veces carga lenta y la captura falla; comparar.py reintenta 3 veces.

## Fase 4 — laboratorio (primer tramo)
- Aspecto por defecto de dos-lineas tras parametrizarla: diferencia 0,0 por píxel contra la miniatura anterior (360x218).
- 56 combinaciones = 14 pares de tipografías × 4 paletas; salto 11 (coprimo con 56) reparte 11 variantes + el original = 12 casillas. Con salto 7 repetiría (56 es múltiplo de 7): la comprobación del propio script lo detectó.
- Prueba de punta a punta (elegir → botón ★ → aplica → Volver al original): tlf aplicado con 9 claves, tlf final {} ; entrada de prueba borrada; selección de cv-v2 idéntica.
- Tipografías disponibles: Inter, Instrument Serif (normal e itálica), Archivo Black, Yellowtail, Caveat, Montserrat Black, JetBrains Mono (todas con @font-face en Estudio y render).

## Fase 4b — conexión de piezas al laboratorio
- crece, apilado y texto-detras salen idénticas por defecto (miniaturas sin cambio). 4 piezas conectadas en total.
- Hallazgo: las miniaturas viejas eran de otra época (paleta "marca", acento amarillo #FFE14D); las nuevas parten de DEF (paleta híbrida, acento beige #E4BDA0 = palabra_clave de assets/paleta.json). Se regeneraron todas (38 cambiaron; commit 2451ee0).
- Recorte de la hoja de crece ampliado a [0,05–0,51] para no cortar variantes altas (Caveat, Yellowtail, Instrument Serif).

## Fase 5 — resolver marcas (reel DzV8EyqJu, transcripción local referencias/ref-DzV8EyqJu/transcript.json, 153 palabras)
- 14 marcas de ejemplo → 14 ok. Tiempos resueltos: titulo 0,1 s; agenda 3,0; seccion 1/3 5,1; tarjeta 5,9; etiqueta Claude Code 11,2; seccion 2/3 18,6; tarjeta 19,9; etiquetas 22,5 y 24,5; seccion 3/3 27,0; tarjeta 27,8; etiquetas 32,3 y 33,8; cierre 37,6.
- Medido a ojo en cuadros del reel: secciones ≈5,3 / 18,7 / 27,3 s (coinciden con ±0,3 s). Las etiquetas del reel aparecen ~1,5 s después de decir la palabra (Antigravity: dicha 22,5, visible ≈24).
- Pruebas negativas: tipo inexistente, sonido fuera de catálogo, argumento vacío, numeración desordenada, sección sin tarjeta, frase inexistente (mejor candidato 0,42) y marca fuera de orden (no inventa tiempo): todas detectadas; código de salida 1.
- Umbrales de coincidencia: ok ≥ 0,90; aprox ≥ 0,75.

## Fase 5b — piezas de Lista de recursos
- Valores por defecto: rcy 0,36 (altura desde arriba), rcw 0,65 (ancho), rcs 18 px (contador), rts 9,5 px (etiquetas). Fundido de 0,25 s al entrar y salir.
- Reel de origen: tarjeta ≈0,65 del ancho, arriba contador 1/3 blanco en negrita, etiquetas = rectángulos blancos con texto negro bajo la tarjeta; la tarjeta llega casi al borde inferior (≈0,63–0,95 del alto), fuera de la zona segura (límite 0,74): la nuestra queda más arriba.
- Subtítulos: suben a (rcy×1920 − 230) px de video = 138,4 px de vista previa con rcy 0,36 (antes 345 px); vuelven fuera de la sección.
- Pruebas: 0 reescrituras en estado estable; fundido 0,5 a ±0,125 s del borde; etiquetas en orden; piezas apagables por separado; el horneado capta la capa (largo 18 157 con imagen de datos URI) y la posición del subtítulo.
- Resolución de marcas → recursos.json con el reel: secciones 5,11–18,59 / 18,59–26,99 / 26,99–37,56 s (a ojo: 5,3–18,5 / 18,7–26,7 / 27,3–fin).
- Regresión: 0 parpadeo en los 20 estilos; sam-letras-crecen .894/.528 igual; validar sin avisos.

