# Plan: rehacer el apartado de referencias

Estado: hecha la galería con la extracción de piezas (un archivo por reel en `tools/estudio/efectos/`). Faltan construir piezas, comparar, aprobar y archivar las recetas. Se borra cuando esté terminado.

## 1. Qué cambia

| | Hoy | Después |
|---|---|---|
| Unidad | Receta de un reel entero | Un efecto, de un momento concreto |
| Cómo se copia | Se elige la pieza más parecida | Se construye la pieza o queda "no se puede" |
| Cuándo entra al catálogo | Sin comparar | Comparada, probada en tus tomas y aprobada |

Fuera de alcance: cortes, subtítulos, render, "Mis recetas" y tus videos.

## 2. Estructura de archivos

```
referencias/<reel>.mp4                  video original (local, fuera de git)
referencias/<reel>/efectos/<id>/        clip del momento, cuadros, comparaciones (local)
tools/estudio/efectos/<id>.json         ficha (en git)
tools/estudio/efectos/<id>.js           dibujo de la pieza (en git)
tools/estudio/referencias.js            pestaña Referencias (reemplaza ideas.js)
tools/efectos.py                        crear, medir, comparar, validar (parte de fichas.py)
tools/estudio/recetas/archivo/          las 6 recetas actuales, sin borrar
```

## 3. La ficha

```json
{
  "id": "recorte-sobre-color",
  "nombre": "Persona recortada sobre color",
  "fuente": {"reel": "ref-F2NiNx3RZ", "desde": 0.0, "hasta": 0.0},
  "categoria": "face",
  "que_pones": ["tu toma"],
  "medidas": {"duracion": 0, "posicion": [], "escala": [], "curva": "", "colores": []},
  "necesita": "fondo y encuadre que pide el efecto",
  "estado": "pendiente",
  "motivo": null
}
```

Estados: `pendiente`, `construccion`, `revision`, `aprobada`, `no_se_puede` (con `motivo`).

Una pieza aparece en el catálogo solo si está `aprobada`.

## 4. Condiciones para aprobar

1. Comparación lado a lado en los mismos instantes.
2. Números: diferencia de tiempos, posición y tamaño. Las tolerancias se fijan con el piloto.
3. Funciona en dos tomas distintas tuyas.
4. Límites escritos en `necesita`.
5. Imagen de referencia guardada, para que la suite avise si la pieza se daña.
6. Tu visto bueno.

## 5. Etapas

Cada etapa es un commit y no empieza la siguiente sin cumplir la anterior.

| # | Trabajo | Listo cuando |
|---|---|---|
| 0 | Commit de lo pendiente y rama nueva | La rama nueva parte limpia |
| 1 | Piloto a mano: persona recortada sobre color | Apruebas la comparación en dos tomas |
| 2 | Formato de ficha y `efectos.py` | La ficha del piloto pasa la validación |
| 3 | Carga de piezas desde `estudio/efectos/` | El piloto se hornea y sale en un video de prueba |
| 4 | Pestaña Referencias: subir y marcar el momento | Marcas un tramo y queda la ficha |
| 5 | Comparador y aprobación | Apruebas en el Estudio y aparece en el catálogo |
| 6 | Archivar recetas viejas y actualizar documentos | `python3 tools/calidad/suite.py` dice TODO EN ORDEN |

Si el piloto de la etapa 1 no queda fiel, se revisa el método antes de tocar el Estudio.

## 6. Qué se toca del código actual

- `panel.js` y `escena.js`: hoy leen `recetas.json` para la pestaña Recetas.
- `tools/validar.py`, `calidad/prueba_receta.py`, `calidad/adaptacion_receta.mjs`: comprueban recetas; hay que ajustarlos en la etapa 6.
- `server.py`: las rutas de ideas pasan a ser las de fichas.
- `tools/huella.mjs`: debe incluir `estudio/efectos/`. Agregar una pieza obliga a volver a hornear.
- `tools/estudio/README.md`, `knowledge/biblioteca-estilos.md`: describen el flujo de referentes.

Por confirmar en la etapa 3: cómo cargan el Estudio y el horneado un archivo por pieza.
