# Style reference (pikacodes-style reel)

Big white bold hook text with a small doodle or sticker; fast cuts to b-roll; vertical split screen (screen capture top, real shot below); two-font text (white bold sans plus pale-yellow serif italic); glassmorphism card with app logos; code overlay tinted purple over the face; black-background inserts with a small rounded clip in the center. Brand colors: black, white, red #E11D2E.

# Estilos de mayor impacto

Seleccionados de una lista de 20 estilos para video corto hablando a cámara, según el contenido de Juan Pablo (tecnología e IA, él en cámara, paleta negro, blanco y rojo). Ninguno rompe no-negociables.md.

1. Text Behind Subject: título grande detrás de él. Máximo impacto visual en el hook; requiere recortar a la persona del fondo.
2. 3D Kinetic Type: la palabra clave en tipografía 3D animada. Buena para cifras y frases de gancho.
3. B&W Punch-In: blanco y negro con zooms secos en frases clave. Va con la marca y es barato de hacer.
4. Dark Confessional: fondo oscuro, plano cerrado, tono íntimo. Para momentos personales (ver flujo-edicion.md, ritmo).
5. Editorial Type: tipografía de revista con la palabra clave resaltada. Para explicaciones técnicas.

Los otros 15 estilos quedan descartados por ahora.

# Lenguaje de movimiento (de su portafolio)

Todo movimiento es suave, sin saltos bruscos. Valores tomados del código del portafolio, para traducir a video:
- Curva principal: ease in-out suave, cubic-bezier(0.44, 0, 0.56, 1). Es la curva por defecto de transiciones y entradas.
- Duraciones: entradas y cambios de 0.3 a 0.6 s; elementos grandes o de dibujo hasta 1.4 s con ease in-out.
- Entradas: aparición con fade y un desplazamiento corto (unos 48 px) en vez de cortes secos.
- Varios elementos: entran en cascada con un desfase pequeño (0.06 a 0.08 s entre cada uno).
- Interacciones: rebote muy contenido tipo resorte (stiffness 400, damping 30); nada elástico ni exagerado.
- Hover y estados: 200 a 300 ms.

En video: las transiciones de texto, tarjetas y B-roll usan esa curva y esos tiempos. Cortes secos solo cuando el ritmo lo pide (ver flujo-edicion.md).

# Referentes

De cada referente se anotan solo los rasgos que Juan Pablo quiere y se unifican en reglas propias.

## allenvert (portadas, captions y tomas)
Lo que le gusta a Juan Pablo: la personalidad de las portadas, los captions con contraste de color y el flujo de las tomas.

Portadas:
- Texto gancho grande en la mitad superior, él en la mitad inferior, en su entorno de trabajo.
- Dos tipografías: sans blanca gruesa para la frase y, en las palabras clave, otra tipografía de personalidad (cursiva o display) en un color de contraste (amarillo). Ese contraste de tipo y color es lo que da la identidad.
- Para su marca: la palabra clave en rojo #E11D2E (por confirmar si prefiere otro color).

Captions dentro del video:
- Una palabra a la vez, grandes, en blanco, centradas en pantalla. Cambian con cada palabra, siguiendo la voz.

Tomas: ver tomas.md.

## heigijeong (subtítulos de mayor impacto)
El reel es una lección de captions con diseño (es un anuncio de una app; se toma la técnica, no el producto).

Sistema de dos capas:
- Capa base: subtítulo pequeño y discreto, sans clara, centrado en la parte baja, una frase corta a la vez. Acompaña sin competir con la cara.
- Capa de impacto: una frase o palabra grande en serif cursiva, centrada, aparece como acento. Lo que se lee en el video es "la mayoría de los captions son silenciosos, hazlos ruidosos"; la lectura que se hace aquí es usar una de estas frases grandes cada pocos segundos (cada unos 5 s) para marcar las ideas clave.

Tipografía: serif editoriales como EB Garamond, Instrument Serif y Playfair Display, frente a captions genéricos. La diferencia entre "se ve amateur" y "se ve intencional" está en elegir bien la fuente y repetirla siempre.

Ajustes de texto: centrado; tamaño alrededor del 70% del máximo; interlineado apretado (~1.1); espaciado entre letras ligeramente negativo; reutilizar siempre los mismos ajustes.

Otros recursos: título de apertura en dos líneas con mezcla de sans pequeña y serif cursiva grande; tarjetas de texto sobre fondo degradado con ejemplos "esto se ve amateur / esto se ve intencional".

Para Juan Pablo (por confirmar): combinar con el contraste de color de allenvert (palabra clave en rojo #E11D2E) y tomar las serif de arriba para las frases de impacto.
