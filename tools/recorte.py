#!/usr/bin/env python3
"""Recorta a la persona de un tramo de video (modelo local u2net vía `hyperframes remove-background`) y deja una secuencia de PNG con transparencia.
Sirve para que un texto pase DETRÁS de ti (pieza 'Texto detrás de ti').

Uso: python3 tools/recorte.py <slug> --desde 21.0 --hasta 23.0 [--id nombre]
  Los segundos son de la línea de tiempo del Estudio (con los cortes aplicados). El tramo debe caer dentro de un solo clip.
Salida: videos/<slug>/recortes/<id>/0001.png … y videos/<slug>/recortes/index.json (lista de ventanas).
Todo es local; nada se sube. Tarda ~0,08 s por cuadro con CoreML. Los PNG no se versionan (videos/ está en .gitignore).
Después hay que hornear de nuevo (./tools/video.sh <slug>): el índice cuenta en la huella del horneado.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 30

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug"); ap.add_argument("--desde", type=float, required=True); ap.add_argument("--hasta", type=float, required=True)
    ap.add_argument("--id"); ap.add_argument("--ancho", type=int, default=540)
    a = ap.parse_args()
    V = os.path.join(RAIZ, "videos", a.slug)
    datos = json.load(open(os.path.join(V, "estudio-data-cortado.json")))
    clip = next((c for c in datos["clips"] if c["start"] <= a.desde and a.hasta <= c["start"] + c["dur"] + 1e-6), None)
    if not clip: sys.exit("El tramo %.2f–%.2f s no cae dentro de un solo clip." % (a.desde, a.hasta))
    src = os.path.join(V, clip["src"] if os.path.exists(os.path.join(V, clip["src"])) else "assets/proxy-cortado/%s.mp4" % clip["id"])
    ident = a.id or "%s-%d-%d" % (clip["id"], round(a.desde * 10), round(a.hasta * 10))
    sal = os.path.join(V, "recortes", ident); shutil.rmtree(sal, ignore_errors=True); os.makedirs(sal)
    with tempfile.TemporaryDirectory() as tmp:
        corto = os.path.join(tmp, "corto.mp4"); webm = os.path.join(tmp, "recorte.webm")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.desde - clip["start"]), "-t", str(a.hasta - a.desde), "-i", src,
                        "-vf", "fps=%d,scale=%d:-2" % (FPS, a.ancho), "-an", "-c:v", "libx264", "-crf", "16", corto], check=True)
        r = subprocess.run(["npx", "hyperframes", "remove-background", corto, "-o", webm, "--json"], capture_output=True, text=True)
        if not os.path.exists(webm): sys.exit("remove-background falló:\n" + (r.stdout + r.stderr)[-600:])
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-c:v", "libvpx-vp9", "-i", webm, "-vf", "format=rgba", os.path.join(sal, "%04d.png")], check=True)
    n = len([f for f in os.listdir(sal) if f.endswith(".png")])
    idx_p = os.path.join(V, "recortes", "index.json")
    idx = [w for w in (json.load(open(idx_p)) if os.path.exists(idx_p) else []) if w["id"] != ident]
    idx.append({"id": ident, "a": round(a.desde, 3), "b": round(a.desde + n / FPS, 3), "fps": FPS, "n": n, "dir": "recortes/" + ident})
    json.dump(sorted(idx, key=lambda w: w["a"]), open(idx_p, "w"), ensure_ascii=False, indent=1)
    print("ok: %d cuadros en %s (clip %s)" % (n, sal, clip["id"]))

main()
