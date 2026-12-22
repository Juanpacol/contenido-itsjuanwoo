# Análisis de interfaz de referencia y propuesta para el Estudio

Análisis de la interfaz mostrada en el reel de referencia (`referencias/ui-referencia-KzED1Ih.mp4`, 9,3 s, 19 cuadros `c01.png`–`c19.png` y recortes ampliados) frente al estado actual del Estudio (`tools/estudio/`). Interesa el patrón de diseño y organización, no la identidad ni textos del producto de la creadora.

---

## 1. Qué se ve (descripción fiel por pantalla)

El editor de referencia corre como aplicación de escritorio (ventana con semáforo de macOS y barra lateral fija a la izquierda) y recorre cinco pantallas distintas a lo largo del video.

### Barra lateral izquierda (presente en toda la app)
- Columna angosta y fija sobre fondo casi negro, con el logo en la parte superior y 5 secciones verticales con ícono + etiqueta corta centrada debajo: **Projects**, **Video Editor**, **Thumbnail Studio**, **Styles** y **Assets**.
- La sección activa se marca con una cápsula/botón redondeado claro (lila suave) detrás del ícono, lo que permite leer de un vistazo en qué módulo se está.

### Pantalla 1 — Nuevo proyecto (`c01.png`)
- **Tema:** superficie clara (blanco/gris muy claro) dentro del marco oscuro de la ventana, lo que separa visualmente la fase de «armar proyecto» de la fase de «editar» (oscura).
- **Cabecera:** flecha atrás + título *New project* a la izquierda; a la derecha dos selectores discretos en píldora (cuenta/perfil y relación de aspecto *Vertical 9:16*).
- **Cuerpo en 2 columnas:**
  - Izquierda (*Your footage*): zona amplia de arrastrar y soltar con borde punteado, ícono de subida sobre mancha de color y botón oscuro *Choose files*.
  - Derecha (*Make it look like*): contenedor con fondo lila muy tenue, encabezado con 3 pestañas en píldora (*Saved style* activa en negro, *Reference*, y una tercera opción pequeña cuyo texto no se alcanza a leer con total certeza) y cuadrícula 2×2 de tarjetas de estilo. Cada tarjeta muestra 3 fotogramas verticales lado a lado, una minibarra de colores que resume el ritmo/pistas del estilo, nombre del estilo y conteo de uso (*Used in N videos*).
- **Barra inferior (footer):** franja oscura en píldora con un interruptor a la izquierda (*Keep my cuts — Your timing stays. Edits only go on top.*) y un botón principal a la derecha con degradado (*Make the first edit*).

### Pantalla 2 — Generación del primer corte (`c02.png`–`c03.png`)
- **Cabecera del proyecto (oscura):** flecha atrás + nombre del proyecto + subtítulo *Saved just now* a la izquierda; al centro un selector segmentado en píldora de 3 pasos (**Edit** | **Cover** | **Export**).
- **Cuerpo en 2 zonas:**
  - Centro: dos marcos verticales 9:16 lado a lado (toma original a la izquierda, versión editada construyéndose a la derecha con borde luminoso suave). Debajo, una línea de tiempo simplificada con dos filas (*Reference* y *Yours*) mostrando bloques de color que se van llenando.
  - Derecha (*Making your first edit*): lista vertical de 6 pasos con indicador circular de progreso (activo con círculo degradado, completado en verde lima, pendientes en contorno gris) y subtítulo descriptivo por paso (*Read your footage*, *Matched the pacing*, *Wrote the captions*, *Placed app screens*, *Balanced sound*, *Drafted covers*).

