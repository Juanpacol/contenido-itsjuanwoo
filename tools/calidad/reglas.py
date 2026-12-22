#!/usr/bin/env python3
"""Comprueba las reglas de edición (tools/estudio/reglas-edicion.json) sobre un video. SOLO LEE: no modifica ni hornea nada.

Uso: python3 tools/calidad/reglas.py <slug> [--json]
Lee videos/<slug>/estudio-data-cortado.json (palabras y clips), estudio-seleccion.json (estilos y posiciones) y cortes.json.
Estados: ok · AVISO (incumple un umbral) · info (solo informa) · manual (lo revisa una persona).
"""
import json, os, re, sys, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S = 0.3  # escala del Estudio: 1080 px del video = 324 px de vista previa

def norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in t if unicodedata.category(c) != "Mn"))

SIMPLES = {"realmente", "pues", "simplemente", "normalmente", "entonces", "osea", "digamos", "etcetera"}
SECUENCIAS = [("como", "que"), ("la", "verdad"), ("por", "asi", "decirlo"), ("por", "asi", "decir"), ("ese", "tipo", "de", "cosas")]

def muletillas(palabras):
    """palabras: lista de [ini, fin, texto]. Devuelve lista de (t, texto) de cada muletilla encontrada."""
    toks = [(w[0], norm(w[2])) for w in palabras if norm(w[2])]
    hallazgos, usados = [], set()
    for k in range(len(toks)):
        for seq in SECUENCIAS:
            if k not in usados and tuple(t for _, t in toks[k:k + len(seq)]) == seq:
                hallazgos.append((toks[k][0], " ".join(seq))); usados.update(range(k, k + len(seq)))
    for k, (t0, t) in enumerate(toks):
        if k not in usados and t in SIMPLES: hallazgos.append((t0, t))
    return sorted(hallazgos), len(toks)

def estado(ok): return "ok" if ok else "AVISO"

def eventos_visuales(bake, cortes):
    """Cambios visuales del video FINAL, en segundos de su línea de tiempo: títulos, ventanas de CV, transiciones entre tomas y saltos de corte
    (cada tramo quitado en el interior de un clip). Sale de render/bake.json (lo que se renderiza) y cortes.json. Devuelve (lista de (t, tipo), duración)."""
    ev = [(t["a"], "título") for t in bake.get("titles", [])] + [(w["a"], "CV en pantalla") for w in bake.get("cvw", [])]
    ev += [(t, "transición") for t in bake.get("trans", []) if isinstance(t, (int, float)) and 0.05 < t < bake["total"] - 0.05]
    for c in bake.get("clips", []):
        rs = sorted(((cortes.get("clips", {}).get(c["id"], {}) or {}).get("quitar", [])), key=lambda r: r[0]); quitado = 0.0
        orig = c["dur"] + sum(r[1] - r[0] for r in rs)   # el clip del bake ya está cortado: su duración original es la de ahora + lo quitado
        for r in rs:
            if r[0] > 0.05 and r[1] < orig - 0.05: ev.append((round(c["start"] + r[0] - quitado, 3), "salto de corte"))
            quitado += r[1] - r[0]
    return sorted(ev), bake["total"]

def zona_segura(sel, z):
    """Zona segura de Reels/TikTok (mismo cálculo que checkZone del Estudio). sel trae subY y titleY (los valores por defecto del Estudio son 1150 y 300).
    Devuelve (subY, titleY, lista de problemas)."""
    top, bot = 576 * z["arriba"], 576 * z["abajo"]
    st_sub = sel.get("sub"); subY = sel["subY"]; titleY = sel["titleY"]
    capY = (160 if st_sub == "arco" else 260 if st_sub == "cine" else subY) * S; av = []
    if capY < top: av.append("subtítulos arriba, bajo la barra de Reels")
    if capY + 46 > bot: av.append("subtítulos bajan hasta el nombre de usuario y la descripción")
    if titleY * S < top: av.append("títulos tocan la barra superior")
    if titleY * S + 110 > bot: av.append("títulos bajan demasiado")
    if abs(capY - titleY * S) < z["separacion_px"]: av.append("títulos y subtítulos muy cerca: se pueden encimar")
    return subY, titleY, av

