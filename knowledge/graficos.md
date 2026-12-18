# Biblioteca de gráficos reutilizables

`assets/graficos/` centraliza mascotas, íconos, capturas y diagramas reutilizables para los videos del canal, junto con su catálogo en `assets/graficos/index.json`.

## Cómo agregar un gráfico

Usa `tools/ingestar_grafico.py` (requiere Python 3 y Pillow; solo acepta `.png`, `.jpg`, `.jpeg` o `.webp`):

```bash
python3 -I tools/ingestar_grafico.py ruta/imagen.png \
  --id mascota-mago \
  --tipo mascota \
  --pixel \
  --quitar-fondo \
  --etiquetas mascota,claude-code,mago \
  --fuente "imagen aportada por Juan Pablo" \
  --licencia "por confirmar"
```

Qué hace el script:
- Guarda el archivo como `assets/graficos/<id>.png`.
- Con `--quitar-fondo`, vuelve transparente el color de las esquinas mediante flood fill desde los bordes (sin tocar colores iguales en el interior) y recorta el borde transparente.
- Con `--pixel`, genera además `<id>-x4.png` escalado 4x con `NEAREST` (sin suavizado).
- Genera una miniatura `<id>-mini.png` de 128 px de ancho.
- Registra o actualiza la entrada en `assets/graficos/index.json`.
- No sobreescribe gráficos existentes salvo que se pase `--reemplazar`.

Los íconos vectoriales (`.svg`) se guardan directamente en `assets/graficos/` y se registran manualmente en `assets/graficos/index.json`.

## Campos de `assets/graficos/index.json`

Cada entrada del catálogo es un objeto con:
- `id`: identificador único en kebab-case (minúsculas, números y guiones).
- `archivo`: nombre del archivo dentro de `assets/graficos/`.
- `tipo`: `mascota`, `icono`, `captura` o `diagrama`.
- `etiquetas`: lista de palabras clave para buscar el gráfico.
- `transparente`: booleano que indica si tiene canal transparente.
- `pixel`: booleano que indica si es pixel art (con versión `-x4.png`).
- `vector`: booleano opcional (`true` en archivos `.svg`).
- `fuente`: origen del gráfico.
- `licencia`: licencia o estado de derechos.
- `ancho` y `alto`: dimensiones en píxeles (o del `viewBox` en SVG).

## Reglas editoriales

- **Fuente y licencia obligatorias:** todo gráfico registrado debe declarar su `fuente` y su `licencia` antes de usarse en producción.
- **Creativos pero veraces (no negociable #1 reformulado):** los gráficos explicativos pueden ser creativos para ilustrar ideas, siempre que representen con veracidad lo que se explica y no induzcan a error.
- **Nada de picture-in-picture:** no superpongas recuadros flotantes tipo PiP sobre la toma principal.