### Pantalla 3 — Editor de video y línea de tiempo (`c04.png`–`c08.png`)
- **Estructura en 3 paneles principales + panel lateral derecho contextual:**
  - **Arriba izquierda (*Script*):** lista vertical de frases con marca de tiempo (`0:00`, `0:03`, `0:06`…). La frase que está sonando se resalta en una tarjeta redondeada color lila claro con texto oscuro; el resto va en texto blanco sobre gris oscuro.
  - **Arriba centro:** reproductor 9:16 centrado sobre un lienzo gris oscuro limpio, sin controles flotantes encima del video.
  - **Abajo (todo el ancho del área de trabajo):** línea de tiempo multipista dentro de una tarjeta oscura redondeada:
    - Barra superior de la línea de tiempo: botón circular blanco de Play/Pausa + tiempo actual/total (`0:06 / 0:38`) a la izquierda; a la derecha, píldoras oscuras de acciones directas (**Split**, **Swap**, **Speed**, **Volume**) y un botón destacado con degradado (**Ask AI about this**).
    - Regla de tiempo (`0:00`, `0:05`, `0:10`…) y cabezal vertical blanco con tirador redondeado arriba.
    - 5 pistas etiquetadas a la izquierda, cada una con un color distinto: **Captions** (bloques lila), **Screens** (bloques celeste), **Cards** (bloques amarillo pastel), **You** (tira continua de miniaturas de fotogramas) y **Sound** (forma de onda de audio).
  - **Derecha (panel claro, visible parcialmente en `c04`–`c05` y abierto en `c08`):** panel de contraste claro (blanco/azulado muy suave) para edición asistida: muestra la instrucción enviada, un resumen de lo aplicado con botones *See it* / *Undo*, y abajo un campo de texto con botón *Skills*.

### Pantalla 4 — Estudio de portada / Cover (`c09.png`–`c16.png`)
- Mantiene la misma cabecera del proyecto con **Cover** activo en el selector central y un botón verde lima (*Use this cover*) en la esquina superior derecha.
- **3 columnas:**
  - Izquierda (*Best faces*): tira superior de rostros detectados + cuadrícula 2×2 de fotogramas verticales seleccionables (el elegido lleva borde claro/lila).
  - Centro: vista previa grande de la portada 9:16 con el texto y elementos encima; en `c15`–`c16` aparecen debajo 4 variantes en miniatura para alternar diseños. A la derecha del lienzo, dentro del mismo panel oscuro, un bloque *On your profile* con cuadrícula 3×2 simulando cómo se ve la portada junto a publicaciones previas del perfil.
  - Derecha (panel claro, `c12`–`c14`): controles mínimos y muy limpios: dos campos de texto (*Words*), selector circular de 5 colores (*Color of the last word*), casilla *Also make: Feed post, 4:5* y campo inferior para pedir ajustes en texto libre.

### Pantalla 5 — Exportar (`c17.png`–`c19.png`)
- Se ve parcialmente detrás de una ventana flotante que reproduce el MP4 final (`5 ways reel.mp4`).
- Detrás se alcanza a distinguir: a la izquierda un panel oscuro titulado *How it will look* con vistas previas verticales (con simulación de interfaz de red social encima) y a la derecha una tarjeta clara con lista de verificación/resumen y botón verde lima abajo (*Exported* o *Export*). Los textos completos del panel de exportación quedan tapados por el reproductor.

---

## 2. Sistema visual

> Todos los códigos hexadecimales son **estimados** a partir de la grabación de pantalla con cámara (puede haber ligera desviación por iluminación cálida y balance de blancos del monitor).

- **Paleta:**
  - Marco exterior / barra lateral: negro grafito `#141416` (estimado).
  - Lienzo y paneles oscuros del editor: gris carbón `#222326` y superficies elevadas `#2B2D31` (estimado).
  - Paneles de configuración / asistente / nuevo proyecto: blanco frío `#F5F6FA` (estimado) con texto oscuro `#18181B`. Usa el cambio oscuro ↔ claro para separar «lienzo/timeline» (donde miras el video) de «controles/decisión» (donde escribes o eliges).
  - Acentos: lila pastel `#D8C8FF` (pestaña activa, frase activa del guion, pista *Captions*), celeste `#7EC8F2` (pista *Screens*), amarillo lima `#D9F25C` (CTA *Use this cover*, paso completado, pistas *Cards* en amarillo más suave `#EAE07B`), y degradado celeste → lavanda → coral `#7AC7F9 → #D4B5FF → #FF9E8A` reservado solo para los botones de IA (*Make the first edit*, *Ask AI about this*).
