#!/usr/bin/env python3
"""Revisiones por marca de tiempo: conviertes «0:12 el subtítulo tapa la cara» en dónde está eso (clip, tiempo dentro del clip, frase que se dice, piezas activas) y a qué parte del sistema corresponde. SOLO LEE: no cambia el video ni la selección.

Uso: python3 tools/revisiones.py <slug> "0:12 nota" "1:05.5 otra nota" [--json]
     python3 tools/revisiones.py <slug> --archivo notas.txt        (una por línea: «mm:ss nota» o «ss nota»)
Los tiempos son los del VIDEO FINAL (ya con los cortes), como los ves al reproducirlo. Usa videos/<slug>/estudio-data-cortado.json si existe.

Guardar una nota con ALCANCE (sin --guardar solo ubica y no escribe nada):
     python3 tools/revisiones.py <slug> "0:12 nota" --guardar --alcance video|pieza|perfil [--pieza id]
  video   solo este video · pieza  esa pieza del Estudio (por defecto la activa en ese segundo) · perfil  regla permanente: se muestra en cada corrida de reglas.py y se anota en knowledge/correcciones.md
     python3 tools/revisiones.py --listar [--alcance x]      ·      python3 tools/revisiones.py --borrar <id>
Se guardan en tools/estudio/notas.json."""
import json, os, re, sys, uuid, datetime

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTAS = os.environ.get("NOTAS_ARCHIVO", os.path.join(RAIZ, "tools/estudio/notas.json"))
CORRECCIONES = os.environ.get("CORRECCIONES_ARCHIVO", os.path.join(RAIZ, "knowledge/correcciones.md"))
ALCANCES = ("video", "pieza", "perfil")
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

def cargar_notas(): return json.load(open(NOTAS)) if os.path.exists(NOTAS) else []

def guardar_notas(L):
    os.makedirs(os.path.dirname(NOTAS), exist_ok=True); tmp = NOTAS + ".tmp"; json.dump(L, open(tmp, "w"), ensure_ascii=False, indent=1); os.replace(tmp, NOTAS)

def pieza_de(r, sel, explicita):
    """Id de la pieza a la que se ata la nota: la indicada, o la activa en ese segundo si el tema de la nota apunta a una sola."""
    if explicita: return explicita, None
    claves = r.get("claves", [])
    if len(claves) != 1: return None, "no sé a qué pieza atarla (" + ("el tema no se reconoció" if not claves else "toca varias áreas: " + ", ".join(claves)) + "): usa --pieza <id>"
    v = sel.get(claves[0]); v = v[0] if isinstance(v, list) and v else v
    return (v, None) if v else (None, f"no hay pieza de «{claves[0]}» activa en la selección")

def main():
    a = sys.argv[1:]
    val = lambda k, d=None: a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else d
    if a and a[0] == "--listar":
        L = [n for n in cargar_notas() if not val("--alcance") or n["alcance"] == val("--alcance")]
        for n in L: print(f"{n['id']} · {n['alcance']:6} · {n['video']} {n['t']:.1f} s" + (f" · pieza {n['pieza']}" if n.get("pieza") else "") + f" · {n['nota']}")
        return print("(sin notas guardadas)") if not L else None
    if a and a[0] == "--borrar":
        L = cargar_notas(); R = [n for n in L if n["id"] != (a[1] if len(a) > 1 else "")]
        if len(R) == len(L): sys.exit("No existe esa nota.")
        return guardar_notas(R) or print("Nota borrada.")
    if not a or a[0].startswith("-"): sys.exit(__doc__)
    V = os.path.join(RAIZ, "videos", a[0])
    f = next((p for p in (f"{V}/estudio-data-cortado.json", f"{V}/estudio-data.json") if os.path.exists(p)), None)
    if not f: sys.exit(f"No hay estudio-data en {V}")
    datos = json.load(open(f)); sel = json.load(open(f"{V}/estudio-seleccion.json")) if os.path.exists(f"{V}/estudio-seleccion.json") else {}
    VALORES = {"--alcance", "--pieza", "--archivo"}; notas = [x for i, x in enumerate(a[1:], 1) if not x.startswith("--") and a[i - 1] not in VALORES]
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
        r["claves"] = [k for rx, d, k in AREAS if k and re.search(rx, m.group(2), re.I)]
        res.append(r)
    if "--guardar" in a:
        alc = val("--alcance", "video")
        if alc not in ALCANCES: sys.exit("--alcance: video, pieza o perfil")
        L, malas = cargar_notas(), 0
        for r in res:
            if "error" in r: malas += 1; continue
            pieza, err = (pieza_de(r, sel, val("--pieza")) if alc == "pieza" else (None, None))
            if err: print(f"  ✗ {r['nota']}: {err}"); malas += 1; continue
            n = {"id": uuid.uuid4().hex[:6], "fecha": datetime.date.today().isoformat(), "alcance": alc, "video": a[0], "t": r["t"], "clip": r["clip"], "frase": r["frase"], "nota": r["nota"], "areas": r["claves"], "pieza": pieza}
            L.append(n); print(f"  ✓ guardada {n['id']} ({alc}{' · ' + pieza if pieza else ''}): {n['nota']}")
            if alc == "perfil":
                if os.path.exists(CORRECCIONES) and not open(CORRECCIONES).read().endswith("\n"): open(CORRECCIONES, "a").write("\n")
                with open(CORRECCIONES, "a") as f: f.write(f"| {n['fecha']} | {a[0]} | {n['nota']} | Nota de revisión en {r['t']:.1f} s («{r['frase'][:40]}») | Sí, perfil (id {n['id']}): se muestra en reglas.py |\n")
        guardar_notas(L)
        if malas: sys.exit(1)
        return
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