def reglas_de_receta(rm, clips, words, cortes, sel):
    """Lo que la receta declara como medible (reglas_medibles), comparado con este video. Solo informa: devuelve tuplas (id, "info", detalle, lista)."""
    out = []
    en = lambda c: [w for w in words if c["start"] <= w[0] < c["start"] + c["dur"]]
    if rm.get("ritmo_plano_s") is not None:
        det = []
        for c in clips:
            q = ((cortes.get("clips", {}).get(c["id"], {}) or {}).get("quitar", []))
            det.append(f"{c['id']}: {len(q)} cortes en {c['dur']:.0f} s = uno cada {c['dur'] / (len(q) + 1):.1f} s")
        out.append(("receta-ritmo-plano", "info", f"la receta pide un plano cada {rm['ritmo_plano_s']} s", det))
    if rm.get("pausa_max_s") is not None:
        mx = rm["pausa_max_s"]; largas = []
        for c in clips:
            W = en(c)
            for a, b in zip(W, W[1:]):
                if b[0] - a[1] > mx: largas.append((a[1], b[0] - a[1]))
        out.append(("receta-pausa-max", "info", f"{len(largas)} pausas de más de {mx} s entre palabras (tope de la receta)", [f"{t:.1f}s pausa de {d:.2f} s" for t, d in largas][:12]))
    if rm.get("color_unico"):
        hexes = sorted({v.lower() for v in (sel.get("tlf") or {}).values() if isinstance(v, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", v)})
        out.append(("receta-color-unico", "info", "la receta usa un solo color" + (f": hay {len(hexes)} distintos en los ajustes, revisa" if len(hexes) > 1 else ": ok"), hexes if len(hexes) > 1 else []))
    return out

def main():
    slug = sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__)
    V = os.path.join(RAIZ, "videos", slug)
    reg = {r["id"]: r for r in json.load(open(os.path.join(RAIZ, "tools/estudio/reglas-edicion.json")))["reglas"]}
    datos = json.load(open(os.path.join(V, "estudio-data-cortado.json")))
    # valores por defecto del Estudio (DEF de tools/estudio/nucleo.js) para un video que aún no tiene selección guardada
    DEF = {"sub": "tech-bold", "subY": 1150, "title": "kicker-serif", "titleY": 300, "texts": {"hookM": "TU HOJA DE VIDA", "hookA": "para conseguir entrevistas"}}
    f_sel = os.path.join(V, "estudio-seleccion.json")
    sel = {**DEF, **(json.load(open(f_sel)) if os.path.exists(f_sel) else {})}
    sin_seleccion = not os.path.exists(f_sel)
    cortes = json.load(open(os.path.join(V, "cortes.json"))) if os.path.exists(os.path.join(V, "cortes.json")) else {"clips": {}}
    P, clips = datos["words"], datos["clips"]
    en = lambda c: [w for w in P if c["start"] <= w[0] < c["start"] + c["dur"]]
    out = []

    # muletillas
    h, n = muletillas(P); u = reg["muletillas-general"]["umbral"]["max_proporcion"]
    prop = len(h) / max(n, 1)
    out.append(("muletillas-general", estado(prop <= u), f"{len(h)} en {n} palabras = 1 cada {round(n / max(len(h), 1))} palabras (máximo permitido: 1 cada {round(1 / u)})", [f"{t:.1f}s «{x}»" for t, x in h][:12]))
    u2 = reg["muletillas-gancho-cierre"]["umbral"]["max_proporcion"]; det, ok2 = [], True
    for nombre, c in (("gancho", clips[0]), ("cierre", clips[-1])):
        hh, nn = muletillas(en(c)); p = len(hh) / max(nn, 1); ok2 &= p <= u2
        det.append(f"{nombre} ({c['id']}): " + (f"{len(hh)} en {nn} palabras" + (f" = 1 cada {round(nn / len(hh))}" if hh else "") if nn else "sin palabras transcritas"))
    out.append(("muletillas-gancho-cierre", estado(ok2), "; ".join(det) + f" (máximo: 1 cada {round(1 / u2)})", []))

    # palabras repetidas
    toks = [(w[0], norm(w[2])) for w in P if norm(w[2])]; rep = []
    for k in range(1, len(toks)):
        if toks[k][1] == toks[k - 1][1] and len(toks[k][1]) > 1: rep.append(f"{toks[k][0]:.1f}s «{toks[k][1]}» dos veces seguidas")
    v = reg["palabras-repetidas"]["umbral"]
    saltar = -1
    for k in range(len(toks) - 5):
        if k <= saltar: continue
        a = tuple(t for _, t in toks[k:k + 3])
        for j in range(k + 3, len(toks) - 2):
            if toks[j][0] - toks[k][0] > v["ventana_s"]: break
            if tuple(t for _, t in toks[j:j + 3]) == a and len(" ".join(a)) > 8: rep.append(f"{toks[k][0]:.1f}s secuencia repetida «{' '.join(a)}»"); saltar = k + 2; break
    out.append(("palabras-repetidas", estado(not rep), f"{len(rep)} candidatos a revisar", rep[:10]))

    # texto gancho
    tx = sel.get("texts", {}) or {}; ok = bool((tx.get("hookM") or "").strip()) and bool(sel.get("title"))
    gancho = f"{(tx.get('hookM') or '').strip()} {(tx.get('hookA') or '').strip()}".strip()
    out.append(("texto-gancho", estado(ok), f"texto «{gancho}», estilo de título: {sel.get('title')}", []))

    # zona segura (mismo cálculo que checkZone del Estudio)
    z = reg["zona-segura"]["umbral"]
    subY, titleY, av = zona_segura(sel, z)
    out.append(("zona-segura", estado(not av), f"subtítulos en y={subY}px, títulos en y={titleY}px" + (": " + "; ".join(av) if av else ""), []))

    # lo que nombras se muestra (peso alto): la primera vez que dices cada término clave debe haber contenido real en pantalla
    u = reg["mostrar-lo-que-nombras"]["umbral"]
    fm = os.path.join(V, "mostrar.json"); mj = json.load(open(fm)) if os.path.exists(fm) else {}
    terminos = mj.get("terminos", u["terminos"]); cub = [tuple(x) for x in mj.get("cubiertos", [])]
    cub += [(c["start"], c["start"] + c["dur"]) for c in clips if c.get("tipo") in ("pantalla", "cv", "recurso") or (sel.get("tipoClip") or {}).get(c["id"]) == "pantalla"]
    fb0 = os.path.join(V, "render", "bake.json")
    if os.path.exists(fb0):
        b0 = json.load(open(fb0)); cub += [(w["a"], w["b"]) for w in b0.get("cvw", [])]
        cub += [(g["a"], g["b"]) for g in b0.get("graficos", []) if g.get("modo") in ("pantalla", "encima")]   # un gráfico a pantalla completa cuenta como apoyo visual
    tk = [(w[0], norm(w[2])) for w in P if norm(w[2])]; falta, vistos = [], []
    for term in terminos:
        seq = [norm(x) for x in re.split(r"[\s]+", term) if norm(x)]
        for k in range(len(tk) - len(seq) + 1):
            if [t for _, t in tk[k:k + len(seq)]] == seq:
                t0 = tk[k][0]; vistos.append(term)
                if not any(a - 0 <= t0 + u["antes_s"] and t0 - u["despues_s"] <= b and a <= t0 + u["despues_s"] for a, b in cub): falta.append(f"{t0:.1f}s «{term}» sin contenido en pantalla")
                break
    out.append(("mostrar-lo-que-nombras", estado(not falta), f"{len(vistos)} términos nombrados, {len(falta)} sin contenido real en pantalla", falta))

    # cadencia de cortes (info)
    det = []
    for c in clips:
        q = ((cortes.get("clips", {}).get(c["id"], {}) or {}).get("quitar", []))
        piezas = len(q) + 1; det.append(f"{c['id']}: {len(q)} cortes en {c['dur']:.0f} s = uno cada {c['dur'] / piezas:.1f} s")
    out.append(("cadencia-cortes", "info", "objetivo 1 a 2 s en tomas de cara", det))
    # cambios visuales por minuto (info): sale de lo que se renderiza (render/bake.json)
    fb = os.path.join(V, "render", "bake.json")
    if os.path.exists(fb):
        ev, tot = eventos_visuales(json.load(open(fb)), cortes); por_tipo = {}
        for _, k in ev: por_tipo[k] = por_tipo.get(k, 0) + 1
        ts = [0.0] + [t for t, _ in ev] + [tot]; hueco = max((b - a, a) for a, b in zip(ts, ts[1:]))
        out.append(("visuales-por-minuto", "info", f"{len(ev)} cambios en {tot:.0f} s = {len(ev) / (tot / 60):.1f} por minuto; el tramo más largo sin ninguno dura {hueco[0]:.0f} s (desde {hueco[1]:.0f} s)",
                    [f"{k}: {n}" for k, n in sorted(por_tipo.items())]))
    else: out.append(("visuales-por-minuto", "info", "sin render/bake.json (hornea el video para medirlo)", []))
    # pausas entre palabras (info): tope tomado de un referente; solo informa
    mx = reg["pausa-entre-frases"]["umbral"]["max_s"]; largas = []
    for c in clips:
        W = en(c)
        for a, b in zip(W, W[1:]):
            if b[0] - a[1] > mx: largas.append((a[1], b[0] - a[1]))
    out.append(("pausa-entre-frases", "info", f"{len(largas)} pausas de más de {mx} s entre palabras (las de respiro son a propósito)", [f"{t:.1f}s pausa de {d:.2f} s" for t, d in largas][:12]))
    # ritmo (info)
    det = [f"{c['id']}: {len(en(c)) / (c['dur'] / 60):.0f} pal/min" for c in clips if c["dur"] > 5]
    out.append(("ritmo-palabras", "info", f"total {len(P) / (datos['total'] / 60):.0f} pal/min", det))
    # lo que la receta aplicada declara como medible (reglas_medibles): solo informa, nunca falla
    try:
        rutas = [os.path.join(RAIZ, "tools/estudio/recetas/index.json"), os.environ.get("RECETAS_PROPIAS_ARCHIVO") or os.path.join(RAIZ, "tools/estudio/recetas-propias.json")]
        rec = next((r for ruta in rutas if os.path.exists(ruta) for r in json.load(open(ruta)) if r.get("id") == sel.get("receta")), None)
        if rec and rec.get("reglas_medibles"):
            for i, e, d, c in reglas_de_receta(rec["reglas_medibles"], clips, P, cortes, sel):
                reg[i] = {"nombre": "Receta «" + rec.get("nombre", rec["id"]) + "»: " + i.replace("receta-", "").replace("-", " "), "tipo": "auto"}; out.append((i, e, d, c))
    except Exception as ex: reg["receta-error"] = {"nombre": "Receta: reglas medibles", "tipo": "auto"}; out.append(("receta-error", "info", f"no se pudieron leer las reglas medibles de la receta: {str(ex)[:80]}", []))

    # notas guardadas con alcance (tools/revisiones.py --guardar): perfil = siempre; pieza = si esa pieza está en este video; video = solo este
    nf = os.environ.get("NOTAS_ARCHIVO", os.path.join(RAIZ, "tools/estudio/notas.json")); notas = json.load(open(nf)) if os.path.exists(nf) else []
    def activas(v): return {x for k in ("sub", "title", "trans", "recurso", "base") for x in ((v.get(k) if isinstance(v.get(k), list) else [v.get(k)]) if v.get(k) else [])}
    ac = activas(sel)
    aplican = [n for n in notas if n["alcance"] == "perfil" or (n["alcance"] == "video" and n["video"] == slug) or (n["alcance"] == "pieza" and n.get("pieza") in ac)]
    lineas_notas = [f"[{n['alcance']}] {n['nota']}" + (f" (pieza {n['pieza']})" if n["alcance"] == "pieza" else f" ({n['video']} {n['t']:.0f} s)" if n["alcance"] == "video" else "") for n in aplican]
    if "--json" in sys.argv:
        print(json.dumps([{"id": i, "estado": e, "detalle": d, "casos": c} for i, e, d, c in out] + ([{"id": "notas-guardadas", "estado": "manual", "detalle": f"{len(aplican)} nota(s) con alcance aplican a este video", "casos": lineas_notas}] if aplican else []), ensure_ascii=False, indent=1)); return
    print(f"Reglas de edición — {slug} (solo lectura)\n")
    if sin_seleccion: print("(este video aún no tiene selección guardada: se usan los valores por defecto del Estudio)\n")
    bloquea = [i for i, e, d, c in out if e == "AVISO" and reg[i].get("peso") == "alto"]
    for i, e, d, c in out:
        print(f"[{e:6}] {'⛔ ' if reg[i].get('peso') == 'alto' else ''}{reg[i]['nombre']}\n         {d}")
        for x in c: print("           ·", x)
    man = [r for r in reg.values() if r["tipo"] == "manual"]
    print("\nPara revisar tú (no se pueden comprobar con datos):")
    for r in man: print(" ☐", r["nombre"] + (f"  ← {r['nota']}" if r.get("nota") else ""))
    if aplican:
        print("\nNotas tuyas que aplican a este video (guardadas con revisiones.py):")
        for l in lineas_notas: print(" ☐", l)
    print("\nSi algo se corrige a mano, anótalo en knowledge/correcciones.md.")
    if bloquea: print("\n⛔ Regla de peso alto sin cumplir: " + ", ".join(bloquea) + ". video.sh no renderiza hasta resolverla (o usa --forzar)."); sys.exit(1)

if __name__ == "__main__":
    main()