- **Tipografía:** sans-serif geométrica/neogrotesca limpia (estilo Inter / SF Pro / Plus Jakarta Sans), pesos regular (400), medium (500) y semibold (600). Jerarquía clara sin abusar de mayúsculas: títulos de panel en ~15–16 px semibold, cuerpo/guion en ~13 px, marcas de tiempo y etiquetas de pista en ~11 px.
- **Radios de esquina:** muy generosos y consistentes: ~16–20 px en paneles contenedores, ~12–14 px en tarjetas y vista previa 9:16, `999px` (píldora completa) en pestañas de navegación, botones de acción y bloques de la línea de tiempo.
- **Bordes, sombras y brillos:** casi sin bordes duros; la separación entre zonas se logra con diferencia de tono de fondo y huecos (gaps) de ~8–12 px. Solo el elemento seleccionado (portada activa, bloque de pista seleccionado, marco en generación) lleva un borde claro de 1,5–2 px.
- **Iconografía:** íconos de trazo fino (line icons, estilo Lucide), pequeños y siempre acompañados de etiqueta corta de 1–2 palabras.
- **Densidad:** baja a media. Mucho aire alrededor del reproductor 9:16 y dentro de los controles; nunca aparecen más de 4–6 controles por panel a la vez.
- **Uso del color para separar pistas/estados:** cada pista de la línea de tiempo tiene un color propio de baja saturación (pastel) con texto oscuro legible adentro, en lugar de líneas delgadas o puntos difíciles de distinguir.

---

## 3. Flujo de punta a punta

El recorrido está partido en **3 fases lineales** visibles en la cabecera (`Edit → Cover → Export`), precedidas por una pantalla de entrada (`New project`):

1. **Entrada (*New project*):** solo pide dos decisiones: (a) soltar el material, (b) elegir una receta/estilo visual. Oculta todo ajuste fino de subtítulos, fuentes o transiciones. Un único interruptor (*Keep my cuts*) resuelve si respeta los cortes previos.
2. **Armado automático (*Making your first edit*):** muestra progreso por etapas legibles en lenguaje humano en vez de logs técnicos.
3. **Edición (*Edit*):** concentra en una sola vista lo que el creador ajusta de verdad: texto/guion a la izquierda, video al centro, pistas de color abajo y ajustes puntuales a la derecha. Las acciones secundarias (*Split*, *Swap*, *Speed*, *Volume*) viven pegadas a la línea de tiempo, no en menús anidados.
4. **Portada (*Cover*):** separa completamente la elección de fotograma y texto de portada en su propia fase, con vista previa en cuadrícula de perfil (*On your profile*).
5. **Exportar (*Export*):** muestra cómo quedará el video final y un botón único de salida.

**Patrón clave:** en cada paso solo se ven los controles de ese paso. No mezcla en una misma pantalla la configuración global, la revisión técnica, los cortes y el render.

---

## 4. Estado actual del Estudio

Análisis a partir de `tools/estudio/estudio.html`, `tools/estudio/panel.js`, `tools/estudio/linea.js`, `tools/estudio/cortes.js` y `tools/estudio/README.md`. *(No se tomó captura en vivo porque no se levantó servidor ni se tocaron carpetas de `videos/`.)*

