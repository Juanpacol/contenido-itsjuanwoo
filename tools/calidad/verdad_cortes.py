#!/usr/bin/env python3
"""Verdad de terreno de los cortes de un reel: prepara las hojas para etiquetar y evalúa los detectores contra lo etiquetado. SOLO LEE el reel.

Uso:
  python3 tools/calidad/verdad_cortes.py preparar <reel.mp4> <medidas.json> [--salida dir]
      candidatos = cortes de medidas.json + cortes de ffmpeg con escena > 0.10 (fusionados a 0.2 s); escribe hoja-NN.png (8 candidatos por hoja,
      cuadros 0.15 s antes y después, con el tiempo escrito) y verdad.json con real=null y tipo_union=null por candidato.
  python3 tools/calidad/verdad_cortes.py evaluar <verdad.json> <medidas.json> [--tol 0.2]
      compara los cortes de medidas.json (por fuente) con los etiquetados como reales: precisión y cobertura.
Vocabulario de tipo_union: corte_seco, empuje, disuelto, destello, pantalla_grafica (el mismo de medidas.py). Etiquetar: real=true|false.
"""
import argparse, json, pathlib, re, subprocess, sys

TIPOS = ("corte_seco", "empuje", "disuelto", "destello", "pantalla_grafica")


def candidatos_ffmpeg(reel, umbral=0.10):
    p = subprocess.run(["ffmpeg", "-v", "info", "-i", str(reel), "-vf", f"select='gt(scene,{umbral})',showinfo", "-an", "-f", "null", "-"], capture_output=True, text=True)
    return [round(float(x), 3) for x in re.findall(r"pts_time:([0-9.]+)", p.stderr)]


def fusionar(ts, tol=0.2):
    out = []
    for t in sorted(ts):
        if out and t - out[-1][-1] <= tol: out[-1].append(t)
        else: out.append([t])
    return [round(g[0], 3) for g in out]


def cuadro(reel, t, ancho=160):
    import numpy as np
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(max(0, t)), "-i", str(reel), "-frames:v", "1", "-vf", f"scale={ancho}:-2", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    return p.stdout, ancho


def preparar(a):
    from PIL import Image, ImageDraw
    reel = pathlib.Path(a.reel); m = json.load(open(a.medidas)); out = pathlib.Path(a.salida or reel.with_suffix("") / "verdad"); out.mkdir(parents=True, exist_ok=True)
    de_medidas = [c["t"] for c in m["capas"]["planos"]["datos"].get("cortes", [])]
    cand = fusionar(de_medidas + candidatos_ffmpeg(reel))
    alto = None; hojas = []
    for h in range(0, len(cand), 8):
        celdas = []
        for t in cand[h:h + 8]:
            par = []
            for dt in (-0.15, 0.15):
                raw, w = cuadro(reel, t + dt); alto = len(raw) // (3 * w) if raw else 90
                par.append(Image.frombytes("RGB", (w, alto), raw) if raw and len(raw) == 3 * w * alto else Image.new("RGB", (w, alto)))
            c = Image.new("RGB", (2 * w + 4, alto + 14), (30, 30, 30)); c.paste(par[0], (0, 14)); c.paste(par[1], (w + 4, 14))
            ImageDraw.Draw(c).text((3, 1), f"{t:.2f}s", fill=(255, 255, 0)); celdas.append(c)
        cw, ch = celdas[0].size; hoja = Image.new("RGB", (4 * cw, 2 * ch), (0, 0, 0))
        for i, c in enumerate(celdas): hoja.paste(c, ((i % 4) * cw, (i // 4) * ch))
        nombre = f"hoja-{h // 8 + 1:02d}.png"; hoja.save(out / nombre); hojas.append(nombre)
    verdad = {"reel": str(reel), "version": 1, "tipos_validos": list(TIPOS), "como_etiquetar": "real=true|false; si es real, tipo_union de tipos_validos. Cada hoja: 8 candidatos, cuadro antes (izquierda) y después (derecha) del tiempo escrito.",
              "cortes": [{"t": t, "hoja": hojas[i // 8], "real": None, "tipo_union": None} for i, t in enumerate(cand)], "cortes_no_detectados": []}
    json.dump(verdad, open(out / "verdad.json", "w"), ensure_ascii=False, indent=1)
    print(f"{len(cand)} candidatos en {len(hojas)} hojas -> {out}")


def evaluar(a):
    v = json.load(open(a.verdad)); m = json.load(open(a.medidas)); pend = [c for c in v["cortes"] if c["real"] is None]
    if pend: print(f"AVISO: {len(pend)} candidatos sin etiquetar"); 
    reales = [c["t"] for c in v["cortes"] if c["real"]] + [x["t"] for x in v.get("cortes_no_detectados", [])]
    por = {"scenedetect": [], "analizar_reel": []}
    for c in m["capas"]["planos"]["datos"].get("cortes", []):
        for f in c["fuentes"]: por.setdefault(f, []).append(c["t"])
    por["unión (cualquiera de las dos)"] = sorted(c["t"] for c in m["capas"]["planos"]["datos"].get("cortes", []))
    print(f"cortes reales etiquetados: {len(reales)}")
    for f, ts in por.items():
        tp = sum(any(abs(t - r) <= a.tol + 1e-6 for r in reales) for t in ts); cob = sum(any(abs(t - r) <= a.tol + 1e-6 for t in ts) for r in reales)
        print(f"  {f}: detecta {len(ts)}, acierta {tp} (precisión {tp / len(ts):.0%}), cubre {cob} de {len(reales)} reales (cobertura {cob / max(len(reales), 1):.0%})" if ts else f"  {f}: no detectó cortes")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("preparar"); p.add_argument("reel"); p.add_argument("medidas"); p.add_argument("--salida"); p.set_defaults(f=preparar)
    e = sp.add_parser("evaluar"); e.add_argument("verdad"); e.add_argument("medidas"); e.add_argument("--tol", type=float, default=0.2); e.set_defaults(f=evaluar)
    a = ap.parse_args(); return a.f(a) or 0


if __name__ == "__main__":
    sys.exit(main())
