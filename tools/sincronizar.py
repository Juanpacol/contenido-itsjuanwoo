#!/usr/bin/env python3
"""Deja los clips cortados de un video listos para el Estudio y el render.
Por cada clip de estudio-data-cortado.json:
  - assets/render-clips/<id>.mp4 = copia de assets/clips-cortados/<id>.mp4 (solo si cambió)
  - render/assets/<id>.mp4       = enlace duro a render-clips (se rehace si apunta a una versión vieja)
  - assets/proxy-cortado/<id>.mp4 = versión liviana para el Estudio (se recodifica solo si quedó vieja)
Uso: python3 tools/sincronizar.py <slug>"""
import json, os, shutil, subprocess, sys

slug = sys.argv[1]
B = f"videos/{slug}"
D = json.load(open(f"{B}/estudio-data-cortado.json"))
for d in ("assets/render-clips", "assets/proxy-cortado", "render/assets"):
    os.makedirs(f"{B}/{d}", exist_ok=True)


def viejo(dst, src):
    return not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src)


hechos = []
for c in D["clips"]:
    i = c["id"]
    src = f"{B}/assets/clips-cortados/{i}.mp4"
    if not os.path.exists(src):
        sys.exit(f"Falta {src}. Corre primero tools/aplicar_cortes.py {slug}.")
    rc, ra, px = f"{B}/assets/render-clips/{i}.mp4", f"{B}/render/assets/{i}.mp4", f"{B}/assets/proxy-cortado/{i}.mp4"
    if viejo(rc, src) or os.path.getsize(rc) != os.path.getsize(src):
        shutil.copy2(src, rc)
        hechos.append(f"{i}: copia para render")
    if not os.path.exists(ra) or os.stat(ra).st_ino != os.stat(rc).st_ino:
        if os.path.exists(ra):
            os.remove(ra)
        os.link(rc, ra)
        hechos.append(f"{i}: enlace del render")
    if viejo(px, src):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-c:v", "libx264", "-crf", "26", "-preset", "veryfast", "-g", "30",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", px], check=True)
        hechos.append(f"{i}: proxy")
print("Sincronizado: " + (", ".join(hechos) if hechos else "nada que cambiar"))
