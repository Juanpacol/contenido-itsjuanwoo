# Cómo organizan los estudios profesionales su catálogo de efectos, plantillas y estilos

Investigación documental basada en documentación oficial y prácticas públicas de estudios de edición, motion graphics y postproducción. El objetivo es responder cómo estructuran, parametrizan, versionan y reutilizan sus bibliotecas de efectos, plantillas y estilos en cualquier video sin depender de proyectos aislados.

---

## 1. Taxonomía y nombres de categorías

Los estudios profesionales evitan mezclar en una sola carpeta recursos de distinta naturaleza. En la práctica, combinan **dos capas**: una estructura de carpetas estable (para disco local, NAS/SAN o sincronización) y una taxonomía funcional dentro del NLE (editor no lineal) o del gestor de activos (MAM/DAM).

### Categorías estándar de la industria
Los tres grandes ecosistemas de postproducción convergen en cuatro bloques funcionales base para plantillas de movimiento:
- **Títulos (`Titles`)**: tipografía animada, *lower thirds*, créditos y placas de texto que dejan visible el video inferior.
- **Transiciones (`Transitions`)**: animaciones que conectan el punto de corte entre dos clips (wipes, zooms, *whip pans*, glitches).
- **Efectos (`Effects`)**: filtros, estilizados, desenfoques, brillos o ajustes de color que se aplican encima de un clip existente.
- **Generadores (`Generators`)**: elementos visuales autónomos que no requieren un clip debajo (fondos animados, formas, degradados, partículas, *placeholders*).

A nivel de estudio global (*Studio Vault*), se añaden categorías transversales para recursos no nativos del NLE:
- `01_Elements_2D/` (overlays de grano, *light leaks*, formas, transiciones pre-renderizadas con canal alfa).
- `02_Elements_3D/` (shaders, HDRIs, modelos genéricos).
- `03_Audio_Library/` (SFX curados, *risers*, *whooshes*, sonidos de UI).
- `04_Templates_Presets/` (MOGRTs, macros, presets de animación, estructuras base de proyecto).
- `05_Brand_Kits/` (logos, tipografías, guías y paquetes por marca o cliente).

### Convenciones de nombrado
Para que un catálogo escale sin colisionar con los efectos nativos del software, los estudios usan prefijos estrictos, sin espacios ni caracteres especiales, y ordenados de lo general a lo específico:
- **Patrón de recurso global**: `[ESTUDIO/MARCA]_[Categoría]_[Descriptor]_[Variante]_[Resolución].[ext]`
  - Ejemplo: `STU_Trans_GlitchStutter_RGB_1080p.mov`
  - Ejemplo en DaVinci Resolve: `ST_LT_Minimalist_Line` (Estudio + Lower Third + Estilo), lo que agrupa todos los activos propios juntos en la interfaz en lugar de dispersarlos alfabéticamente.

---

## 2. Presets y plantillas parametrizadas

El principio rector en postproducción profesional es **ocultar la complejidad técnica y exponer solo los controles seguros** (*guardrails*). Quien diseña el movimiento construye el sistema; quien edita solo ajusta los parámetros permitidos.

### Adobe After Effects / Premiere Pro — Motion Graphics Templates (`.mogrt`)
- Se construyen en After Effects y se exponen en el **Essential Graphics Panel (EGP)**.
- **Controles con barreras**: se agrupan en secciones lógicas (`[TEXT CONTENT]`, `[BRAND COLORS]`, `[TOGGLES & OPTIONS]`) con comentarios guía (ej. *"Máx. 25 caracteres"*). Para evitar que el editor rompa la marca, se usan menús desplegables (*dropdowns*) con colores aprobados en lugar de selectores libres, y se bloquea la familia tipográfica.
- **Diseño responsivo en tiempo y posición**:
  - *Responsive Design – Time*: protege las regiones de entrada y salida (*intro/outro*) para que, si el editor estira o acorta el clip en la línea de tiempo, solo se extienda el tramo intermedio sin deformar la velocidad de la animación.
  - *Responsive Design – Position*: ancla elementos gráficos (como un *lower third* o logo) a bordes o zonas seguras del encuadre.

