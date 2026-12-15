#!/usr/bin/env python3
"""Saca la paleta del entorno de grabación y propone colores por rol.

Uso: python3 tools/paleta.py salida.json clip1.mp4 [clip2.mp4 ...]
Toma 3 cuadros por clip, agrupa los colores dominantes y asigna roles:
texto oscuro, tarjeta crema, acento cálido, acento profundo y palabra clave.
El rojo de marca (#E11D2E) se mantiene fijo como firma (ver knowledge/gusto-visual.md).
"""
import colorsys, json, subprocess, sys, tempfile, os
from PIL import Image

BRAND = {"negro": "#0B0B0B", "blanco": "#FFFFFF", "rojo": "#E11D2E"}

def frames(clip, d):
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", clip]).decode())
    out = []
    for i, f in enumerate((0.2, 0.5, 0.8)):
        p = os.path.join(d, f"{os.path.basename(clip)}_{i}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(dur * f), "-i", clip, "-frames:v", "1", "-vf", "scale=180:320", p], check=True)
        out.append(Image.open(p).convert("RGB"))
    return out

def hx(r, g, b): return "#%02X%02X%02X" % (round(r), round(g), round(b))
def hls(c): return colorsys.rgb_to_hls(*(v / 255 for v in c))
def from_hls(h, l, s): return hx(*(v * 255 for v in colorsys.hls_to_rgb(h, l, s)))
def lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = c
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)
def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

def main(out, clips):
    with tempfile.TemporaryDirectory() as d:
        ims = [im for c in clips for im in frames(c, d)]
    big = Image.new("RGB", (180 * len(ims), 320))
    for i, im in enumerate(ims): big.paste(im, (180 * i, 0))
    q = big.quantize(colors=12, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()
    total = big.width * big.height
    cols = [(n / total, tuple(pal[i * 3:i * 3 + 3])) for n, i in sorted(q.getcolors(), reverse=True)]
    ent = [{"hex": hx(*c), "peso": round(w, 3)} for w, c in cols]
    H = [(w, c, *hls(c)) for w, c in cols]  # (peso, rgb, h, l, s)
    oscuro = min(H, key=lambda x: x[3])[1]
    claros = [x for x in H if x[3] > 0.65] or H
    crema = max(claros, key=lambda x: x[0])[1]
    medios = [x for x in H if 0.35 <= x[3] <= 0.7] or H
    calido = max(medios, key=lambda x: x[4] * (0.5 + x[0]))
    profundos = [x for x in H if 0.18 <= x[3] < 0.4] or H
    profundo = max(profundos, key=lambda x: x[4])
    # palabra clave sobre video: tono del acento cálido, claro y algo saturado (legible sobre la imagen)
    kw = from_hls(calido[2], 0.76, min(0.62, calido[4] + 0.3))
    tema = {
        "marca": BRAND,
        "entorno": ent,
        "roles": {
            "texto_oscuro": hx(*oscuro),
            "tarjeta": hx(*crema),
            "acento_calido": hx(*calido[1]),
            "acento_profundo": hx(*profundo[1]),
            "palabra_clave": kw,
            "subtitulo": "#FFFFFF",
            "firma": BRAND["rojo"],
        },
    }
    r = tema["roles"]
    tema["contraste"] = {
        "texto_oscuro_sobre_tarjeta": round(contrast(rgb(r["texto_oscuro"]), rgb(r["tarjeta"])), 2),
        "palabra_clave_sobre_oscuro": round(contrast(rgb(r["palabra_clave"]), rgb(r["texto_oscuro"])), 2),
    }
    json.dump(tema, open(out, "w"), ensure_ascii=False, indent=2)
    print(json.dumps(tema["roles"], indent=2), tema["contraste"])

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
