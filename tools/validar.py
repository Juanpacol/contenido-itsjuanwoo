#!/usr/bin/env python3
"""Revisa un video antes de renderizar. Corta con error si algo haría un render malo o roto.
  - el horneado (render/bake.json) corresponde a la selección, los datos y el Estudio actuales
  - la duración horneada coincide con la de los clips
  - el render no tiene tantas piezas como para colgarse (3176 colgó; ~250 funciona)
  - cada archivo que usa el render existe (videos, sonidos, imágenes)
  - los clips del render son la versión cortada actual
  - avisos (no cortan): piezas de recetas que no existen en el catálogo del Estudio
Uso: python3 tools/validar.py <slug>"""
import json, os, re, subprocess, sys
from receta_esquema import errores_receta

slug = sys.argv[1]
B = f"videos/{slug}"
R = f"{B}/render"
errores, avisos = [], []
MAX_PIEZAS, AVISO_PIEZAS = 1500, 600

# 1. horneado al día
if not os.path.exists(f"{R}/bake.json"):
    errores.append("No hay horneado (render/bake.json). Corre tools/video.sh o tools/hornear.mjs.")
else:
    bake = json.load(open(f"{R}/bake.json"))
    actual = subprocess.run(["node", "--input-type=module", "-e",
                             "import {huella} from './tools/huella.mjs'; console.log(huella(process.cwd(), process.argv[1]))", slug],
                            capture_output=True, text=True, check=True).stdout.strip()
    if bake.get("huella") != actual:
        errores.append("El horneado está desactualizado: cambió la selección, los datos, las tarjetas o el Estudio después de hornear. Hornea de nuevo.")
    data = json.load(open(f"{B}/estudio-data-cortado.json"))
    if abs(bake["total"] - data["total"]) > 0.05:
        errores.append(f"El horneado dura {bake['total']:.2f} s pero los clips cortados suman {data['total']:.2f} s.")

# 1b. gráficos colocados cuya ancla (clip + palabra) ya no existe
for e in (json.load(open(f"{R}/bake.json")).get("graficos_errores", []) if os.path.exists(f"{R}/bake.json") else []):
    errores.append(f"El gráfico {e['id']} no se puede colocar: {e['error']}.")

# 2. render armado: piezas y archivos
if os.path.exists(f"{R}/index.html"):
    html = open(f"{R}/index.html").read()
    piezas = len(re.findall(r'class="clip[ "]', html))
    if piezas > MAX_PIEZAS:
        errores.append(f"El render tiene {piezas} piezas; con más de {MAX_PIEZAS} el navegador se cuelga (pasó con 3176).")
    elif piezas > AVISO_PIEZAS:
        avisos.append(f"El render tiene {piezas} piezas; puede ir lento (lo normal en cv-v2 son ~250).")
    for src in sorted(set(re.findall(r'\bsrc="([^"]+)"', html))):
        if src.startswith(("http:", "https:", "data:")) or "${" in src:
            continue
        if not os.path.exists(os.path.join(R, src.split("?")[0])):
            errores.append(f"El render usa {src} y no existe en render/.")
else:
    errores.append("No hay render/index.html. Corre tools/armar_render.py.")

# 3. clips del render = versión cortada actual
if os.path.exists(f"{B}/estudio-data-cortado.json"):
    for c in json.load(open(f"{B}/estudio-data-cortado.json"))["clips"]:
        i = c["id"]
        cc, ra = f"{B}/assets/clips-cortados/{i}.mp4", f"{R}/assets/{i}.mp4"
        if os.path.exists(cc) and os.path.exists(ra) and os.path.getsize(cc) != os.path.getsize(ra):
            errores.append(f"El render usa una versión vieja del clip {i}. Corre tools/sincronizar.py {slug}.")

# 4. catálogo del Estudio (tools/estudio/catalogo.json): recetas, sonidos y controles de ajuste
catalogo = json.load(open("tools/estudio/catalogo.json"))
cat = {k: {p["id"] for p in v} for k, v in catalogo["piezas"].items()}
for k, v in catalogo["piezas"].items():
    ids = [p["id"] for p in v]
    for d in {x for x in ids if ids.count(x) > 1}:
        errores.append(f"Catálogo: la pieza {k}:{d} está repetida.")
    for p in v:
        for c in (p.get("ajustes") or {}).get("controles", []):
            if c[0] not in catalogo["valores"]:
                errores.append(f"Catálogo: {k}:{p['id']} tiene un control '{c[0]}' sin valor por defecto en 'valores'.")
        for _, s_ in p.get("sonidos", []):
            if s_ not in catalogo["sonidos"]:
                errores.append(f"Catálogo: {k}:{p['id']} usa el sonido '{s_}', que no está en 'sonidos'.")
for sid in cat.get("sfx", set()):
    if sid not in catalogo["sonidos"]:
        errores.append(f"Catálogo: el sonido {sid} no tiene archivo en 'sonidos'.")
for sid, rel in catalogo["sonidos"].items():
    if not os.path.exists(f"assets/sfx/{rel}"):
        errores.append(f"Catálogo: falta el archivo de sonido {rel} ({sid}).")
# toda pieza visual lleva su imagen de vista previa (tools/estudio/miniaturas/<categoría>-<id>.jpg) o declara por qué no ("sin_miniatura")
EXENTAS = {"sfx", "logos", "pal", "base"}  # sonidos (llevan ▶), logos, paleta y estilo base: no son piezas que se vean solas
for k, v in catalogo["piezas"].items():
    if k in EXENTAS: continue
    for p in v:
        if not os.path.exists(f"tools/estudio/miniaturas/{k}-{p['id']}.jpg") and not p.get("sin_miniatura"):
            avisos.append(f"Catálogo: {k}:{p['id']} no tiene miniatura. Genérala con `node tools/calidad/miniaturas.mjs <puerto> {k}` o agrega \"sin_miniatura\": \"motivo\".")
rec = json.load(open("tools/estudio/recetas/index.json"))
for r in (rec if isinstance(rec, list) else rec.get("recetas", [])):
    for e in errores_receta(r, catalogo):  # formato v2 (tools/receta_esquema.py): un id que no existe en el catálogo sigue siendo aviso; el resto es error
        if "no existe en el catálogo" in e: avisos.append(f"La receta {r.get('id')}: {e}.")
        else: errores.append(f"La receta {r.get('id')}: {e}.")

for a in avisos:
    print("Aviso:", a)
for e in errores:
    print("ERROR:", e)
if errores:
    sys.exit(1)
print("Validación: todo en orden" + (f" ({len(avisos)} avisos)" if avisos else "") + ".")
