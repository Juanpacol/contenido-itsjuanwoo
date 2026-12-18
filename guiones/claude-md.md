# Video 1 de la serie "Claude Code": qué es un CLAUDE.md

Estado: grabado; el guion narrativo refleja las 9 tomas. El técnico es solo un borrador; no se afina hasta que apruebe el narrativo.

Mensaje en una frase: después de verlo, la persona sabe qué es un CLAUDE.md, para qué sirve (instrucciones escritas que Claude lee al empezar cada sesión) y que debe crear el suyo.

Largo: unas 170 palabras, 70 a 80 s (a 130 palabras por minuto).

## Supuestos para que Juan Pablo confirme
Las 3 preguntas del flujo ya vienen respondidas por la idea. Se toman así hasta que él diga lo contrario:
1. Qué debe aprender quien lo vea: qué es un CLAUDE.md y para qué sirve. (supuesto)
2. Por qué lo necesita ahora: porque Claude pierde el contexto y no se acuerda de lo que le dices. (supuesto)
3. Qué debe hacer al final: crear su propio CLAUDE.md. (supuesto)

Otros puntos a confirmar:
- La frase "se van degradando con el paso de la conversación" es de su dictado. Las fuentes no la respaldan con esas palabras (ver Fuentes). Lo que sí está respaldado: cada sesión empieza con una ventana de contexto nueva. Por eso el guion la dice como lo que él observa, sin cifras.
- El bloque 4 ("Ojo, no arregla eso…") es la precisión obligatoria y la agregué yo. Es lo único que no dijo.
- El cierre con `/init` está en las fuentes pero no lo dijo él. Dime si lo quieres o lo quito.

## Gancho
Una sola pregunta que el video responde (3 s): "¿Por qué a Claude se le olvida todo lo que le dices?"
Alternativa verificable en la documentación oficial: "Claude no se olvida de ti. Empieza cada sesión de cero."

## Guion narrativo (versión grabada por Juan Pablo, 9 tomas, unos 118 s)
**1. Gancho (toma 01)**
¿Alguna vez te has puesto a pensar por qué a Claude se le olvida todo lo que le dices?

**2. Presentación de la serie (toma 02)**
Vamos a comenzar esta serie hablando de uno de los temas más básicos e importantes que tenemos que conocer de Claude Code. En este caso son los archivos CLAUDE.md. ¿Qué responden a esta pregunta?

**3. Problema (toma 03)**
Cada vez que abres una sesión nueva de Claude, no sabe ni quién eres ni qué estás haciendo. Y cuando comienzas a preguntarle muchas cosas, el historial se llena y Claude tiende a olvidar cosas que ya le habías preguntado. Eso se llama ventana de contexto.

**4. Siguiente pregunta (toma 04)**
Entonces, ¿cómo le explicas a Claude lo que quieres que haga sin que se lo tengas que decir todos los días?

**5. Qué es (toma 05)**
Esto lo logras con un archivo CLAUDE.md, que es un archivo de texto que haces en tu proyecto y le escribes cómo quieres que actúe.

**6. Cómo funciona (toma 06)**
Claude lee este archivo al comenzar la sesión; no importa que no hayas tenido ninguna conversación anterior. Lo puedes configurar a nivel de proyecto o, si tienes varios proyectos, aplicar la misma convención a todos.

**7. Qué va dentro (toma 07)**
Tres cosas: de qué va el proyecto, qué quieres implementar y qué cosas no debe hacer por ninguna razón. Es un archivo no determinista: en algunos puntos no se va a cumplir al 100 %. Eso lo vemos en otro episodio.

**8. /init (toma 08)**
Si no sabes cómo crearlo, usa /init en tu sesión de Claude Code: resume lo que ya trabajaste y arma un CLAUDE.md condensado con la información necesaria del proyecto.

**9. Cierre con loop (toma 09)**
Crea el tuyo hoy. Si no, mañana Claude vuelve a empezar de cero.

(Texto limpiado del dictado; los nombres mal transcritos «Cloud» y «.indy/.end» se corrigen a Claude y CLAUDE.md. El «Cloud, Cloud» repetido se corta en el Estudio.)

Pendiente por confirmar: si queda la línea "Claude no recuerda. Lee." (se quitó por sonar a eslogan) y si "se le empiezan a perder cosas" suena a él. Los bloques 3, 5 (alcance) y 7 (/init) no los dijo él.

## Guion técnico (BORRADOR, no cerrar hasta aprobar el narrativo)
Colores: diálogo a cámara azul, voz en off amarillo, detalles de plano blanco.

