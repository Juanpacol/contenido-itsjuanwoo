#!/usr/bin/env python3
"""Propone qué quitar de las tomas a partir de la transcripción: palabras repetidas (tartamudeo), frases repetidas (toma repetida) y pausas largas.
SOLO PROPONE: nunca escribe cortes.json ni toca ningún video. Tú revisas y, si te sirve, copias los tramos a videos/<slug>/cortes.json.

Uso: python3 tools/proponer_cortes.py <slug> [--muletillas] [--json] [--salida propuesta.json] [--datos estudio-data.json --cortes cortes.json]
  --muletillas   también marca las muletillas sueltas (realmente, pues, simplemente…) con confianza baja
  --salida       guarda la propuesta con el mismo formato de cortes.json ({"clips": {id: {"quitar": [[ini, fin], …]}}}, segundos relativos a cada clip) más el motivo de cada tramo
Reglas (knowledge/no-negociables.md #4): cada tramo empieza y termina en el borde de una palabra o dentro de una pausa, nunca a mitad de palabra; de una toma repetida se propone quitar la PRIMERA y conservar la última.
Los umbrales están en tools/estudio/reglas-edicion.json → «cortes». Lo que ya está cortado en cortes.json no se vuelve a proponer."""
import json, os, re, sys, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIMPLES = {"realmente", "pues", "simplemente", "normalmente", "entonces", "osea", "digamos", "etcetera"}
CONF = {"palabra_repetida_min_letras": 2, "repeticion_min_palabras": 3, "repeticion_ventana_s": 6.0, "pausa_larga_s": 0.8, "pausa_conservar_s": 0.15, "pausa_min_quitar_s": 0.3}

def norm(t):
    t = unicodedata.normalize("NFD", str(t).lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in t if unicodedata.category(c) != "Mn"))

def proponer(datos, cortes, muletillas=False, cfg=None):
    """datos: estudio-data.json (clips y palabras con tiempos globales). cortes: cortes.json. Devuelve {clip_id: [tramos]} con tiempos relativos al clip."""
    cfg = {**CONF, **(cfg or {})}; out = {}
    for c in datos["clips"]:
        ini_c, dur = c["start"], c["dur"]
        W = [(a - ini_c, b - ini_c, t, norm(t)) for a, b, t in datos["words"] if ini_c - 1e-6 <= a < ini_c + dur and norm(t)]
        ya = (cortes.get("clips", {}).get(c["id"], {}) or {}).get("quitar", [])
        prop = []
        def ya_cortado(a, b): return any(min(b, y) - max(a, x) > 0.5 * (b - a) for x, y in ya)
        for i in range(len(W) - 1):   # 1) palabra repetida seguida
            if W[i][3] == W[i + 1][3] and len(W[i][3]) >= cfg["palabra_repetida_min_letras"]:
                prop.append({"ini": W[i][0], "fin": W[i + 1][0], "motivo": "palabra repetida", "texto": f"{W[i][2]} {W[i + 1][2]}", "confianza": "media"})
        k = cfg["repeticion_min_palabras"]; sig = 0
        for i in range(len(W) - 2 * k + 1):   # 2) frase repetida (se conserva la última toma)
            if i < sig: continue
            seq = [w[3] for w in W[i:i + k]]
            for j in range(i + k, len(W) - k + 1):
                if W[j][0] - W[i][0] > cfg["repeticion_ventana_s"]: break
                if [w[3] for w in W[j:j + k]] != seq: continue
                m, i0, j0 = k, i, j   # se extiende el parecido hacia atrás y hacia adelante: la toma completa, no solo un pedazo
                while i0 > 0 and W[i0 - 1][3] == W[j0 - 1][3] and j0 - i0 >= m + 1: i0 -= 1; j0 -= 1; m += 1
                while j0 + m < len(W) and W[i0 + m][3] == W[j0 + m][3] and j0 - i0 >= m + 1: m += 1
                if len("".join(w[3] for w in W[i0:i0 + m])) > 8:
                    prop.append({"ini": W[i0][0], "fin": W[j0][0], "motivo": "toma repetida (se quita la primera)", "texto": " ".join(w[2] for w in W[i0:i0 + m]), "confianza": "media"})
                    sig = i0 + m
                break
        for i in range(len(W) - 1):   # 3) pausa larga: se deja un respiro a cada lado
            hueco = W[i + 1][0] - W[i][1]
            if hueco > cfg["pausa_larga_s"]:
                a, b = W[i][1] + cfg["pausa_conservar_s"], W[i + 1][0] - cfg["pausa_conservar_s"]
                if b - a >= cfg["pausa_min_quitar_s"]: prop.append({"ini": a, "fin": b, "motivo": f"pausa de {hueco:.1f} s", "texto": "", "confianza": "baja"})
        if muletillas:
            for w in W:
                if w[3] in SIMPLES: prop.append({"ini": w[0], "fin": w[1], "motivo": "muletilla", "texto": w[2], "confianza": "baja"})
        prop = [p for p in prop if p["fin"] > p["ini"] and not ya_cortado(p["ini"], p["fin"])]
        prop.sort(key=lambda p: (p["ini"], p["fin"])); fus = []
        for p in prop:   # une los tramos que se encimen
            if fus and p["ini"] < fus[-1]["fin"]:
                u = fus[-1]; u["fin"] = max(u["fin"], p["fin"]); u["motivo"] += " + " + p["motivo"] if p["motivo"] not in u["motivo"] else ""; u["texto"] = (u["texto"] + " | " + p["texto"]).strip(" |")
                if p["confianza"] == "media": u["confianza"] = "media"
            else: fus.append(dict(p))
        for p in fus: p["ini"], p["fin"] = round(max(0, p["ini"]), 3), round(min(dur, p["fin"]), 3)
        out[c["id"]] = [p for p in fus if p["fin"] > p["ini"]]
    return out