### Organización actual
- **Cabecera (`48px`):** título *Estudio de reels · itsjuanwoo · CV v2* (hardcodeado en `estudio.html`), más 4 botones: *✓ Todo en zona*, *↶ Deshacer*, *↷ Rehacer*, *Guardar para Claude* (y *＋ Subir* inyectado por `subir.js`).
- **Layout principal en 2 columnas (`372px` fija a la izquierda | `1fr` a la derecha):**
  - **Columna izquierda (`#left`):** reproductor 9:16 (`324×576px`), 2 filas de botones de transporte (`⏮`, `‹ 1s`, `‹ 1f`, `▶`, `1f ›`, `1s ›`, `⏭` + contador de tiempo + `Loop`, `Sonido`, `Zona`) y una nota explicativa abajo.
  - **Columna derecha (`#right`):** apila 4 bloques verticales:
    1. **Línea de tiempo (`#tlw`):** barra de herramientas (`－`, `＋`, `Ver todo`, `↶ Cortes`, `↷ Cortes`, `Guardar cortes` + texto largo de atajos a la derecha), `<canvas id="tl" height="92">` con barras finas/colores fuertes y leyenda de 5 colores abajo.
    2. **Barra de estado (`#estado`, inyectada por `cortes.js`):** 4 chips (*Cortes*, *Estilo*, *Horneado*, *Render*) arriba de las pestañas.
    3. **Navegación (`#nav`):** 9 pestañas planas en una fila: *Cortes*, *Recetas*, *Estilo*, *Títulos*, *Transiciones*, *Efectos*, *Color*, *Sonido*, *Final*.
    4. **Panel de contenido (`#panel`):** siempre abre con una fila de utilidad (`★ favorito · ✕ ocultar · Ver ocultos (N)`), luego una caja de guía (`👁 ...`), y debajo listas largas de tarjetas (`.gr` con `minmax(230px, 1fr)`), sliders (`input[type=range]`), bloques de ajustes y `<details>`.

### Qué se ve a la vez y qué resulta ruidoso o desordenado
1. **Sobrecarga vertical en la columna derecha:** antes de llegar al contenido real de una pestaña, el ojo atraviesa 6 franjas apiladas (cabecera → controles de zoom/atajos → canvas de timeline → leyenda → chips de estado → 9 pestañas → barra de favoritos/ocultos → caja de guía). En pantallas de portátil, el panel útil queda comprimido.
2. **9 pestañas al mismo nivel sin jerarquía de flujo:** *Cortes*, *Recetas*, *Estilo*, *Títulos*, *Transiciones*, *Efectos*, *Color*, *Sonido* y *Final* compiten igual visualmente, aunque *Cortes* es el paso 1, *Recetas/Estilo…* es el paso 2 y *Final* es el paso 3. Además, *Final* apila 4 subpaneles largos seguidos (`mezcla` + `textos` + `avisos` + `render`), haciendo mucho scroll.
3. **Mucho texto explicativo permanente en pantalla:** casi cada pestaña, tarjeta y barra tiene párrafos de ayuda (`<p style="color:#888">...`), atajos escritos en línea (`Arrastra: recorrer · Shift + arrastra: cortar · Alt: sin imán...`) y textos heredados específicos de un video anterior (`CV v2`, `clip 03`, `IMG_3062` en `avisos`).
4. **Estilos visuales inconsistentes (inline vs. CSS):** `estudio.html` tiene una hoja de estilos mínima (`:root` con 5 variables) y el resto de colores, bordes y tamaños están repartidos inline en `panel.js`, `cortes.js` y `linea.js` (`#1d1d20`, `#232327`, `#16161a`, `#0f0f11`, `#1c1606`, etc.).
5. **Controles de transporte dispersos:** hay 10 botones bajo el reproductor repartidos en dos filas más el contador, y otros 5–6 botones sobre la línea de tiempo (incluyendo dos sistemas distintos de Deshacer/Rehacer: uno en el header para estilo y otro en la timeline para cortes).

---

## 5. Propuesta de rediseño, priorizada

> **Restricción técnica del Estudio:** `tools/huella.mjs` excluye `panel.js`, `cortes.js`, `linea.js` y `subir.js` de la huella del horneado, pero **sí incluye `estudio.html`** (ver `tools/estudio/README.md`). Conviene agrupar cambios de `estudio.html` en un solo paso controlado o inyectar hojas de estilo de UI desde `panel.js` mientras se itera, para no invalidar horneados innecesariamente.

