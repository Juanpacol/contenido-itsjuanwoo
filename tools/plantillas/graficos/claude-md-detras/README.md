# Gráfico «qué es un CLAUDE.md», versión detrás de la persona

Clip con transparencia (1080×1920, 30 fps, 4.2 s) para poner detrás de ti: la persona queda delante, recortada con `npx hyperframes remove-background`.
Zona usada: y 225 a 591 de 1920 (la cabeza sube a y≈640 en la toma de prueba: el gráfico no debe cruzarse con la silueta).
Tipografía: Inter 800, mayúsculas, espaciado .14em, 44 px, en pastilla oscura (estilo de la serie; no cambiarla).
Render con alfa: `npx hyperframes render --format webm -o grafico-alfa.webm`
Composición (de abajo hacia arriba): toma completa, este webm (entra cuando dices el término) y la persona recortada. En ffmpeg decodifica los webm con `-c:v libvpx-vp9` para conservar el alfa.
Gráfico explicativo creativo, sin cifras (no negociable #1 reformulado).
