#!/usr/bin/env python3
"""Resuelve las marcas de un guion: encuentra en la transcripción en qué segundo dices cada frase y propone cuándo entra cada elemento.
SOLO CALCULA Y PROPONE: no modifica ningún video ni selección.

Uso: python3 tools/plantillas/marcas.py <marcas.txt> <transcripcion> [--plantilla lista-de-recursos] [--json] [--salida archivo.json]
                                         [--recursos recursos.json --datos datos.json [--video-dir videos/<slug>]]
  <transcripcion>  un transcript.json de `hyperframes transcribe` (palabras con start/end) o un videos/<slug>/estudio-data-cortado.json

Formato de <marcas.txt> (una marca por línea; # empieza un comentario):
  [tipo argumento] @ "frase que dices"
  Ejemplos: [seccion 1/3] @ "the first video"   ·   [tarjeta curso-nick] @ "one hour course"
Los tipos están en tools/plantillas/tipos.json. Las marcas van EN ORDEN: cada frase se busca a partir de donde quedó la anterior
(dos marcas pueden apuntar a la misma frase). La coincidencia tolera errores de transcripción (Saraev/Sarayev).
Estados: ok (≥ 0,90), aprox (≥ 0,75, revisar), no encontrada.
--recursos convierte las marcas resueltas (secciones, tarjetas y etiquetas) en el recursos.json que lee el Estudio; --datos es la lista de datos por id
(ver ejemplo-recursos-datos.json). Con --video-dir comprueba que cada captura (campo imagen) exista dentro de esa carpeta; si no existe, la tarjeta queda como «captura pendiente»
(no entra al render): solo contenido real. Solo escribe el archivo que le indiques: colocarlo en videos/<slug>/ es decisión de Juan Pablo."""
import difflib, json, os, re, sys, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AQUI = os.path.dirname(os.path.abspath(__file__))
OK, APROX = 0.90, 0.75

def norm(t):
    t = unicodedata.normalize("NFD", str(t).lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in t if unicodedata.category(c) != "Mn"))

def leer_palabras(ruta):
    d = json.load(open(ruta))
    w = d if isinstance(d, list) else d.get("words", d)
    out = []
    for x in w:
        if isinstance(x, dict): out.append((float(x["start"]), float(x["end"]), x["text"]))
        else: out.append((float(x[0]), float(x[1]), x[2]))   # formato del Estudio: [inicio, fin, texto]
    return [(a, b, t) for a, b, t in out if norm(t)]

def leer_marcas(ruta):
    tipos = json.load(open(os.path.join(AQUI, "tipos.json")))
    cat = json.load(open(os.path.join(RAIZ, "tools/estudio/catalogo.json")))
    marcas, errores = [], []
    rx = re.compile(r'^\[(\w+)\s*([^\]]*)\]\s*@\s*"([^"]+)"\s*(?:#.*)?$')
    for n, linea in enumerate(open(ruta, encoding="utf-8"), 1):
        l = linea.strip()
        if not l or l.startswith("#"): continue
        m = rx.match(l)
        if not m: errores.append(f"línea {n}: no entiendo «{l[:60]}». Formato: [tipo argumento] @ \"frase\""); continue
        tipo, arg, frase = m.group(1), m.group(2).strip(), m.group(3).strip()
        if tipo not in tipos or tipo.startswith("_"): errores.append(f"línea {n}: el tipo «{tipo}» no existe (hay: {', '.join(k for k in tipos if not k.startswith('_'))})"); continue
        t = tipos[tipo]
        if "patron" in t and not re.match(t["patron"], arg): errores.append(f"línea {n}: [{tipo}] necesita {t['arg']}; llegó «{arg}»"); continue
        if tipo in ("etiqueta", "efecto") and not arg: errores.append(f"línea {n}: [{tipo}] necesita un texto"); continue
        if t.get("catalogo") == "sonidos" and arg not in cat["sonidos"]: errores.append(f"línea {n}: el sonido «{arg}» no está en el catálogo"); continue
        marcas.append({"linea": n, "tipo": tipo, "arg": arg, "frase": frase})
    return marcas, errores