### DaVinci Resolve — Fusion Macros (`.setting`) y Power Bins
- **Power Bins**: carpetas compartidas a nivel de base de datos, accesibles desde todos los proyectos (ideales para logos maestros, SFX recurrentes, secuencias base en 16:9 / 9:16 / 1:1 y pilas de *Adjustment Clips*).
- **Fusion Macros (`.setting`)**: árboles de nodos colapsados en una sola herramienta personalizada mediante el *Macro Editor*, exponiendo únicamente los controles necesarios en el *Inspector* de la página Edit.
- Se guardan en rutas específicas (`.../Fusion/Templates/Edit/Titles/`, `Transitions/`, `Effects/`, `Generators/`) con subcarpetas por paquete o estudio para que aparezcan organizadas en la biblioteca de efectos.

### Apple Motion / Final Cut Pro — Motion Templates
- Apple Motion exporta plantillas en las cuatro categorías base (`Effects`, `Transitions`, `Titles`, `Generators`) dentro de `Movies/Motion Templates/` (o embebidas directamente *"In Library"* para portabilidad entre equipos).
- El diseñador selecciona parámetros específicos (escala, color, desenfoque, *tracking*) y usa **Publish** para exponerlos en el *Inspector* de Final Cut Pro.
- Se diseñan en la máxima resolución esperada (p. ej. 4K) y respetando el espacio de color del proyecto (Rec. 709, HDR) para evitar saltos de brillo o saturación.

### LUTs (`.cube`) en pipelines de color
Los estudios separan estrictamente las LUTs por función para no destruir el rango dinámico:
- **LUTs técnicas (Input / Conversion)**: transforman el espacio logarítmico de cámara (Sony S-Log3, ARRI LogC3, RED Log3G10) a un espacio de trabajo o salida (Rec. 709). Van al inicio de la cadena de señal.
- **LUTs creativas (Look / Grade)**: aplican estilo fílmico o estético (p. ej. emulación Kodak 2383, *Teal & Orange*). Van después del balance de exposición y color, normalmente reguladas en intensidad (50 %–80 % en Lumetri o mediante *Key Output Gain* en DaVinci Resolve).
- **Organización en disco**: `01_Technical_Transforms/` (por fabricante de cámara), `02_Working_Spaces/`, `03_Creative_Film_Emulation/`, `04_Creative_Stylized/`, `05_Utility_Monitors/` (falso color, etc.), prefiriendo mallas `33x33x33` por equilibrio entre precisión y rendimiento.

---

## 3. Tokens de diseño y paletas por rol en lugar de colores fijos

En lugar de quemar códigos hexadecimales fijos dentro de cada plantilla (lo que obliga a rehacer decenas de archivos si cambia una paleta o un tema), los sistemas modernos de *Motion Design* adoptan el enfoque de **Design Tokens** (estandarizado por el W3C Design Tokens Community Group, especificación 2025.10).

### Arquitectura en capas
1. **Tokens primitivos (globales)**: valores crudos sin contexto (`brand-blue-500: #0055FF`, `duration-200: 200ms`).
2. **Tokens semánticos (por rol)**: describen *para qué sirve* el valor, no cómo se ve:
   - `color.motion.bg.canvas` (fondo principal)
   - `color.motion.text.primary` (texto principal)
   - `color.motion.accent.action` (acento o llamado a la acción)
   - `color.feedback.error` / `highlight`
3. **Tokens de componente**: asignaciones específicas por pieza (ej. `lowerThird.bar.fill` apunta a `color.motion.accent.action`).

### Tokens de movimiento (tiempo y curvas)
No solo se tokeniza el color; también el ritmo de la marca:
- **Duraciones (`duration`)**: `quick` (100–200 ms para micro-transiciones), `standard` (250–400 ms), `hero` (600 ms para revelaciones principales).
- **Curvas de aceleración (`cubicBezier`)**: curvas estándar en formato `[x1, y1, x2, y2]` que definen la física de la marca (ej. seca y tecnológica vs. orgánica y fluida).
- **Ventaja operativa**: al cambiar el mapa de tokens (por ejemplo, de tema claro a tema oscuro, o de una serie/cliente a otro), todas las plantillas vinculadas se actualizan de forma consistente sin recolorizar manualmente.

---

## 4. Metadatos y etiquetas para buscar

