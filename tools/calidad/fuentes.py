#!/usr/bin/env python3
"""Busca qué fuente instalada se parece más a un texto de un video de referencia.
Dibuja el mismo texto con cada fuente, lo ajusta a la caja medida en el reel y compara la forma de las letras
(IoU de las máscaras, penalizando que la proporción ancho/alto sea distinta).
Uso: python3 tools/calidad/fuentes.py <video> <tiempo> <texto> <x0,y0,x1,y1> <color:azul|oscuro|naranja|claro> [--top 6]
  La caja es la del texto en el cuadro del video, en píxeles del video. Solo compara fuentes de ESTE equipo:
  sirve para elegir la libre más cercana, no para saber qué fuente usó el creador."""
import glob, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
COLOR = {  # máscaras de tinta por color
    "azul": lambda f: (f[..., 2] > 190) & (f[..., 0] < 70) & (f[..., 1] < 90),
    "oscuro": lambda f: f.sum(2) < 150,
    "naranja": lambda f: (f[..., 0] > 220) & (f[..., 1] > 80) & (f[..., 1] < 150) & (f[..., 2] < 60),
    "claro": lambda f: f.sum(2) > 640,
    "celeste": lambda f: (f[..., 2] > 200) & (f[..., 0] < 150) & (f[..., 1] > 140) & (f[..., 1] < 205) & (f[..., 2] - f[..., 0] > 70),
    "carbon": lambda f: f.sum(2) < 200,
    "luminoso": lambda f: f.sum(2) >= 150,   # todo lo que NO es el marco negro: mide el tamaño de la ventana de video
}


def cuadro(video, t):
    info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", video], capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(info[0]), int(info[1])
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", video, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3).astype(int)


def recorte(m):
    ys, xs = np.nonzero(m)
    return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def candidatas():
    rutas = set(glob.glob("/System/Library/Fonts/**/*.[to]t[fc]", recursive=True) + glob.glob("/Library/Fonts/**/*.[to]t[fc]", recursive=True)
                + glob.glob(os.path.expanduser("~/Library/Fonts/**/*.[to]t[fc]"), recursive=True) + glob.glob(f"{ROOT}/assets/fonts/*.ttf")
                + glob.glob("/Applications/*/Contents/Resources/**/*.[to]t[fc]", recursive=True))
    out = []
    for r in sorted(rutas):
        for i in range(0, 12):
            try:
                f = ImageFont.truetype(r, 200, index=i)
            except Exception:
                break
            nombre = " ".join(f.getname()).strip()
            out.append((nombre, r, i, None))
            if "Variable" in r or "Inter" in os.path.basename(r):  # fuentes variables: probar tres grosores
                try:
                    ejes = f.get_variation_axes()
                    for peso in (600, 800, 900):
                        out.append((f"{nombre} w{peso}", r, i, peso))
                except Exception:
                    pass
    return out


def tinta(texto, ruta, indice, peso):
    f = ImageFont.truetype(ruta, 200, index=indice)
    if peso:
        try:
            ejes = f.get_variation_axes()
            f.set_variation_by_axes([peso if (a.get("name") in (b"Weight", "Weight", b"wght", "wght")) else a.get("default", 0) for a in ejes])
        except Exception:
            pass
    caja = f.getbbox(texto)
    if caja[2] - caja[0] < 5:
        return None
    im = Image.new("L", (caja[2] + 40, caja[3] + 40), 0)
    ImageDraw.Draw(im).text((20, 20), texto, font=f, fill=255)
    m = np.array(im) > 128
    return recorte(m) if m.any() else None


def puntaje(ref, cand):
    h, w = ref.shape
    c = np.array(Image.fromarray((cand * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)) > 128
    iou = (ref & c).sum() / max(1, (ref | c).sum())
    ar_r, ar_c = w / h, cand.shape[1] / cand.shape[0]
    return iou * min(ar_r / ar_c, ar_c / ar_r)


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    top = int(sys.argv[sys.argv.index("--top") + 1]) if "--top" in sys.argv else 6
    video, t, texto, caja, color = a[0], float(a[1]), a[2], [int(v) for v in a[3].split(",")], a[4]
    f = cuadro(video, t)
    m = COLOR[color](f)
    sub = np.zeros_like(m)
    sub[caja[1]:caja[3], caja[0]:caja[2]] = m[caja[1]:caja[3], caja[0]:caja[2]]
    if not sub.any():
        sys.exit("No encontré tinta de ese color en esa caja.")
    ref = recorte(sub)
    res = []
    for nombre, r, i, p in candidatas():
        try:
            c = tinta(texto, r, i, p)
        except Exception:
            continue
        if c is not None:
            res.append((puntaje(ref, c), nombre, os.path.basename(r)))
    res.sort(reverse=True)
    print(f"Texto '{texto}' en {os.path.basename(video)} a {t}s: caja {ref.shape[1]}x{ref.shape[0]} px, proporción {ref.shape[1] / ref.shape[0]:.2f}; {len(res)} fuentes probadas")
    for s, n, r in res[:top]:
        print(f"  {s:.3f}  {n}  ({r})")
    # "Libre" = fuente que podemos empaquetar con el video: las de assets/fonts y las de aplicaciones de código abierto (no las del sistema de Apple)
    libres = [x for x in res if x[2].startswith(("Inter", "Archivo", "Instrument", "Yellowtail", "JetBrains", "Liberation", "Carlito", "Caladea", "Noto", "DejaVu", "Source", "Open", "Gelasio"))]
    for s, n, r in libres[:3]:
        print(f"  [libre] {s:.3f}  {n}  ({r})  puesto {res.index((s, n, r)) + 1}")


if __name__ == "__main__":
    main()