def main():
    a = sys.argv[1:]
    if not a or a[0].startswith("-"): sys.exit(__doc__)
    V = os.path.join(RAIZ, "videos", a[0])
    f_d = a[a.index("--datos") + 1] if "--datos" in a else os.path.join(V, "estudio-data.json")
    f_c = a[a.index("--cortes") + 1] if "--cortes" in a else os.path.join(V, "cortes.json")
    if not os.path.exists(f_d): sys.exit(f"No existe {f_d}")
    datos = json.load(open(f_d)); cortes = json.load(open(f_c)) if os.path.exists(f_c) else {"clips": {}}
    cfg = json.load(open(os.path.join(RAIZ, "tools/estudio/reglas-edicion.json"))).get("cortes", {})
    res = proponer(datos, cortes, "--muletillas" in a, cfg)
    total = sum(round(p["fin"] - p["ini"], 3) for L in res.values() for p in L); n = sum(len(L) for L in res.values())
    if "--salida" in a:
        json.dump({"nota": "PROPUESTA (no aplicada). Segundos relativos a cada clip. Revisar antes de pasar tramos a cortes.json.", "clips": {k: {"quitar": [[p["ini"], p["fin"]] for p in L], "motivos": L} for k, L in res.items() if L}}, open(a[a.index("--salida") + 1], "w"), ensure_ascii=False, indent=1)
    if "--json" in a: print(json.dumps(res, ensure_ascii=False, indent=1)); return
    print(f"Propuesta de cortes — {a[0]} (solo propone: no se escribió cortes.json)\n")
    for cid, L in res.items():
        for p in L: print(f"  {cid:<18} {p['ini']:7.2f} → {p['fin']:7.2f} s  ({p['fin'] - p['ini']:.2f} s)  [{p['confianza']:<5}] {p['motivo']}" + (f"  «{p['texto'][:50]}»" if p["texto"] else ""))
    print(f"\n{n} tramos, {total:.1f} s en total. «media» = revísalo, suele ser un error real; «baja» = a veces es un respiro que conviene dejar.")
    if "--salida" in a: print("Guardada en " + a[a.index("--salida") + 1])

if __name__ == "__main__":
    main()
