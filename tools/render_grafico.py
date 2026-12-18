#!/usr/bin/env python3
"""Renderiza los gráficos animados (tools/plantillas/graficos/<id>/) que un video usa, a videos/<slug>/assets/graficos/.
Uso: python3 tools/render_grafico.py <slug> [<id> ...]     (sin ids: los de "graficos" en videos/<slug>/estudio-seleccion.json)
El formato sale de grafico.json: "webm" (con transparencia: delante/detrás de la persona) o "mp4" (opaco: pantalla completa).
Caché: un gráfico solo se vuelve a renderizar si cambió su código (hash). Deja videos/<slug>/assets/graficos/index.json con el hash de cada render (lo lee la huella del horneado)."""
import hashlib, json, os, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))

def hash_fuente(d):
    h = hashlib.sha256()
    for raiz, _, fs in sorted(os.walk(d)):
        if ".hyperframes" in raiz or os.sep + "renders" in raiz: continue
        for f in sorted(fs):
            if f.endswith((".webm", ".mp4")): continue
            h.update(os.path.relpath(os.path.join(raiz, f), d).encode()); h.update(open(os.path.join(raiz, f), "rb").read())
    return h.hexdigest()[:16]

def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    slug, ids = a[0], a[1:]
    V = os.path.join(RAIZ, "videos", slug); out = os.path.join(V, "assets", "graficos"); os.makedirs(out, exist_ok=True)
    if not ids:
        f = os.path.join(V, "estudio-seleccion.json")
        ids = sorted({g["grafico"] for g in (json.load(open(f)).get("graficos", []) if os.path.exists(f) else [])})
    fi = os.path.join(out, "index.json"); idx = json.load(open(fi)) if os.path.exists(fi) else {}
    for i in ids:
        src = os.path.join(RAIZ, "tools/plantillas/graficos", i)
        if not os.path.exists(os.path.join(src, "grafico.json")): sys.exit(f"No existe el gráfico «{i}» (tools/plantillas/graficos/{i}/grafico.json).")
        fmt = json.load(open(os.path.join(src, "grafico.json")))["formato"]; dst = os.path.join(out, f"{i}.{fmt}"); h = hash_fuente(src)
        if os.path.exists(dst) and idx.get(i, {}).get("hash") == h: print(f"{i}: al día"); continue
        print(f"{i}: renderizando ({fmt})…", flush=True)
        r = subprocess.run(["npx", "--yes", "hyperframes", "render", "--format", fmt, "-o", dst], cwd=src, capture_output=True, text=True)
        if r.returncode or not os.path.exists(dst): sys.exit(f"Falló el render de {i}:\n{r.stdout[-600:]}\n{r.stderr[-600:]}")
        idx[i] = {"hash": h, "archivo": os.path.basename(dst)}
    json.dump(idx, open(fi, "w"), indent=1)

if __name__ == "__main__":
    main()
