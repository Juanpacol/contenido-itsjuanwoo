# Estilo visual de la interfaz del Estudio (borrador de dirección, 2026-12-22)

Sale de dos fuentes: el portafolio de Juan Pablo (repo `Juanpacol/mi-portfolio`, Next.js + framer-motion + Tailwind, leído como código; REA no aporta nada útil aquí porque está hecho para ingeniería inversa de apps, no para estilos) y el reel de un editor de referencia (`knowledge/ui-referencia-estudio.md`, análisis de Antigravity). La dirección ya está aplicada en `tools/estudio/tema.css` (solo tema oscuro).

## 1. Lo que usa el portafolio (con su origen)

| Rasgo | Valor | Origen |
|---|---|---|
| Curva única | `cubic-bezier(0.44, 0, 0.56, 1)` en entradas, hover y paneles | `Dock.tsx`, `FadeIn.tsx`, `Services.tsx`, `About.tsx` |
| Entrada al aparecer | opacidad 0,001→1 y subida 16 px (texto) o 48 px (tarjetas), 0,5 s, solo una vez, margen −60 px | `FadeIn.tsx` |
| Hero | opacidad 0→1 y subida 20 px, 0,6 s `easeOut`; el saludo con una mano que se mueve [0, 20, −10, 20, 0]° en 1,4 s con retraso de 0,6 s | `Hero.tsx` |
| Barra flotante (dock) | `fixed bottom-6`, `rounded-[28px]`, `bg-white/80`, `backdrop-blur-xl`, borde `neutral-200`, `shadow-xl`; se oculta al final de la página bajando 100 px en 0,4 s | `Dock.tsx` |
| Indicador activo | punto de 3 px que se desliza entre botones con `layoutId` y resorte (rigidez 400, amortiguación 30) | `Dock.tsx` |
| Etiqueta flotante | aparece con opacidad y 4 px, 0,2 s | `Dock.tsx` |
| Botones | píldora (`rounded-full`), azul `blue-600` o gris claro; hover = bajar opacidad a 85–90 % o cambiar el fondo, 200 ms | `Hero.tsx`, `Projects.tsx` |
| Tarjetas y ventanas | `rounded-2xl` o `3xl`, fondo blanco, `shadow-sm`/`shadow-lg`, anillo `ring-1 ring-black/5` en vez de borde | `About.tsx`, `Projects.tsx`, `CaseStudy.tsx` |
| Ventana tipo macOS | tres puntos rojo, amarillo y verde (`/80`) y nombre de archivo en mono | `About.tsx` (`CodeWindow`) |
| Acordeón | altura 0→auto con opacidad, 0,3 s, misma curva | `Services.tsx` |
| Cambio de contenido | sale subiendo 12–24 px y entra desde abajo, 0,3 s | `About.tsx` |
| Degradados | `from-violet-500 to-indigo-600`, `sky→blue`, `emerald→teal`, `red→rose` (`bg-gradient-to-br`) | `data/content.ts` |
| Títulos | `tracking-tight`, peso 600; etiqueta superior en mayúsculas pequeñas con `tracking-widest` | `SectionHeading.tsx` |
| Fuente | Inter | `app/globals.css` |
| Fondo | blanco `#fff` y texto `#0a0a0a`: el portafolio es CLARO | `globals.css` |

## 2. Lo que aporta la referencia del editor
Fases en la cabecera (Edit · Cover · Export), línea de tiempo multipista a todo el ancho con una pista de color por tipo, paneles que se separan por tono y no por borde, un solo botón de acción con degradado, progreso en pasos legibles, y el cambio oscuro/claro para separar «mirar» de «decidir». Detalle en `ui-referencia-estudio.md` (rama de Antigravity).

## 3. Dirección propuesta para el Estudio
Mezcla el lenguaje de movimiento y los materiales del portafolio con los acentos de color de la referencia, sobre la base de marca (negro, blanco, rojo `#E11D2E`):
- **Base oscura con vidrio, no negro plano:** superficies por elevación y paneles con `backdrop-filter: blur(20px)` y fondo translúcido sobre un degradado de fondo muy suave.
- **Acentos pastel por función (no decorativos):** lila `#D8C8FF` (subtítulos y elemento activo), celeste `#7EC8F2` (pantallas y recursos), lima `#D9F25C` (acción de guardar y estados completados), coral `#FF9E8A` (avisos). Colores estimados de la referencia: se afinan sobre pantalla. El rojo de marca queda para renderizar y para el elemento de marca.
- **Degradado de marca reservado:** celeste → lavanda → coral solo en el botón principal y en el borde de lo que se está generando.
- **Materiales:** radios 12/16/28 px, anillo de 1 px a 7 % en vez de bordes, sombras suaves en capas, píldoras para pestañas y botones.
- **Movimiento:** todo con `cubic-bezier(0.44, 0, 0.56, 1)`; entradas 200–500 ms con subida corta; indicador activo con resorte (400/30); paneles que cambian con salida hacia arriba y entrada desde abajo; acordeones animando altura.
- **Respeto a quien lo mira:** `prefers-reduced-motion` apaga los movimientos; el contraste del texto sobre vidrio se comprueba (mínimo 4,5:1).

## 4. Cómo meterlo en el Estudio sin romperlo
1. Una sola hoja de variables (`tools/estudio/tema.css`) con los colores, radios, sombras, curvas y duraciones de arriba, y clases de utilidad (`.vidrio`, `.pastilla`, `.tarjeta`, `.entra`). Los estilos escritos dentro de `panel.js`, `cortes.js` y `linea.js` pasan a usarlas poco a poco.
2. Enlazarla desde `estudio.html` es UN cambio que invalida la huella del horneado (el README del Estudio lo explica): se hace en un solo paso, junto con lo demás que toque ese archivo.
3. Cada paso con la suite en verde y una captura antes y después del Estudio (hoy no hay captura del estado actual).
4. Sin tocar el cuadro de 324×576 donde se ve el video: el rediseño es del marco, no del contenido.

## 5. Decisiones pendientes de Juan Pablo
Posición de la línea de tiempo (abajo a todo el ancho o como hoy), agrupar las 9 pestañas en 3 fases, textos de ayuda detrás de un `?`, y si el tema es solo oscuro con acentos pastel o también ofrece una variante clara como el portafolio (hoy se propone oscuro por las sesiones largas de edición).