Las carpetas indican *dónde está* un archivo; los metadatos indican *qué es* y *cuándo sirve*. En estudios que usan DAM/MAM (como Iconik, CatDV, Adobe Bridge o repositorios propios), se aplica un esquema de metadatos en tres niveles y con **vocabulario controlado** (listas cerradas en vez de texto libre para evitar caos):

- **Metadatos técnicos (extraídos automáticamente)**: formato, resolución (1920x1080, 3840x2160), *framerate* (23.976, 29.97, 60 fps), espacio de color (Rec. 709, sRGB, ACEScg), duración, canales de audio, canal alfa (`Has_Alpha`, `Flat_Background`, `Green_Screen`).
- **Metadatos descriptivos (vocabulario controlado)**:
  - *Tipo de activo / clip*: `Template`, `Transition`, `LowerThird`, `SFX`, `Overlay`, `LUT`, `Raw_Footage`.
  - *Mood / estilo de movimiento*: `Minimal`, `Fast-paced`, `Fluid`, `Typographic`, `Glitch`, `HUD/Tech`, `Warm`, `Neon`.
  - *Movimiento / cámara*: `Pan`, `Zoom`, `Static`, `Fast_Whip`.
  - *Compatibilidad*: software y versión (`After Effects`, `Premiere Pro`, `DaVinci Resolve`, `FCP`), plugins requeridos y relación de aspecto (`16:9`, `9:16`, `1:1`).
- **Metadatos administrativos y de derechos**: licencia (`Commercial`, `Internal Only`, `Creative Commons`), estado de aprobación (`WIP`, `Internal Review`, `Approved`, `Archived`) y autor/propietario.

---

## 5. Versionado y kits de marca

### Kits de marca en movimiento (*Motion Brand Kits*)
Un *Motion Brand Kit* extiende el manual de marca estático a la dimensión temporal: incluye logos maestros, tipografías (idealmente sincronizadas vía Adobe Fonts o paquete local para evitar fuentes faltantes), paletas por rol, principios de movimiento, entradas/salidas firma (*signature moves*) y plantillas modulares (intro, tarjeta de dato, *callout*, *lower third*, CTA).

### Distribución y sincronización en equipo
- **Adobe**: distribución mediante **Creative Cloud Libraries** compartidas (al actualizar un `.mogrt` en la biblioteca, se refleja en el equipo) o carpetas locales sincronizadas (*Local Templates Folder*) para entornos offline.
- **DaVinci Resolve**: archivos `.setting` tratados como código en un repositorio maestro en red/NAS o nube, sincronizados a cada estación mediante script.
- **Control de versiones de proyectos NLE**: herramientas como **Postlab (Hedge)** permiten bloquear/versionar proyectos de Premiere y Final Cut Pro en equipo sin sobrescribirse.

### Reglas de versionado
- **Nunca usar sufijos ambiguos** como `_FINAL` o `_FINAL_v2`. Se usa numeración estricta (`v01`, `v02`) y el estado (`WIP`, `Approved`) vive en metadatos.
- **Versionado semántico (SemVer)** para kits y catálogos:
  - `v1.2.0` (menor): agrega una variante nueva compatible hacia atrás (p. ej. un nuevo estilo de tarjeta).
  - `v2.0.0` (mayor): cambio incompatible (p. ej. reemplazo de curvas de animación base o cambio de estructura de parámetros).
- Al archivar proyectos de After Effects, se ejecuta `Collect Files` con rutas relativas para no romper dependencias externas.

---

## 6. Vistas previas y miniaturas

En catálogos con cientos de efectos, transiciones y presets, los menús de solo texto frenan la edición. La industria migró hacia **navegación visual con previsualización al pasar el cursor (*hover previews*)**:
- **Extensiones líderes de mercado** como **Mister Horse (Animation Composer)** y **Motion Bro** (para Premiere Pro y After Effects) organizan sus paquetes en cuadrículas visuales donde pasar el mouse sobre la miniatura reproduce un bucle corto del efecto o transición en tiempo real antes de aplicarlo a la línea de tiempo.
- **Plataformas MAM/revisión** como **Frame.io** e **Iconik** generan *proxies* ligeros, miniaturas y *scrubbing* visual para inspeccionar clips y recursos sin descargar el archivo maestro.
- **Buena práctica en catálogos propios**: cada pieza del catálogo debería tener asociada una miniatura estática y/o un clip corto de vista previa (bucle de 2–4 segundos en baja resolución o GIF/WebM/MP4 ligero) mostrando el efecto sobre un fondo neutro o de ejemplo, junto con su nombre y etiquetas clave.

