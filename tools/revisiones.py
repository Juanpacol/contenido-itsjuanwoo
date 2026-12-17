#!/usr/bin/env python3
"""Revisiones por marca de tiempo: conviertes «0:12 el subtítulo tapa la cara» en dónde está eso (clip, tiempo dentro del clip, frase que se dice, piezas activas) y a qué parte del sistema corresponde. SOLO LEE: no cambia el video ni la selección.

Uso: python3 tools/revisiones.py <slug> "0:12 nota" "1:05.5 otra nota" [--json]
     python3 tools/revisiones.py <slug> --archivo notas.txt        (una por línea: «mm:ss nota» o «ss nota»)
Los tiempos son los del VIDEO FINAL (ya con los cortes), como los ves al reproducirlo. Usa videos/<slug>/estudio-data-cortado.json si existe."""
import json, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AREAS = [("subtítulo|subtitulo|letra|palabra|caption", "Subtítulos (Estudio → Subtítulos; opciones en reglas-edicion.json)", "sub"),
         ("(?<!sub)(título|titulo)|gancho|encabezado", "Títulos (Estudio → Títulos)", "title"),
         ("transici|corte de color|flash|salto", "Transiciones (Estudio → Transiciones)", "trans"),
         ("recurso|tarjeta|captura|etiqueta|contador", "Recursos / pruebas en pantalla (Estudio → Recursos)", "recurso"),
         ("audio|volumen|ruido|música|musica|sonido|suena", "Audio: python3 tools/audio_medir.py <slug> (solo mide y propone)", None),
         ("muletilla|repite|repetid|pausa|silencio|sobra|quitar|cortar|corte", "Cortes: python3 tools/proponer_cortes.py <slug> (solo propone)", None)]

def tiempo(t):
    p = [float(x) for x in t.split(":")]
    if len(p) == 2 and p[1] >= 60: raise ValueError("los segundos van de 0 a 59 en «mm:ss»")
    return p[0] * 60 + p[1] if len(p) == 2 else p[0]

def ubicar(datos, sel, t):
    c = next((c for c in datos["clips"] if c["start"] <= t < c["start"] + c["dur"]), None)
    if c is None: return {"error": f"{t:.1f} s queda fuera del video ({datos['total']:.1f} s)"}
    loc = t - c["start"]
    pal = [w for w in datos["words"] if w[0] - 0.05 <= t <= w[1] + 0.05]
    cerca = [w for w in datos["words"] if t - 2.0 <= w[0] <= t + 2.0]
    piezas = {k: sel.get(k) for k in ("sub", "title", "trans", "recurso") if sel.get(k)}
    borde = min(loc, c["start"] + c["dur"] - t)
    return {"t": round(t, 2), "clip": c["id"], "t_en_clip": round(loc, 2), "palabra": pal[0][2] if pal else None,
            "frase": " ".join(w[2] for w in cerca), "cerca_de_borde_de_clip": borde < 0.5, "piezas": piezas}

def main():
    a = sys.argv[1:]
    if not a or a[0].startswith("-"): sys.exit(__doc__)
    V = os.path.join(RAIZ, "videos", a[0])
    f = next((p for p in (f"{V}/estudio-data-cortado.json", f"{V}/estudio-data.json") if os.path.exists(p)), None)
    if not f: sys.exit(f"No hay estudio-data en {V}")
    datos = json.load(open(f)); sel = json.load(open(f"{V}/estudio-seleccion.json")) if os.path.exists(f"{V}/estudio-seleccion.json") else {}
    notas = [x for x in a[1:] if not x.startswith("--")]
    if "--archivo" in a:
        arch = a[a.index("--archivo") + 1]; notas = [l.strip() for l in open(arch) if l.strip() and not l.startswith("#")]
    res = []
    for n in notas:
        m = re.match(r"^\s*(\d+(?::\d+)?(?:\.\d+)?)\s+(.*)$", n)
        if not m: res.append({"nota": n, "error": "formato: «mm:ss nota» o «ss nota»"}); continue
        try: t = tiempo(m.group(1))
        except ValueError as e: res.append({"nota": n, "error": str(e)}); continue
        r = ubicar(datos, sel, t); r["nota"] = m.group(2)
        if "error" in r: res.append({"nota": n, "error": r["error"]}); continue
        r["areas"] = [d for rx, d, _ in AREAS if re.search(rx, m.group(2), re.I)] or ["(no reconocí el tema: dime si es subtítulo, título, transición, recurso, audio o corte)"]
        res.append(r)
    if "--json" in a: print(json.dumps(res, ensure_ascii=False, indent=1)); return
    print(f"Revisiones — {a[0]} (solo ubica: no se cambió nada)\n")
    for r in res:
        if "error" in r: print(f"  ✗ {r['nota']}: {r['error']}\n"); continue
        print(f"  {r['t']:.1f} s · {r['clip']} a {r['t_en_clip']:.1f} s del clip" + ("  (¡junto al borde del clip!)" if r["cerca_de_borde_de_clip"] else ""))
        print(f"    nota: {r['nota']}\n    se dice: «{r['frase']}»" + (f"  (justo: {r['palabra']})" if r["palabra"] else ""))
        print("    piezas activas: " + ", ".join(f"{k}={v}" for k, v in r["piezas"].items()))
        for d in r["areas"]: print(f"    → {d}")
        print()

if __name__ == "__main__":
    main()