def buscar(frase, palabras, desde):
    """Mejor ventana de la transcripción para la frase, buscando desde la posición `desde`. Devuelve (indice, largo, puntaje)."""
    P = [norm(x) for x in frase.split() if norm(x)]
    if not P: return None
    T = [norm(t) for _, _, t in palabras]; objetivo = "".join(P); mejor = (None, 0, 0.0)
    for largo in sorted({len(P), max(1, len(P) - 1), len(P) + 1}):
        for i in range(desde, len(T) - largo + 1):
            s = difflib.SequenceMatcher(None, "".join(T[i:i + largo]), objetivo).ratio()
            if s > mejor[2] + 1e-9 or (abs(s - mejor[2]) < 1e-9 and mejor[0] is not None and i < mejor[0]): mejor = (i, largo, s)
            if s >= 0.999: break
    return mejor

def resolver(marcas, palabras):
    res, puntero = [], 0
    for m in marcas:
        i, largo, s = buscar(m["frase"], palabras, puntero) or (None, 0, 0.0)
        r = dict(m)
        if i is None or s < APROX:
            r.update(estado="no encontrada", puntaje=round(s, 2), tiempo=None, fin=None, texto_oido=None)
            if i is not None: r["candidato"] = {"tiempo": palabras[i][0], "texto": " ".join(t for _, _, t in palabras[i:i + largo])}
        else:
            r.update(estado="ok" if s >= OK else "aprox", puntaje=round(s, 2), tiempo=round(palabras[i][0], 2), fin=round(palabras[i + largo - 1][1], 2),
                     texto_oido=" ".join(t for _, _, t in palabras[i:i + largo]))
            puntero = i
        res.append(r)
    return res

def validar_plantilla(res, nombre):
    """Comprueba la estructura de las marcas contra una plantilla de tools/plantillas/<nombre>.json. Devuelve lista de problemas."""
    P = json.load(open(os.path.join(AQUI, nombre + ".json"))); pro = []
    por_tipo = {}
    for r in res: por_tipo.setdefault(r["tipo"], []).append(r)
    for req in P.get("marcas", []):
        n = len(por_tipo.get(req["tipo"], []))
        if "min" in req and n < req["min"]: pro.append(f"faltan marcas [{req['tipo']}]: hay {n} y la plantilla pide al menos {req['min']}")
        if "max" in req and n > req["max"]: pro.append(f"sobran marcas [{req['tipo']}]: hay {n} y la plantilla permite {req['max']}")
        if req.get("numeradas"):
            nums = [tuple(map(int, r["arg"].split("/"))) for r in por_tipo.get(req["tipo"], [])]
            esperado = [(k + 1, nums[0][1]) for k in range(len(nums))] if nums else []
            if nums and nums != esperado: pro.append(f"las secciones no están numeradas en orden: {['%d/%d' % x for x in nums]} (esperado {['%d/%d' % x for x in esperado]})")
    secs = [r for r in res if r["tipo"] == "seccion"]
    for k, s in enumerate(secs):
        fin = secs[k + 1]["linea"] if k + 1 < len(secs) else 10 ** 9
        dentro = {r["tipo"] for r in res if s["linea"] <= r["linea"] < fin}
        for need in P.get("cada_seccion_lleva", []):
            if need not in dentro: pro.append(f"la sección {s['arg']} (línea {s['linea']}) no lleva [{need}]")
    tiempos = [r["tiempo"] for r in res if r["tiempo"] is not None]
    if tiempos != sorted(tiempos): pro.append("los tiempos no van en orden creciente (revisa el orden de las marcas)")
    return pro