| Bloque | Plano | Pantalla / efecto | Pausa |
|---|---|---|---|
| 1 Gancho | Cámara, primer plano (azul) | Texto grande blanco arriba desde el segundo 0; corte rápido a la conversación larga con Claude | Medio segundo tras la pregunta |
| 2 Problema | Cámara; inserto de la conversación larga haciendo scroll | Subtítulos de 1-2 palabras, "degradando" en rojo #E11D2E | Antes de "Entonces, ¿qué haces?" |
| 3 Qué es | Cámara; luego grabación de pantalla de su CLAUDE.md abierto | Resaltar "a nivel de proyecto" | Antes de "Es un archivo…" |
| 4 Precisión | Cámara, un poco más lento (azul) | Sesión nueva abriéndose y leyendo el archivo (grabación real) | Pausa larga antes de "Ojo" |
| 5 Qué va dentro | Pantalla: secciones reales de su CLAUDE.md (sin datos sensibles) | Zoom suave a cada sección mencionada | Corta entre ejemplos |
| 6 Jerarquía | Pantalla: carpeta del proyecto con el archivo y, si lo muestra, el de usuario `~/.claude/CLAUDE.md` | Resaltar la ruta | - |
| 7 Cierre | Cámara (azul) | Texto "Crea tu CLAUDE.md"; terminal con /init si él lo aprueba | Pausa antes de la última línea |

Cortes cada 1 a 2 s, sin PiP, audio original (no negociables 2, 4, 5).

## Material real a grabar (nada se inventa)
1. Su propio CLAUDE.md abierto, revisado antes de grabar: sin rutas personales, claves, correos, nombres de universidad ni de profesores, ni datos de clientes. Si tiene algo sensible, mostrar solo las secciones limpias.
2. Una sesión NUEVA de Claude Code leyendo el archivo: abrir la terminal en el proyecto, escribir una pregunta cuya respuesta dependa del CLAUDE.md, y que se vea que lo aplica sin que se lo repita. Una sola toma continua, sin cortes.
3. Una conversación larga real donde Claude pierda o ignore algo dicho antes (para el gancho A). Si no le ha pasado, se omite y se usa el gancho B.
4. La documentación oficial en pantalla (solo si elige el gancho B) con el texto de la sesión nueva con contexto nuevo.
5. Si aprueba el cierre: terminal ejecutando `/init` en un proyecto de prueba.
6. Toma a cámara por bloques de 8 a 15 s; si te trabas, repite el bloque desde el inicio (oratoria.md). Ensaya solo el gancho y el cierre.

## Fuentes
Documentación oficial de Claude Code, "How Claude remembers your project" (https://code.claude.com/docs/en/memory), consultada hoy:
- "Each Claude Code session begins with a fresh context window. CLAUDE.md files and auto memory carry knowledge across sessions." Sustenta el bloque 4 y el gancho B.
- "CLAUDE.md files... Claude reads them at the start of every session." Sustenta el bloque 4.
- Los CLAUDE.md son "context, not enforced configuration": Claude los sigue mejor cuanto más concretos y cortos son. Por eso el guion dice "instrucciones" y no "reglas que siempre cumple".
- Alcances: de proyecto (CLAUDE.md en el repo), de usuario (`~/.claude/CLAUDE.md`, para todos tus proyectos) y de organización. Los archivos de varios niveles se suman, no se reemplazan. Sustenta el bloque 6.
- Contenido típico: comandos de build, convenciones, estructura del proyecto. Sustenta el bloque 5.
- `/init` genera un CLAUDE.md inicial analizando el código. Sustenta el cierre.
- Recomendación: menos de 200 líneas por archivo.
No hay fuente que respalde con esas palabras "las ventanas de contexto se degradan con la conversación"; es su observación. Ver supuestos.

## Cómo suena a ti
1. Conservé tus giros: la pregunta de apertura ("¿Alguna vez te has puesto a pensar por qué…?"), "mucho más", "ahora te preguntarás qué es", "pues", "por ejemplo", "ese tipo de cosas", "a nivel de proyecto" y "de esa manera sabrá cómo tiene que actuar".
2. Cambié: "cloud" por Claude, "cloud.env" por CLAUDE.md, partí tus frases largas en dos y quité la parte en inglés que salió mal transcrita y el "y ya sea y".
3. Agregué lo que no dijiste: el bloque 4 de precisión ("Ojo, no arregla la degradación…") y el cierre con CTA. Corrígelos con tus palabras o dicta esos dos para ajustarlos.