---

## 7. Cómo se separa «el estilo» (receta) del contenido

La reutilización real ocurre cuando el **contenido** (texto, datos, video crudo, voz) se desacopla por completo de la **receta visual** (tipografía, color, animación, ritmo, composición). Los estudios logran esta separación mediante cuatro mecanismos:

1. **Propiedades esenciales / parámetros publicados**: la receta vive encapsulada en el `.mogrt`, macro `.setting` o plantilla de Motion; el contenido se inyecta desde el *Inspector* o el *Essential Graphics Panel* sin tocar la línea de tiempo interna ni los *keyframes*.
2. **Animación basada en datos (*Data-Driven Animation*)**: After Effects y Premiere Pro permiten vincular archivos externos **JSON (`.json`)**, **CSV (`.csv`)** o **MGJSON (`.mgjson`)** directamente a las composiciones mediante expresiones (p. ej. `footage("data.json").data[...]`). Así, una misma receta de gráfico, tabla o tarjeta puede renderizar cientos de piezas distintas cambiando solo el archivo de datos.
3. **Capas de ajuste y nodos separados (*Adjustment Layers* / *Compound Nodes*)**: los estilos de color (LUTs creativas), grano, viñetas o tratamientos globales se aplican en capas o nodos independientes sobre el material de video, nunca horneados dentro del clip original.
4. **Tokens de diseño desacoplados**: la receta referencia roles (`accent`, `surface`, `duration.quick`) en lugar de valores fijos, permitiendo cambiar el «traje» visual completo del catálogo sin reescribir la lógica de cada animación.

---

## Qué aplicaría a un catálogo de efectos y recetas con piezas por categoría (`sub`, `title`, `trans`, `face`, `cv`, `cta`, `tarj`, `stk`, `sfx`)

Al aterrizar estas prácticas a un catálogo propio organizado por las categorías `sub` (subtítulos), `title` (títulos), `trans` (transiciones), `face` (efectos sobre ti: zoom, vibración, encogimiento), `cv` (ventana de pantalla completa que muestra el documento o la captura real, hoy el recorrido del CV), `cta` (llamados a la acción), `tarj` (tarjetas informativas), `stk` (stickers/overlays) y `sfx` (efectos de sonido), aplicarían los siguientes principios:

1. **Taxonomía con prefijo de categoría e ID estable**:
   - Nombrar cada pieza con el prefijo exacto de su categoría + descriptor corto + versión si aplica (ej. `sub_karaoke_pop`, `title_kinetic_clean`, `trans_whip_blur`, `face_punch_in`, `cv_split_compare`, `cta_pill_bounce`, `tarj_stat_card`, `stk_arrow_hand`, `sfx_whoosh_soft`).
   - Mantener una carpeta o índice único por categoría para evitar mezclar piezas gráficas (`title`, `tarj`, `cta`, `stk`) con efectos de cámara/clip (`face`, `cv`, `trans`), texto sincronizado (`sub`) y audio (`sfx`).
2. **Recetas parametrizadas con barreras claras**:
   - Cada pieza debe declarar qué parámetros acepta (contenido y ajustes seguros) y cuáles son fijos de la receta. Por ejemplo:
     - `sub`: texto/palabras con tiempos, posición vertical segura, límite de caracteres por línea.
     - `title` / `tarj` / `cta`: texto principal, subtítulo opcional, ícono/recurso opcional y duración adaptable (protegiendo entrada y salida como *Responsive Design – Time*).
     - `trans` / `face` / `cv`: intensidad, dirección o nivel de zoom, y duración acotada.
     - `stk` / `sfx`: punto de entrada, escala/volumen y ganancia normalizada.
3. **Paleta por rol y tokens de ritmo**:
   - Ninguna receta de `sub`, `title`, `cta`, `tarj` o `stk` debería llevar colores hexadecimales fijos; todas deben leer roles semánticos (`bg`, `text_primary`, `accent`, `highlight`, `stroke`) y tokens de duración/curva (`fast`, `standard`, `emphasis`). Así, un mismo catálogo sirve para distintos estilos o marcas cambiando solo el perfil de tokens.
