#!/usr/bin/env python3
"""Arma la hoja de miniaturas numeradas de las variantes que dibujó variantes.mjs, para elegir de un vistazo.
Uso: python3 tools/laboratorio/hoja.py <pieza> [--columnas 3]
Deja referencias/laboratorio/<categoría>-<pieza>/hoja.png (local, fuera de git)."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def fuente(n):
    for p in ("/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf"):
        if os.path.exists(p):
            try: return ImageFont.truetype(p, n)
            except Exception: pass
    return ImageFont.load_default()

def main():
    pieza = sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__)
    cols = int(sys.argv[sys.argv.index("--columnas") + 1]) if "--columnas" in sys.argv else 3
    base = next((os.path.join(RAIZ, "referencias/laboratorio", d) for d in (os.listdir(os.path.join(RAIZ, "referencias/laboratorio")) if os.path.isdir(os.path.join(RAIZ, "referencias/laboratorio")) else []) if d.endswith("-" + pieza)), None)
    if not base or not os.path.exists(os.path.join(base, "variantes.json")): sys.exit("Primero corre: node tools/laboratorio/variantes.mjs <puerto> " + pieza)
    V = json.load(open(os.path.join(base, "variantes.json")))["variantes"]
    imgs = [Image.open(os.path.join(base, f"{v['id']:02d}.png")).convert("RGB") for v in V]
    w, h = imgs[0].size; ft, fn = fuente(26), fuente(15); pad, cab = 14, 56
    filas = (len(V) + cols - 1) // cols
    hoja = Image.new("RGB", (cols * (w + pad) + pad, filas * (h + cab + pad) + pad), (24, 24, 26))
    d = ImageDraw.Draw(hoja)
    for k, (v, im) in enumerate(zip(V, imgs)):
        x = pad + (k % cols) * (w + pad); y = pad + (k // cols) * (h + cab + pad)
        d.text((x, y + 4), str(v["id"]), font=ft, fill=(255, 225, 77))
        d.text((x + 44, y + 10), v["nombre"], font=fn, fill=(225, 225, 225))
        hoja.paste(im, (x, y + cab))
    dest = os.path.join(base, "hoja.png"); hoja.save(dest)
    print("Hoja:", dest); print(f"{len(V)} variantes. Para guardar una como tuya: python3 tools/laboratorio/elegir.py {pieza} <número> \"<nombre>\"")

main()