### (a) Tokens de diseño propuestos (marca itsjuanwoo)

Paleta oscura limpia, con jerarquía por elevación de grises (sin bordes pesados) y el rojo de marca `#E11D2E` reservado únicamente para la acción principal y el elemento activo — evitando saturar la pantalla.

```css
:root {
  /* Superficies (jerarquía por elevación) */
  --bg-app: #0B0B0D;        /* marco exterior y barra lateral */
  --bg-canvas: #121215;     /* fondo del reproductor y timeline */
  --bg-panel: #18181C;      /* paneles y tarjetas en reposo */
  --bg-elevated: #222228;   /* hover, controles, píldoras activas neutras */
  --bg-input: #0F0F12;      /* campos de texto y selects */

  /* Bordes sutiles */
  --border-subtle: rgba(255, 255, 255, 0.07);
  --border-strong: rgba(255, 255, 255, 0.16);

  /* Texto */
  --text-primary: #F4F4F6;
  --text-secondary: #A1A1AA;
  --text-muted: #71717A;

  /* Marca itsjuanwoo */
  --brand: #E11D2E;
  --brand-hover: #F0283A;
  --brand-soft: rgba(225, 29, 46, 0.14);
  --brand-border: rgba(225, 29, 46, 0.55);

  /* Estados y pistas de línea de tiempo (baja saturación para lectura cómoda) */
  --ok: #34D399;
  --ok-soft: rgba(52, 211, 153, 0.14);
  --warn: #FBBF24;
  --warn-soft: rgba(251, 191, 36, 0.14);
  --track-words: #D4D4D8;
  --track-titles: #F472B6;
  --track-media: #60A5FA;   /* CV / recursos / pantallas */
  --track-trans: #FBBF24;
  --track-cut: rgba(225, 29, 46, 0.42);

  /* Tipografía */
  --font-ui: "Inter", system-ui, -apple-system, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, monospace;
  --text-xs: 11px;
  --text-sm: 12px;
  --text-base: 13px;
  --text-title: 15px;

  /* Radios y sombras */
  --radius-sm: 8px;
  --radius-md: 12px;
  --radius-lg: 16px;
  --radius-pill: 999px;
  --shadow-panel: 0 8px 24px rgba(0, 0, 0, 0.35);
  --shadow-focus: 0 0 0 2px var(--brand-soft);
}
```

### (b) Organización de pantalla propuesta

En lugar de 9 pestañas planas y 6 barras apiladas arriba del panel, agrupar el Estudio en **3 fases claras en la cabecera** (inspirado en `Edit | Cover | Export` de la referencia) + **subnavegación limpia**:

- **Cabecera (`52px`):**
  - Izquierda: nombre real del video/slug (no `CV v2` fijo) + indicador discreto de estado (*Guardado* / *Pendiente*).
  - Centro: selector segmentado en píldora de **3 fases**: **1. Cortes** · **2. Estilo** · **3. Exportar**.
  - Derecha: `↶` `↷` (íconos compactos), `＋ Subir`, y CTA rojo único (**Guardar** o **Renderizar** según la fase).
- **Zona superior izquierda (reproductor):**
  - Video 9:16 con más aire y radios de `16px`.
  - Una sola barra de transporte compacta debajo (`⏮` `‹ 1f` `▶` `1f ›` `⏭` + tiempo en mono) y 3 toggles discretos en píldora (`Loop`, `Sonido`, `Zona segura`).