4. **Ficha de metadatos con vocabulario controlado**:
   - Asociar a cada pieza un registro estructurado (JSON/YAML) con: `categoria` (`sub|title|trans|face|cv|cta|tarj|stk|sfx`), `duracion_min/max`, `tipo_clip_compatible` (talking head, b-roll, pantalla, corte entre clips), `mood` (energético, sobrio, didáctico, humor), `aspect_ratio` (`9:16`, `16:9`, `1:1`), `requiere_alfa` y `estado` (`activo`, `borrador`, `deprecado`).
5. **Separación estricta entre receta (estilo) y contenido**:
   - Guardar las recetas (código/plantilla de animación y diseño) separadas de los datos del video (guion, tiempos de subtítulos, textos de tarjetas, rutas de clips). Esto permite aplicar o cambiar una receta completa sobre un mismo guion sin reeditar el contenido.
6. **Versionado semántico del catálogo y de kits**:
   - Versionar el catálogo y los kits de estilo (`v1.0.0`, `v1.1.0`) para que videos antiguos sigan siendo reproducibles y las mejoras nuevas no rompan recetas en producción.
7. **Vistas previas obligatorias por pieza**:
   - Generar para cada pieza del catálogo una miniatura y un clip corto de previsualización (2–4 s en bucle o muestra de audio en el caso de `sfx`) sobre un fondo de prueba estándar, de modo que elegir entre `trans`, `title`, `tarj` o `stk` sea visual e inmediato.

---

> **Nota de revisión (Claude):** el archivo lo escribió Antigravity y solo se revisó su texto. Las fuentes no se abrieron una por una: las de Adobe, Apple y W3C son documentación oficial, pero Frame.io, Mister Horse, Motion Bro, Playbook y Claravine son páginas de inicio que no prueban lo afirmado. En la sección final, `face` y `cv` se corrigieron para que coincidan con las categorías del Estudio.

## Qué no se pudo verificar

- **Repositorios internos y propietarios de estudios**: la mayoría de estudios de postproducción y agencias no publican sus repositorios internos, scripts de sincronización ni esquemas exactos de metadatos; esta investigación se basa en documentación oficial de fabricantes, estándares abiertos y guías públicas de la industria.
- **Pruebas en vivo en software NLE**: no se abrió ni ejecutó Adobe After Effects, Premiere Pro, DaVinci Resolve ni Final Cut Pro para comprobar rutas de sistema en versiones específicas de macOS/Windows ni comportamientos de renderizado en tiempo real.
- **Redirecciones exactas de artículos secundarios**: las consultas web devolvieron resúmenes fundamentados con enlaces de redirección; para mayor estabilidad y trazabilidad, en la lista de fuentes se incluyen los dominios y documentación oficial correspondiente a cada tema.

---

## Fuentes

1. **Adobe — Motion Graphics Templates (MOGRTs), Essential Graphics y Data-Driven Animation**:
   - https://helpx.adobe.com/after-effects/using/creating-motion-graphics-templates.html
   - https://helpx.adobe.com/premiere-pro/using/essential-graphics-panel.html
   - https://helpx.adobe.com/after-effects/using/data-driven-animations.html
2. **Apple — Motion Templates para Final Cut Pro (categorías y publicación de parámetros)**:
   - https://support.apple.com/guide/motion/welcome/mac
   - https://support.apple.com/guide/motion/create-final-cut-pro-templates-motn141bc0a5/mac
3. **Blackmagic Design — DaVinci Resolve (Power Bins y Fusion Macros)**:
   - https://www.blackmagicdesign.com/products/davinciresolve
   - https://vfxstudy.com/tutorials/fusion-macros/
4. **W3C Design Tokens Community Group — Especificación de Design Tokens (colores por rol, duración y curvas)**:
   - https://www.designtokens.org/
   - https://www.w3.org/community/design-tokens/
5. **Flujos de colaboración, MAM/DAM y bibliotecas visuales con vistas previas**:
   - Frame.io (flujos de MOGRT, CC Libraries y revisión): https://frame.io/
   - Mister Horse (Animation Composer — navegador visual y *hover previews*): https://misterhorse.com/
   - Motion Bro (extensiones y catálogos visuales): https://motionbro.com/
   - Playbook / gestión de activos creativos y taxonomía: https://www.playbook.com/
   - Claravine / vocabulario controlado y metadatos: https://www.claravine.com/
