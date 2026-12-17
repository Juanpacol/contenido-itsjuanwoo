#!/usr/bin/env python3
"""Convierte un video suelto en una TOMA de un proyecto: copia a assets/clips/, crea el proxy del Estudio, transcribe con el Whisper local y lo agrega a estudio-data.json.
No borra ni cambia las tomas que ya existen; si algo falla a medias, deja el proyecto como estaba.

Uso: python3 tools/ingestar_toma.py <slug o carpeta> <archivo.mov|mp4|m4v> [--nombre texto] [--idioma es] [--modelo small] [--sin-transcribir] [--mover] [--json]
  --nombre   parte legible del id (por defecto, el nombre del archivo). El id queda «NN-nombre» con NN = siguiente número libre.
  --mover    borra el archivo original al terminar bien (lo usa el Estudio con lo que subes, para no duplicar cientos de MB)
  --modelo   modelo Whisper multilingüe que ya está en tu máquina (small o medium); no descarga nada.
Salida (--json): {"id","dur","palabras","start"} para que el Estudio sepa qué se agregó."""
import json, os, re, shutil, subprocess, sys, tempfile, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = {".mov", ".mp4", ".m4v"}

def sh(cmd, **k): return subprocess.run(cmd, capture_output=True, text=True, **k)

def limpio(n):
    n = unicodedata.normalize("NFD", n.lower()); n = "".join(c for c in n if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", n).strip("-")[:40] or "toma"

def sondear(f):
    p = sh(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type:format=duration", "-of", "json", f])
    try: d = json.loads(p.stdout)
    except Exception: return None
    return {"dur": float(d["format"]["duration"]), "video": any(s["codec_type"] == "video" for s in d["streams"]), "audio": any(s["codec_type"] == "audio" for s in d["streams"])} if d.get("format", {}).get("duration") else None

def ingestar(proy, archivo, nombre=None, idioma="es", modelo="small", transcribir=True, mover=False):
    if not os.path.isfile(archivo): raise SystemExit(f"No existe el archivo: {archivo}")
    if os.path.splitext(archivo)[1].lower() not in EXT: raise SystemExit(f"Extensión no permitida (solo {', '.join(sorted(EXT))}).")
    info = sondear(archivo)
    if not info or not info["video"]: raise SystemExit("El archivo no es un video válido.")
    if modelo not in ("small", "medium"): raise SystemExit("Modelo: small o medium (multilingües, ya instalados).")
    if not os.path.isdir(proy): raise SystemExit(f"No existe el proyecto: {proy}")
    cl, px = f"{proy}/assets/clips", f"{proy}/assets/proxy"; os.makedirs(cl, exist_ok=True); os.makedirs(px, exist_ok=True)
    usados = [int(m.group(1)) for f in os.listdir(cl) if (m := re.match(r"(\d+)-", f))]
    cid = f"{(max(usados) + 1 if usados else 1):02d}-{limpio(nombre or os.path.splitext(os.path.basename(archivo))[0])}"
    dest, prox = f"{cl}/{cid}.mov", f"{px}/{cid}.mp4"
    if os.path.exists(dest) or os.path.exists(prox): raise SystemExit(f"Ya existe {cid}: no se sobrescribe.")
    fdata = f"{proy}/estudio-data.json"
    datos = json.load(open(fdata)) if os.path.exists(fdata) else {"clips": [], "words": [], "total": 0.0}
    hechos = []
    try:
        if sh(["ffmpeg", "-v", "error", "-y", "-i", archivo, "-c", "copy", dest]).returncode: sh(["ffmpeg", "-v", "error", "-y", "-i", archivo, "-c:v", "libx264", "-crf", "18", "-c:a", "aac", dest])
        hechos.append(dest)
        if sh(["ffmpeg", "-v", "error", "-y", "-i", dest, "-vf", "scale=-2:640", "-c:v", "libx264", "-crf", "26", "-c:a", "aac", prox]).returncode: raise SystemExit("No pude crear el proxy.")
        hechos.append(prox)
        palabras = []
        if transcribir and info["audio"]:
            with tempfile.TemporaryDirectory() as td:
                p = sh(["npx", "hyperframes", "transcribe", dest, "-d", td, "-l", idioma, "-m", modelo, "--no-runtime-install", "--json"], cwd=RAIZ)
                f = f"{td}/transcript.json"
                if p.returncode or not os.path.exists(f): raise SystemExit("La transcripción falló: " + (p.stderr or p.stdout)[-200:])
                t = json.load(open(f)); t = t if isinstance(t, list) else t.get("words", [])
                palabras = [[round(x["start"], 3), round(x["end"], 3), x["text"].strip()] for x in t if x.get("text", "").strip()]
        dur = round(sondear(dest)["dur"], 3); ini = round(datos["total"], 3)
        datos["clips"].append({"id": cid, "src": f"assets/proxy/{cid}.mp4", "dur": dur, "start": ini})
        datos["words"] += [[round(a + ini, 3), round(b + ini, 3), t] for a, b, t in palabras if a < dur]
        datos["total"] = round(ini + dur, 3)
        tmp = fdata + ".tmp"; json.dump(datos, open(tmp, "w"), ensure_ascii=False); os.replace(tmp, fdata)
        if mover: os.remove(archivo)
        return {"id": cid, "dur": dur, "palabras": len(palabras), "start": ini}
    except BaseException:
        for h in hechos:
            if os.path.exists(h): os.remove(h)
        raise

def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0].startswith("-"): sys.exit(__doc__)
    val = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    proy = a[0] if os.path.isdir(a[0]) else os.path.join(RAIZ, "videos", a[0])
    r = ingestar(proy, a[1], val("--nombre"), val("--idioma", "es"), val("--modelo", "small"), "--sin-transcribir" not in a, "--mover" in a)
    print(json.dumps(r, ensure_ascii=False)) if "--json" in a else print(f"Toma agregada: {r['id']} · {r['dur']:.1f} s · {r['palabras']} palabras · empieza en {r['start']:.1f} s del proyecto")

if __name__ == "__main__":
    main()