- **Zona superior derecha (panel contextual según la fase):**
  - En **1. Cortes:** transcripción clicable limpia (estilo *Script* de la referencia, con marca de tiempo a la izquierda y frase activa resaltada) + botón *Quitar pausas largas*.
  - En **2. Estilo:** barra lateral angosta o sub-píldoras compactas para las categorías (*Recetas*, *Subtítulos*, *Títulos*, *Transiciones*, *Efectos*, *Color*, *Sonido*). Las tarjetas de opciones pasan a ser más visuales (miniatura arriba, título y 1 línea corta abajo; ocultar/favorito visibles solo al pasar el mouse).
  - En **3. Exportar:** los 4 bloques actuales de `Final` ordenados en 2 columnas o tarjetas claras: izquierda (*Revisar mezcla* + *Zona segura* + *Textos*), derecha (*Resumen* + *Solo revisar* + *Guardar y renderizar* + barra de progreso por pasos estilo *Making your first edit*).
- **Zona inferior (todo el ancho, como en la referencia):**
  - Línea de tiempo abajo de toda la pantalla (no encerrada solo en la columna derecha). Así el reproductor y el panel ganan altura y la línea de tiempo gana ancho real para editar cortes y ver palabras con menos zoom.
  - Atajos de teclado movidos a un ícono `?` (tooltip/popover), quitando la línea larga de texto permanente.

### (c) Cambios priorizados

#### Hacer ahora (alto impacto, bajo/medio esfuerzo)

| # | Cambio | Patrón de la referencia | Archivo / zona | Tamaño | Riesgo |
|---|---|---|---|---|---|
| 1 | **Unificar tokens CSS y limpiar estilos inline** (superficies por elevación, radios `12/16px`, píldoras, menos bordes duros). | Jerarquía por contraste de tonos y radios generosos. | `tools/estudio/estudio.html`, `panel.js`, `cortes.js`, `linea.js` | Pequeño | Bajo (ojo: tocar `estudio.html` cambia huella de horneado). |
| 2 | **Reducir ruido superior en la columna derecha:** quitar la línea permanente de atajos (pasar a `?`), mover `★ favorito / ✕ ocultar / Ver ocultos` a un menú o filtro compacto, y colapsar las cajas de guía `👁` tras la primera vez (o con botón de cerrar). | Densidad baja y textos mínimos. | `panel.js`, `linea.js`, `cortes.js` | Pequeño | Muy bajo (fuera de huella). |
| 3 | **Agrupar las 9 pestañas en 3 fases en la cabecera** (`Cortes` · `Estilo` · `Exportar`), dejando las categorías de estilo como sub-píldoras solo dentro de `Estilo`. Quitar el texto fijo `CV v2` del header y los avisos viejos hardcodeados de `avisos`. | Selector segmentado superior de 3 pasos (`Edit · Cover · Export`). | `estudio.html`, `panel.js`, `cortes.js` | Mediano | Bajo. |
| 4 | **Rediseñar tarjetas de opciones y controles de ajuste:** miniatura arriba con relación consistente, `★` y `✕` solo en hover, sliders con etiqueta + valor alineados y menos cajas anidadas. | Tarjetas limpias de *Make it look like* y controles aireados. | `panel.js`, `estudio.html` | Mediano | Muy bajo. |
| 5 | **Progreso de render por etapas legibles** en la fase *Exportar* (Cortes → Sincronizar → Hornear → Validar → Render), dejando el log técnico dentro de un `<details>` colapsado. | Lista de pasos *Making your first edit*. | `cortes.js` (`vigilarRender`) | Pequeño | Muy bajo. |

#### Más adelante (mayor impacto estructural, esfuerzo mediano/grande)

