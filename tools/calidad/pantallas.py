#!/usr/bin/env python3
"""Detecta en un reel las pantallas de color con texto y mide fondo, color de texto, ancho y alto de linea.

Uso: python3 tools/calidad/pantallas.py referencias/<reel>.mp4 [--analisis referencias/<reel>/analisis.json]

Por cada tramo toma un cuadro asentado, busca el color de fondo dominante (cuantizado). Si cubre >=55 % del cuadro
es una "pantalla de color": mide el color del texto (dominante entre los pixeles distintos del fondo),
la caja del texto (fraccion del ancho/alto) y las lineas. Lo que no es pantalla de color (cara, collage) se marca aparte.
Escribe referencias/<reel>/pantallas.json. Mide; no decide el nombre del estilo.
"""
import json, subprocess, sys, pathlib, argparse
import numpy as np

def cuadro(v, t, w=480, h=360):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(v), "-frames:v", "1",
                        "-vf", "scale=%d:%d" % (w, h), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8)
    return a.reshape(h, w, 3) if a.size == w * h * 3 else None

def hexa(c): return "#%02x%02x%02x" % tuple(int(x) for x in c)

def medir(img):
    h, w, _ = img.shape
    q = (img // 16).reshape(-1, 3)
    clave = q[:, 0].astype(int) * 256 + q[:, 1] * 16 + q[:, 2]
    vals, cnt = np.unique(clave, return_counts=True)
    k = vals[cnt.argmax()]
    frac = float(cnt.max()) / clave.size
    if frac < 0.55:
        return {"tipo": "no-es-pantalla-de-color", "fondo_frac": round(frac, 2)}
    bg_mask = clave.reshape(h, w) == k
    bg = img[bg_mask].mean(0)
    dif = np.abs(img.astype(int) - bg).sum(2)
    txt = dif > 90
    # ignora bordes de 4 % (marcas de agua/interfaz)
    mx, my = int(w * .04), int(h * .04)
    txt[:my] = False; txt[-my:] = False; txt[:, :mx] = False; txt[:, -mx:] = False
    if txt.sum() < 40:
        return {"tipo": "pantalla-de-color-sin-texto", "fondo": hexa(bg), "fondo_frac": round(frac, 2)}
    ys, xs = np.where(txt)
    # color del texto: pixeles del texto lejos del borde (el mas lejano al fondo y frecuente)
    tp = img[txt]
    tq = (tp // 16)
    tk = tq[:, 0].astype(int) * 256 + tq[:, 1] * 16 + tq[:, 2]
    tv, tc = np.unique(tk, return_counts=True)
    tcol = tp[tk == tv[tc.argmax()]].mean(0)
    filas = txt.sum(1) > 2
    lineas, ini = [], None
    for y, f in enumerate(filas):
        if f and ini is None: ini = y
        if (not f) and ini is not None:
            if y - ini > 3: lineas.append((ini, y))
            ini = None
    if len(lineas) >= 9:  # muchas "lineas" = interfaz de editor o foto, no una pantalla de texto (revisado a ojo en samjohncreates)
        return {"tipo": "no-es-pantalla-de-color", "motivo": "interfaz o foto", "fondo_frac": round(frac, 2)}
    return {"tipo": "pantalla-de-color", "fondo": hexa(bg), "texto": hexa(tcol), "fondo_frac": round(frac, 2),
            "caja_ancho_frac": round((xs.max() - xs.min()) / w, 3), "caja_alto_frac": round((ys.max() - ys.min()) / h, 3),
            "x_centro": round(float(xs.min() + xs.max()) / 2 / w, 3), "y_centro": round(float(ys.min() + ys.max()) / 2 / h, 3),
            "lineas": [{"alto_frac": round((b - a) / h, 3)} for a, b in lineas]}

def medir_tramos(v, tramos):
    res = []
    for t in tramos:
        img = cuadro(v, t["medido_en"])
        if img is None: continue
        res.append({"n": t["n"], "inicio": t["inicio"], "dur": t["dur"], **medir(img)})
    return res

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--analisis")
    a = ap.parse_args()
    v = pathlib.Path(a.video)
    ana = pathlib.Path(a.analisis) if a.analisis else v.with_suffix("") / "analisis.json"
    if not ana.exists(): sys.exit("falta %s: corre analizar_reel.py primero" % ana)
    res = medir_tramos(v, json.load(open(ana))["tramos"])
    (ana.parent / "pantallas.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    for r in res:
        if r["tipo"] == "pantalla-de-color":
            print("%2d %6.2fs %5.2fs fondo %s texto %s ancho %.0f%% lineas %d" % (r["n"], r["inicio"], r["dur"], r["fondo"], r["texto"], r["caja_ancho_frac"] * 100, len(r["lineas"])))
        elif r["tipo"] != "no-es-pantalla-de-color":
            print("%2d %6.2fs %5.2fs %s %s" % (r["n"], r["inicio"], r["dur"], r["tipo"], r.get("fondo", "")))
    print("pantallas:", sum(r["tipo"].startswith("pantalla") for r in res), "de", len(res))

if __name__ == "__main__":
    main()