def a_recursos(res, datos, fin_video, video_dir=None):
    """Marcas resueltas → estructura de recursos.json (secciones con tarjeta y etiquetas). Devuelve (estructura, problemas)."""
    sec = [r for r in res if r["tipo"] == "seccion"]; pro = []
    cierre = next((r for r in res if r["tipo"] == "cierre" and r["tiempo"] is not None), None)
    out = []
    for k, s in enumerate(sec):
        if s["tiempo"] is None: pro.append(f"la sección {s['arg']} no se encontró en la transcripción"); continue
        sig = sec[k + 1] if k + 1 < len(sec) else None
        fin_l = sig["linea"] if sig else 10 ** 9
        b = sig["tiempo"] if sig and sig["tiempo"] is not None else (cierre["tiempo"] if cierre else fin_video)
        dentro = [r for r in res if s["linea"] <= r["linea"] < fin_l]
        n, m = map(int, s["arg"].split("/"))
        d = {"n": n, "m": m, "a": s["tiempo"], "b": round(b, 2), "etiquetas": []}
        t = next((r for r in dentro if r["tipo"] == "tarjeta"), None)
        if t:
            if t["arg"] not in datos: pro.append(f"no hay datos para la tarjeta «{t['arg']}» en el archivo de datos")
            else:
                d["tarjeta"] = dict(datos[t["arg"]])
                img = d["tarjeta"].get("imagen")
                if video_dir and img and not os.path.exists(os.path.join(video_dir, img)):
                    pro.append(f"falta la captura de «{t['arg']}»: {os.path.join(video_dir, img)} (la tarjeta saldrá como «captura pendiente»)"); d["tarjeta"]["imagen"] = ""
        for r in dentro:
            if r["tipo"] == "etiqueta" and r["tiempo"] is not None: d["etiquetas"].append({"t": r["tiempo"], "texto": r["arg"]})
        out.append(d)
    return {"secciones": out}, pro

def mmss(t): return "—" if t is None else f"{int(t // 60)}:{t % 60:04.1f}"

def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0].startswith("-"): sys.exit(__doc__)
    marcas, errores = leer_marcas(a[0]); palabras = leer_palabras(a[1])
    res = resolver(marcas, palabras)
    plantilla = a[a.index("--plantilla") + 1] if "--plantilla" in a else None
    problemas = validar_plantilla(res, plantilla) if plantilla else []
    if "--salida" in a:
        json.dump({"marcas": res, "errores": errores, "problemas_de_plantilla": problemas}, open(a[a.index("--salida") + 1], "w"), ensure_ascii=False, indent=1)
    if "--recursos" in a:
        if "--datos" not in a: sys.exit("--recursos necesita --datos <archivo con los datos de cada recurso>")
        datos = {k: v for k, v in json.load(open(a[a.index("--datos") + 1])).items() if not k.startswith("_")}
        estructura, pro_r = a_recursos(res, datos, palabras[-1][1] + 0.5, a[a.index("--video-dir") + 1] if "--video-dir" in a else None)
        problemas += pro_r
        json.dump(estructura, open(a[a.index("--recursos") + 1], "w"), ensure_ascii=False, indent=1)
        print(f"recursos.json escrito en {a[a.index('--recursos') + 1]}: {len(estructura['secciones'])} secciones (no se copia a ningún video)")
    if "--json" in a:
        print(json.dumps({"marcas": res, "errores": errores, "problemas_de_plantilla": problemas}, ensure_ascii=False, indent=1)); return
    print(f"Marcas resueltas — {len(res)} de {len(res) + len(errores)} (solo propone, no aplica nada)\n")
    for r in res:
        sig = {"ok": "ok   ", "aprox": "aprox", "no encontrada": "NO   "}[r["estado"]]
        print(f"[{sig}] {mmss(r['tiempo']):>6}  [{r['tipo']} {r['arg']}]".rstrip() + f"   «{r['frase']}»" + (f"  → oí «{r['texto_oido']}» ({r['puntaje']:.2f})" if r["estado"] != "ok" and r.get("texto_oido") else (f"  (mejor candidato {r['candidato']['tiempo']:.1f}s «{r['candidato']['texto']}», {r['puntaje']:.2f})" if r.get("candidato") else "")))
    for e in errores: print("ERROR", e)
    if plantilla:
        print(f"\nEstructura contra la plantilla «{plantilla}»: " + ("todo en orden" if not problemas else ""))
        for p in problemas: print("  ·", p)
    sys.exit(1 if errores or any(r["estado"] == "no encontrada" for r in res) or problemas else 0)

if __name__ == "__main__":
    main()