| # | Cambio | Patrón de la referencia | Archivo / zona | Tamaño | Riesgo |
|---|---|---|---|---|---|
| 6 | **Mover la línea de tiempo a franja inferior de ancho completo** (debajo de reproductor + panel), y mejorar su lectura por pistas separadas con etiquetas a la izquierda (*Palabras*, *Títulos*, *CV/Recursos*, *Transiciones*, *Clips*). | Timeline multipista de ancho completo con pistas etiquetadas y bloques redondeados. | `estudio.html`, `cuadro.js`, `linea.js` | Grande | Medio (`cuadro.js` entra en la huella y requiere validar `capturar.mjs`/tests). |
| 7 | **Vista de Cortes estilo *Script* sincronizado:** mostrar frases por bloque con timestamp a la izquierda y resaltar automáticamente la frase activa mientras corre el video. | Panel *Script* de `c04`–`c07`. | `cortes.js`, `reproduccion.js` | Mediano | Bajo-medio. |
| 8 | **Unificar Deshacer/Rehacer** (un solo par de botones en cabecera que actúe sobre cortes cuando estás en fase *Cortes* y sobre estilo cuando estás en *Estilo*). | Cabecera limpia sin controles duplicados. | `nucleo.js`, `linea.js`, `estudio.html` | Mediano | Medio (toca estado de historial). |

### (d) Qué NO copiar de la referencia

- **Selector de cuenta/perfil (`For @...`) y gestión multi-proyecto (`Projects`):** el Estudio corre local por carpeta de video (`videos/<slug>`) para un solo creador; meter gestión de cuentas o proyectos en el navegador agrega complejidad sin valor.
- **Panel de chat con IA (*Ask AI about this* / *Skills*):** en este flujo Juan Pablo ya conversa con Claude en la terminal/chat y el Estudio es la herramienta visual determinística. Duplicar un chat dentro del Estudio rompería esa separación.
- **Módulo de *Thumbnail Studio* / *Best faces* / *On your profile*:** el pipeline actual no genera portadas ni extrae mejores rostros; construir eso sería un producto aparte, no una mejora de UI del Estudio.
- **Alternancia blanco brillante / negro en paneles laterales:** los paneles blancos de la referencia (`c08`, `c12`) lucen bien en un video promocional, pero en sesiones largas de edición nocturna generan fatiga visual; mantener todo el Estudio en tema oscuro consistente con acento `#E11D2E` es más cómodo y coherente con la marca.
- **Botones de edición destructiva en timeline (*Split*, *Swap*, *Speed*, *Volume*):** hoy los cortes se basan en `cortes.json` por tramos y el audio original se respeta; agregar controles que no existen en el motor solo frustraría.

---

## 6. Límites

### Qué no se pudo ver con claridad en el video
- La tercera pestaña junto a *Saved style* y *Reference* en `c01.png` (texto demasiado pequeño y comprimido para leerlo con seguridad).
- El contenido completo de la pantalla **Export** (`c17`–`c19`): la ventana flotante del reproductor `5 ways reel.mp4` tapa el centro y gran parte de la tarjeta derecha.
- Las pantallas **Projects**, **Styles** y **Assets** de la barra lateral nunca se abren en el video.
- Los códigos hexadecimales y tamaños en píxeles de la sección 2 son estimados, porque el video es una grabación con teléfono a un monitor bajo luz ambiental cálida.
- No se tomó captura en vivo del Estudio actual (la evaluación se hizo leyendo el HTML, CSS y JS actuales).

### Qué conviene confirmar con Juan Pablo antes de implementar
1. **Posición de la línea de tiempo:** ¿prefiere pasarla abajo a ancho completo (más espacio para cortar y ver palabras) o mantenerla arriba a la derecha como hoy?
2. **Estructura en 3 fases (`Cortes · Estilo · Exportar`):** ¿le resulta natural agrupar *Recetas, Subtítulos, Títulos, Transiciones, Efectos, Color y Sonido* dentro de `Estilo`, o prefiere tener *Recetas* como pestaña de primer nivel?
3. **Limpieza de textos de ayuda:** ¿ya conoce los atajos de la línea de tiempo y los textos `👁` para ocultarlos detrás de un botón `?`, o prefiere dejar alguno visible?
4. **Momento de tocar `estudio.html`:** como cambiar `estudio.html` invalida la huella de horneado de videos en curso, confirmar si conviene hacer primero los cambios de `panel.js`/`linea.js`/`cortes.js` (sin rehornear) o hacer todo el rediseño en un solo bloque cuando no haya un video a mitad de render.
