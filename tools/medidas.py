#!/usr/bin/env python3
"""Medidas de un reel de referencia, por capas (planos, edición, pausas, colores, texto, sonido).

Uso: python3 tools/medidas.py <reel.mp4> [--salida medidas.json] [--forzar] [--sonido] [--raiz <dir>]
        [--modelo small|medium] [--umbral-fondo 18] [--relacion-zoom 1.2] [--tolerancia-pausa 0.25]
        [--tolerancia-cortes 0.2] [--pausa-min 0.30]

Solo LEE el reel: escribe referencias/<reel>/medidas.json y los intermedios en esa carpeta (que ya está en .gitignore).
Cada dato lleva su origen ('codigo' | 'modelo' | 'no_medido') y cada capa declara lo que no pudo medir, con la causa.
No clasifica con visión: tipo de unión, tamaño de plano y movimiento quedan vacíos con origen 'no_medido'.
Los umbrales 18, 1.2 y 0.25 s son de rea-video (de terceros): NO están medidos en nuestros reels.
PySceneDetect es opcional: va en .venv-scenedetect (python3 -m venv .venv-scenedetect && .venv-scenedetect/bin/pip install "scenedetect[opencv]"). Esta herramienta nunca instala nada.
"""
import argparse, datetime, importlib.util, json, os, pathlib, shutil, statistics, subprocess, sys, tempfile, unicodedata
import numpy as np

RAIZ = pathlib.Path(__file__).resolve().parent.parent
ORIGEN = ("codigo", "modelo", "no_medido")
ESTADO_CORTE = ("confirmado", "dudoso")
TIPO_UNION = ("corte_seco", "empuje", "disuelto", "destello", "pantalla_grafica")
TAMANO_PLANO = ("primerisimo_primer_plano", "primer_plano", "plano_medio", "plano_americano", "plano_general")
MOVIMIENTO = ("fijo", "paneo", "inclinacion", "zoom_in", "zoom_out", "travelling", "camara_en_mano")
RELACION = ("salto_de_corte", "zoom", "cambio_de_posicion", "no_medido")
UMBRAL_FONDO, RELACION_ZOOM, TOLERANCIA_PAUSA_S, TOLERANCIA_CORTES_S = 18.0, 1.2, 0.25, 0.2
ANCHO_MIN_TITULO = 0.3   # un título mide al menos 0.3 del ancho: con la verdad de 5 reels, bajo eso solo 2 de 38 eran títulos (umbral elegido con esos mismos datos)
RATIO_CAMBIO, FRAC_CAMBIO = 3.5, 0.08   # calibrados con la verdad de 5 reels (knowledge/auditoria-extraccion-adaptacion.md §7); precisión sin medir
CMD_SCENEDETECT = 'python3 -m venv .venv-scenedetect && .venv-scenedetect/bin/pip install "scenedetect[opencv]"'
PROGRAMA_SD = ("import sys,json\nfrom scenedetect import detect, AdaptiveDetector\n"
               "print(json.dumps([round(e.get_seconds(),3) for s,e in detect(sys.argv[1], AdaptiveDetector())[:-1]]))")


def pausa_min_defecto():
    try:
        r = json.load(open(RAIZ / "tools/estudio/reglas-edicion.json"))["reglas"]
        return float(next(x for x in r if x["id"] == "pausa-entre-frases")["umbral"]["max_s"])
    except Exception:
        return 0.30


def canonico(vocab, valor):
    """Lleva mayúsculas, espacios, guiones y tildes a la forma canónica del vocabulario; None si no está."""
    if valor is None: return None
    s = "".join(c for c in unicodedata.normalize("NFD", str(valor)) if unicodedata.category(c) != "Mn")
    s = s.strip().lower().replace("-", "_").replace(" ", "_")
    return s if s in vocab else None


def cargar_modulo(nombre, ruta):
    sp = importlib.util.spec_from_file_location(nombre, ruta); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


def cargar_o(ruta, generar, forzar):
    """Lee el intermedio si existe (y no hay --forzar); si no, lo genera y lo escribe. Devuelve (datos, 'leido'|'generado')."""
    if ruta.exists() and not forzar:
        return json.load(open(ruta)), "leido"
    d = generar(); ruta.parent.mkdir(parents=True, exist_ok=True)
    json.dump(d, open(ruta, "w"), ensure_ascii=False, indent=1); return d, "generado"


def nm(campo, causa, como=None): return {"campo": campo, "causa": causa, "como_medirlo": como}


def video_en_negro(reel, dur, cuadro):
    """True si 6 cuadros repartidos por el reel son negros (captura sin imagen): no hay nada visual que medir."""
    imgs = [cuadro(reel, round(dur * f, 2)) for f in (0.05, 0.2, 0.4, 0.6, 0.8, 0.95)]
    imgs = [i for i in imgs if i is not None]
    return bool(imgs) and all(float(i.mean()) < 4.0 for i in imgs)


def sondear(reel):
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate:format=duration",
                        "-of", "json", str(reel)], capture_output=True, text=True)
    try:
        j = json.loads(p.stdout); a, b = j["streams"][0]["r_frame_rate"].split("/")
        return round(float(j["format"]["duration"]), 3), round(float(a) / float(b), 3)
    except Exception:
        return None, None


# ---------- planos ----------
def cortes_scenedetect(reel, raiz):
    py = pathlib.Path(raiz) / ".venv-scenedetect/bin/python"
    if not py.exists(): raise FileNotFoundError("scenedetect no instalado")
    p = subprocess.run([str(py), "-I", "-c", PROGRAMA_SD, str(reel)], capture_output=True, text=True)
    if p.returncode: raise RuntimeError("scenedetect falló: " + p.stderr[-200:])
    return json.loads(p.stdout)


def cruzar_cortes(a, b, tol):
    """Emparejamiento voraz por cercanía (cada corte se usa una vez). Sin pareja = 'dudoso'."""
    pares = sorted((abs(x - y), i, j) for i, x in enumerate(a) for j, y in enumerate(b) if abs(x - y) <= tol + 1e-6)
    ua, ub, out = set(), set(), []
    for d, i, j in pares:
        if i in ua or j in ub: continue
        ua.add(i); ub.add(j); out.append({"t": round(a[i], 3), "estado": "confirmado", "fuentes": ["scenedetect", "analizar_reel"]})
    out += [{"t": round(x, 3), "estado": "dudoso", "fuentes": ["scenedetect"]} for i, x in enumerate(a) if i not in ua]
    out += [{"t": round(y, 3), "estado": "dudoso", "fuentes": ["analizar_reel"]} for j, y in enumerate(b) if j not in ub]
    return sorted(out, key=lambda c: c["t"])


def estadisticas_planos(cortes, duracion):
    ts = [0.0] + sorted(cortes) + [duracion]; d = [b - a for a, b in zip(ts, ts[1:])]
    k = max(range(len(d)), key=lambda i: d[i])
    return {"origen": "codigo", "planos": len(d), "planos_por_minuto": round(len(d) / (duracion / 60), 3),
            "dur_media_s": round(sum(d) / len(d), 3), "dur_mediana_s": round(statistics.median(d), 3),
            "dur_max_s": round(d[k], 3), "dur_max_desde_s": round(ts[k], 3)}


FPS_UNION, VENT_UNION = 30, 6   # cuadros a cada lado del corte
UMBRAL_DESTELLO, FRAC_SECO, DESPLAZ_EMPUJE = 35.0, 0.6, 0.04   # sin medir en nuestros reels: se validan con sintéticos (prueba_medidas.py)


def cuadros_gris(reel, fps=FPS_UNION, ancho=96):
    sz = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(reel)], capture_output=True, text=True).stdout.strip().split(",")
    h = int(round(ancho * int(sz[1]) / int(sz[0]) / 2) * 2)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(reel), "-vf", f"fps={fps},scale={ancho}:{h}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    n = len(raw) // (ancho * h)
    return np.frombuffer(raw, np.uint8)[:n * ancho * h].reshape(n, h, ancho).astype(np.float32)


def desplazamiento(a, b):
    """Desplazamiento (dx, dy) en fracción del cuadro entre dos cuadros, por correlación de fase."""
    A, B = np.fft.fft2(a - a.mean()), np.fft.fft2(b - b.mean()); R = A * np.conj(B); R /= np.abs(R) + 1e-6
    r = np.fft.ifft2(R).real; y, x = np.unravel_index(int(r.argmax()), r.shape); h, w = r.shape
    if y > h // 2: y -= h
    if x > w // 2: x -= w
    return x / w, y / h


def clasificar_union(F, i, vent=VENT_UNION):
    """Tipo de unión en el cuadro i de F (cuadros en gris): corte_seco | empuje | disuelto | destello | None si es ambigua. Devuelve (tipo, detalle)."""
    lo, hi = max(1, i - vent), min(len(F) - 1, i + vent)
    if hi - lo < 4: return None, "ventana corta"
    m = F[lo - 1:hi + 1].mean(axis=(1, 2)); d = np.abs(np.diff(F[lo - 1:hi + 1], axis=0)).mean(axis=(1, 2))
    borde = (m[0], m[-1]); medio = m[1:-1]
    if medio.max() - max(borde) >= UMBRAL_DESTELLO: return "destello", "blanco"
    if min(borde) - medio.min() >= UMBRAL_DESTELLO: return "destello", "negro"
    if d.sum() < 1.0: return None, "sin cambio"
    k0 = int(d.argmax())
    if d.max() / d[max(0, k0 - 1):k0 + 2].sum() >= FRAC_SECO: return "corte_seco", None   # el pico domina a sus vecinos inmediatos (a 30 cuadros/s un corte puede repartirse en 2)
    mejor = (0.0, 0.0)
    for k in np.argsort(d)[-3:]:
        dx, dy = desplazamiento(F[lo - 1 + k], F[lo + k])
        if max(abs(dx), abs(dy)) > max(map(abs, mejor)): mejor = (dx, dy)
    if max(map(abs, mejor)) >= DESPLAZ_EMPUJE: return "empuje", "horizontal" if abs(mejor[0]) >= abs(mejor[1]) else "vertical"
    return "disuelto", None


def tipos_union(reel, tiempos):
    F = cuadros_gris(reel); res = []
    for t in tiempos:
        i = int(round(t * FPS_UNION)); res.append(clasificar_union(F, i) if 0 < i < len(F) else (None, "fuera del video"))
    return res


def capa_planos(ctx):
    an, a = ctx["analisis"], ctx["args"]; dur = ctx["duracion"]
    b = [t["inicio"] for t in an["tramos"][1:]]; falta = []; sd = None
    try:
        sd = cortes_scenedetect(ctx["reel"], a.raiz)
    except FileNotFoundError:
        falta.append(nm("cortes.scenedetect", "scenedetect no instalado", CMD_SCENEDETECT))
    except Exception as e:
        falta.append(nm("cortes.scenedetect", str(e), CMD_SCENEDETECT))
    if sd is None:
        cortes = [{"t": round(t, 3), "estado": "dudoso", "fuentes": ["analizar_reel"]} for t in b]; conf = None
    else:
        cortes = cruzar_cortes(sd, b, a.tolerancia_cortes)
        conf = estadisticas_planos([c["t"] for c in cortes if c["estado"] == "confirmado"], dur) if dur else None
    try:
        tipos = tipos_union(ctx["reel"], [c["t"] for c in cortes])
    except Exception as e:
        tipos = [(None, str(e))] * len(cortes); falta.append(nm("cortes[].tipo_union", f"falló la medición: {e}"))
    for c, (tp, det) in zip(cortes, tipos):
        c.update(tipo_union={"valor": tp, "origen": "codigo" if tp else "no_medido", **({"detalle": det} if det else {})}, tamano_plano=None, movimiento=None)
    falta += [nm("cortes[].tipo_union", "las uniones ambiguas quedan vacías; umbrales sin validar en reels reales"),
              nm("cortes[].tamano_plano", "requiere clasificación con visión"), nm("cortes[].movimiento", "requiere clasificación con visión")]
    ctx["cortes"] = [c["t"] for c in cortes]
    return {"fuente": ["analizar_reel"] + (["scenedetect"] if sd is not None else []),
            "datos": {"cortes": cortes, "todos": estadisticas_planos(ctx["cortes"], dur) if dur else None, "confirmados": conf},
            "no_medido": falta}


# ---------- edición ----------
def cajas_cara(imgs):
    """Una caja (x, y, ancho, alto) en píxeles por imagen, o None si no hay cara. Usa Vision de macOS vía tools/calidad/caras_vision.swift
    (sin descargas). Lanza RuntimeError si no hay swift o no es macOS."""
    from PIL import Image
    if sys.platform != "darwin" or not shutil.which("swift"): raise RuntimeError("detector de caras no disponible (requiere macOS con swift)")
    with tempfile.TemporaryDirectory() as td:
        rutas = []
        for k, im in enumerate(imgs):
            r = os.path.join(td, f"{k:05d}.png"); Image.fromarray(im).save(r); rutas.append(r)
        p = subprocess.run(["swift", str(RAIZ / "tools/calidad/caras_vision.swift"), *rutas], capture_output=True, text=True)
        if p.returncode: raise RuntimeError("caras_vision.swift falló: " + p.stderr[-200:])
        por = {x["ruta"]: x["caras"] for x in json.loads(p.stdout)}
    out = []
    for r, im in zip(rutas, imgs):
        h, w = im.shape[:2]; c = por.get(r) or []
        out.append(None if not c else tuple(v * f for v, f in zip(max(c, key=lambda b: b[2] * b[3]), (w, h, w, h))))
    return out


def firma_fondo(img, caja):
    g = img.mean(axis=2).astype(np.float32); h, w = g.shape; m = np.ones((h, w), bool)
    if caja is not None:
        x, y, cw, ch = caja; m[:, max(0, int(x - cw / 2)):min(w, int(x + 1.5 * cw))] = False
    f = np.full((6, 10), np.nan, np.float32)
    for i in range(6):
        for j in range(10):
            s = g[i * h // 6:(i + 1) * h // 6, j * w // 10:(j + 1) * w // 10]; mm = m[i * h // 6:(i + 1) * h // 6, j * w // 10:(j + 1) * w // 10]
            if mm.any(): f[i, j] = s[mm].mean()
    return f


def diferencia_firmas(f1, f2):
    ok = ~(np.isnan(f1) | np.isnan(f2)); return float(np.abs(f1 - f2)[ok].mean()) if ok.any() else None


def relacion_planos(pos_igual, escala, rel_zoom):
    if pos_igual is None: return "no_medido"
    if not pos_igual: return "cambio_de_posicion"
    if escala is None: return "no_medido"
    return "salto_de_corte" if 1 / rel_zoom < escala < rel_zoom else "zoom"


def capa_edicion(ctx):
    a, cuadro = ctx["args"], ctx["pantallas"].cuadro; por_corte, falta = [], []
    pares = []
    for t in ctx["cortes"]:
        i1, i2 = cuadro(ctx["reel"], max(0, t - 0.1)), cuadro(ctx["reel"], t + 0.1)
        if i1 is not None and i2 is not None: pares.append((t, i1, i2))
    try:
        cajas = cajas_cara([x for _, i1, i2 in pares for x in (i1, i2)])
    except RuntimeError as e:
        cajas = [None] * (2 * len(pares)); falta.append(nm("escala_de_cara / saltos_de_corte_vs_zoom", f"{e}: sin detector de caras no se mide el tamaño del sujeto; la firma de fondo enmascara el 50 % central del cuadro"))
        centro = lambda im: (0.375 * im.shape[1], 0, 0.25 * im.shape[1], im.shape[0])
    else:
        centro = None
    for k, (t, i1, i2) in enumerate(pares):
        c1, c2 = cajas[2 * k], cajas[2 * k + 1]
        d = diferencia_firmas(firma_fondo(i1, c1 or (centro(i1) if centro else None)), firma_fondo(i2, c2 or (centro(i2) if centro else None)))
        esc = round(c2[3] / c1[3], 3) if c1 is not None and c2 is not None else None
        igual = None if d is None else d < a.umbral_fondo
        por_corte.append({"t": t, "diferencia_fondo": None if d is None else round(d, 2), "misma_posicion": igual, "escala": esc,
                          "relacion": relacion_planos(igual, esc, a.relacion_zoom), "origen": "codigo"})
    cont = {r: sum(1 for p in por_corte if p["relacion"] == r) for r in RELACION}
    res = {"fuente": ["opencv", "ffmpeg", "vision (macOS)"], "datos": {"por_corte": por_corte, "conteo": cont}, "no_medido": falta}
    if ctx.get("pausas_huecos") is not None:
        res["datos"]["cortes_en_pausas"] = cortes_en_pausas(ctx["cortes"], ctx["pausas_huecos"], a.tolerancia_pausa)
    else:
        res["no_medido"].append(nm("cortes_en_pausas", "sin transcripción de voz (capa pausas)"))
    return res


# ---------- subtítulos (texto en pantalla con Vision de macOS) ----------
def bloques_por_cuadro(reel, fps=10, ancho=540):
    """Reconoce el texto de cada cuadro (a `fps`) con Vision. Devuelve (lista por cuadro de bloques {texto, conf, caja}, ancho_px, alto_px).
    Lanza RuntimeError si no hay macOS con swift."""
    if sys.platform != "darwin" or not shutil.which("swift"): raise RuntimeError("reconocimiento de texto no disponible (requiere macOS con swift)")
    with tempfile.TemporaryDirectory() as td:
        p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(reel), "-vf", f"fps={fps},scale={ancho}:-2", os.path.join(td, "%05d.png")], capture_output=True, text=True)
        rutas = sorted(os.path.join(td, f) for f in os.listdir(td))
        if p.returncode or not rutas: raise RuntimeError("ffmpeg no sacó cuadros: " + p.stderr[-150:])
        from PIL import Image
        w, h = Image.open(rutas[0]).size
        r = subprocess.run(["swift", str(RAIZ / "tools/calidad/textos_vision.swift"), *rutas], capture_output=True, text=True)
        if r.returncode: raise RuntimeError("textos_vision.swift falló: " + r.stderr[-200:])
        por = {x["ruta"]: x["bloques"] for x in json.loads(r.stdout)}
    return [por.get(x, []) for x in rutas], w, h


def _norm(t): return "".join(c for c in t.lower() if c.isalnum())


def _parecido(a, b):
    import difflib
    return bool(a) and bool(b) and difflib.SequenceMatcher(None, a, b).ratio() >= 0.6


def segmentos_en_banda(frames, y, ancho=0.03, alto_max=0.10):
    """Segmentos de texto (mismo texto en cuadros seguidos, con hueco de 1) de los bloques pequeños cuyo centro vertical está a ±ancho de `y`."""
    segs, abierto = [], None
    for i, bl in enumerate(frames):
        c = [b for b in bl if abs(b["caja"][1] + b["caja"][3] / 2 - y) <= ancho and b["caja"][3] <= alto_max]
        b = max(c, key=lambda z: z["caja"][2]) if c else None
        if b and abierto and _parecido(_norm(b["texto"]), abierto["norm"]):
            abierto["fin"] = i; abierto["cajas"].append(b["caja"]); abierto["texto"] = abierto["texto"] if len(abierto["texto"]) >= len(b["texto"]) else b["texto"]
        elif b:
            abierto = {"ini": i, "fin": i, "norm": _norm(b["texto"]), "texto": b["texto"], "cajas": [b["caja"]]}; segs.append(abierto)
        elif abierto and i - abierto["fin"] > 1: abierto = None
    return [s for s in segs if s["norm"]]


def coincide_con_voz(texto, t, palabras, margen=1.0, minimo=0.6):
    """True si el texto leído se parece a alguna palabra (o a dos seguidas) dichas a ±margen s de t. Descarta texto de capturas, menús y logos."""
    import difflib
    n = _norm(texto)
    if not n: return False
    cerca = [_norm(w[2]) for w in palabras if abs(w[0] - t) <= margen]
    cand = cerca + [cerca[k] + cerca[k + 1] for k in range(len(cerca) - 1)]
    return any(difflib.SequenceMatcher(None, n, w).ratio() >= minimo for w in cand if w)


def capa_subtitulos(ctx):
    try:
        frames, W, H = ctx.get("_bloques") or bloques_por_cuadro(ctx["reel"]); ctx["_bloques"] = (frames, W, H)
    except RuntimeError as e:
        return {"fuente": [], "datos": {}, "no_medido": [nm("*", str(e))]}
    fps = 10; pal = (ctx.get("transcripcion") or {}).get("palabras") or []
    # una transcripción con muy pocas palabras para la duración (música encima, idioma mal detectado) descartaría subtítulos reales: no se usa para filtrar
    voz_pobre = bool(pal) and len(pal) < 0.8 * len(frames) / fps
    n_voz = len(pal)
    if voz_pobre: pal = []
    ini = lambda sg: sg["ini"] / fps
    def validos(segs): return [sg for sg in segs if coincide_con_voz(sg["texto"], ini(sg) + (sg["fin"] - sg["ini"] + 1) / fps / 2, pal)] if pal else segs
    mejor = (0, None)
    for y in np.arange(0.05, 0.96, 0.02):
        n = len(validos(segmentos_en_banda(frames, float(y))))
        if n > mejor[0]: mejor = (n, float(y))
    n, y = mejor; falta = []; ctx["_banda_sub"] = y
    if n < 5: return {"fuente": ["vision (macOS)"], "datos": {}, "no_medido": [nm("*", f"no se halló una banda con subtítulos que coincidan con la voz (mejor: {n} segmentos)" if pal else f"no se halló una banda con subtítulos (mejor: {n} segmentos)")]}
    todos = segmentos_en_banda(frames, y); segs = validos(todos); cajas = np.array([c for sg in segs for c in sg["cajas"]])
    lista = [{"t": round(sg["ini"] / fps, 2), "fin": round((sg["fin"] + 1) / fps, 2), "dur_s": round((sg["fin"] - sg["ini"] + 1) / fps, 2), "texto": sg["texto"],
              "palabras": len(sg["texto"].split()), "caja": [round(float(v), 3) for v in np.median(np.array(sg["cajas"]), axis=0)], "origen": "codigo"} for sg in segs]
    dur = sorted(x["dur_s"] for x in lista); pw = [x["palabras"] for x in lista]; letras = [x["texto"] for x in lista if any(c.isalpha() for c in x["texto"])]
    d = {"n_subtitulos": len(lista), "n_segmentos_en_banda": len(todos), "filtrado_por_voz": bool(pal), "y_centro": round(float(np.median(cajas[:, 1] + cajas[:, 3] / 2)), 3),
         "alto_caja": round(float(np.median(cajas[:, 3])), 3), "alto_px_a_1080": round(float(np.median(cajas[:, 3])) * 1080 * H / W), "x_centro": round(float(np.median(cajas[:, 0] + cajas[:, 2] / 2)), 3),
         "palabras_por_subtitulo": round(sum(pw) / len(pw), 2), "dur_mediana_s": round(statistics.median(dur), 2),
         "mayusculas": round(sum(t.isupper() for t in letras) / max(len(letras), 1), 2), "resolucion_temporal_s": 1 / fps, "subtitulos": lista, "origen": "codigo"}
    try:
        pa = ctx.get("pantallas") or cargar_modulo("pantallas", RAIZ / "tools/calidad/pantallas.py"); ra = cargar_modulo("rasgos_texto", RAIZ / "tools/calidad/rasgos_texto.py")
        muestra = lista[::max(1, len(lista) // 20)][:20]; cols = []
        for x in muestra:
            im = pa.cuadro(ctx["reel"], x["t"] + x["dur_s"] / 2, 540, 960)
            if im is None: continue
            r = ra.rasgos(im, x["caja"])
            if r["color_texto"]: cols.append([int(r["color_texto"][i:i + 2], 16) for i in (1, 3, 5)])
        if cols:
            d["color_texto"] = ra.hexa(np.median(np.array(cols), axis=0)); d["color_texto_muestras"] = len(cols)
    except Exception as e:
        falta.append(nm("color_texto", f"no se pudo medir el color del texto: {e}"))
    if voz_pobre: falta.append(nm("filtro_por_voz", f"la transcripción tiene solo {n_voz} palabras para {len(frames) / fps:.0f} s: no se filtró por voz y puede colarse texto de capturas o menús", "mide de nuevo con --idioma en|es --forzar"))
    elif not pal: falta.append(nm("filtro_por_voz", "sin transcripción no se puede descartar texto que no es subtítulo (capturas, menús): en reels mezclados la precisión medida baja a 32-40 %"))
    return {"fuente": ["vision (macOS) 10 cuadros por segundo"] + (["whisper (filtro por voz)"] if pal else []), "datos": d,
            "no_medido": falta + [nm("cobertura_temporal", "el reconocimiento se pierde algunos cuadros: en 45 de 50 instantes de control sin segmento había subtítulo visible; el conteo y las duraciones son cotas"),
                                  nm("caja_de_fondo", "no se mide: la heurística probada en 19 estilos dibujados no separa una pastilla de una sombra o un brillo (ver rasgos_texto.py)"), nm("color_texto_umbral", "color = mediana de los píxeles a 60 o más de luminosidad de la mediana (umbral propio, sin medir en reels); el texto oscuro sobre fondo claro sale algo más claro"), nm("subtitulos[].texto", "el texto se lee mal con fuentes estilizadas; solo las cajas son fiables"),
                                  nm("estilo", "elegir la pieza del catálogo es una decisión posterior")]}


def _iou_caja(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[0] + a[2], b[0] + b[2]), min(a[1] + a[3], b[1] + b[3])
    i = max(0, x1 - x0) * max(0, y1 - y0); u = a[2] * a[3] + b[2] * b[3] - i
    return i / u if u > 0 else 0


def pistas_titulo(frames, fps, y_sub, alto_min=0.03, margen_sub=0.05):
    """Pistas de texto grande fuera de la banda de subtítulos: bloques de cuadros seguidos con caja parecida (se admite un hueco de 2 cuadros)."""
    pistas = []
    for i, bl in enumerate(frames):
        for b in bl:
            c = b["caja"]
            if c[3] < alto_min or (y_sub is not None and abs(c[1] + c[3] / 2 - y_sub) <= margen_sub): continue
            for p in pistas:
                if i - p["fin"] <= 3 and _iou_caja(p["cajas"][-1], c) >= 0.4: p["fin"] = i; p["cajas"].append(c); p["textos"].append((i, b["texto"])); break
            else: pistas.append({"ini": i, "fin": i, "cajas": [c], "textos": [(i, b["texto"])]})
    return pistas


def entrada_texto(textos, fps, ventana=1.0):
    """'progresiva' si, en el primer segundo de la pista, el texto crece en varios pasos (letra a letra o palabra a palabra); 'de_golpe' si aparece entero."""
    ini = textos[0][0]; vistos = []
    for i, t in textos:
        if i - ini > ventana * fps: break
        n = len(_norm(t))
        if not vistos or n != vistos[-1]: vistos.append(n)
    crece = sum(1 for a, b in zip(vistos, vistos[1:]) if b > a)
    return "progresiva" if crece >= 2 else "de_golpe"


def capa_titulos(ctx):
    try:
        frames, W, H = ctx.get("_bloques") or bloques_por_cuadro(ctx["reel"]); ctx["_bloques"] = (frames, W, H)
    except RuntimeError as e:
        return {"fuente": [], "datos": {}, "no_medido": [nm("*", str(e))]}
    fps = 10; ps = [p for p in pistas_titulo(frames, fps, ctx.get("_banda_sub")) if (p["fin"] - p["ini"] + 1) / fps >= 0.5]
    ps.sort(key=lambda p: p["ini"]); titulos = [{"ini": p["ini"], "fin": p["fin"], "pistas": [p]} for p in ps]
    # títulos apilados: cada línea entra cuando se dice, pero todas terminan juntas y quedan pegadas en vertical
    def _y(t): c = [np.median(np.array(p["cajas"]), axis=0) for p in t["pistas"]]; return min(x[1] for x in c), max(x[1] + x[3] for x in c), float(np.median([x[3] for x in c]))
    fus = []
    for t in sorted(titulos, key=lambda z: z["ini"]):
        for f in fus:
            (a0, a1, ah), (b0, b1, _) = _y(f), _y(t)
            if abs(t["fin"] - f["fin"]) <= 3 and b0 <= a1 + ah and a0 <= b1 + ah: f["pistas"] += t["pistas"]; f["fin"] = max(f["fin"], t["fin"]); break
        else: fus.append(t)
    titulos = fus
    lista = []
    for t in titulos:
        cj = [np.median(np.array(p["cajas"]), axis=0) for p in t["pistas"]]; x0 = min(c[0] for c in cj); y0 = min(c[1] for c in cj); x1 = max(c[0] + c[2] for c in cj); y1 = max(c[1] + c[3] for c in cj)
        ent = [entrada_texto(p["textos"], fps) for p in t["pistas"]]
        lista.append({"t": round(t["ini"] / fps, 2), "fin": round((t["fin"] + 1) / fps, 2), "dur_s": round((t["fin"] - t["ini"] + 1) / fps, 2), "lineas": len(t["pistas"]),
                      "texto": " / ".join(max(p["textos"], key=lambda z: len(z[1]))[1] for p in t["pistas"]), "caja": [round(float(v), 3) for v in (x0, y0, x1 - x0, y1 - y0)],
                      "alto_linea_px_a_1080": round(float(np.median([c[3] for c in cj])) * 1080 * H / W), "y_centro": round(float((y0 + y1) / 2), 3),
                      "entrada": "por_lineas" if len(t["pistas"]) > 1 and max(p["ini"] for p in t["pistas"]) - min(p["ini"] for p in t["pistas"]) >= 3 else ("progresiva" if "progresiva" in ent else "de_golpe"), "origen": "codigo"})
    descartados = [x for x in lista if x["caja"][2] < ANCHO_MIN_TITULO]; lista = [x for x in lista if x["caja"][2] >= ANCHO_MIN_TITULO]
    if not lista: return {"fuente": ["vision (macOS)"], "datos": {"titulos": [], "n_titulos": 0}, "no_medido": [nm("*", "no se halló texto grande fuera de la banda de subtítulos")]}
    return {"fuente": ["vision (macOS) 10 cuadros por segundo"], "datos": {"n_titulos": len(lista), "descartados_por_ancho": len(descartados), "titulos": lista, "origen": "codigo"},
            "no_medido": [nm("titulos[].texto", "el texto se lee mal con fuentes estilizadas; solo las cajas son fiables"), nm("tipografia_color_efecto", "no se mide la fuente, el color ni el efecto de cada título"),
                          nm("titulos[].ruido", "con el filtro de ancho (0.3), en la verdad de 5 reels el 81 % de lo medido eran títulos; aún entran logos y texto de capturas anchos"), nm("titulos_perdidos", "en 15 de 50 instantes de control había un título que no se midió (6 de 10 en samjohncreates y 9 de 10 en ref-F2NiNx3RZ); causa sin verificar: la banda de subtítulos se excluye y los títulos de menos de 0.5 s o 3 % de alto no se miden")]}


# ---------- cambios visuales ----------
def serie_cambios(reel, fps=10, ancho=96, filas=8, cols=6, umbral=14.0):
    """Por cuadro (a 10 por segundo, en gris y reducido): fracción de celdas de una rejilla 8x6 que cambió más que el umbral."""
    sz = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(reel)], capture_output=True, text=True).stdout.strip().split(",")
    w0, h0 = int(sz[0]), int(sz[1]); h = int(round(ancho * h0 / w0 / 2) * 2)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(reel), "-vf", f"fps={fps},scale={ancho}:{h}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    n = len(raw) // (ancho * h)
    if n < 3: return np.array([])
    F = np.frombuffer(raw, np.uint8)[:n * ancho * h].reshape(n, h, ancho).astype(np.float32)
    out = []
    for i in range(1, n):
        d = np.abs(F[i] - F[i - 1])[:h // filas * filas, :ancho // cols * cols]
        out.append((d.reshape(filas, h // filas, cols, ancho // cols).mean(axis=(1, 3)) > umbral).mean())
    return np.array(out)


def eventos_cambio(serie, fps=10, ratio=RATIO_CAMBIO, minfrac=FRAC_CAMBIO, ventana=10):
    """Picos locales de la fracción de celdas cambiadas: al menos minfrac y ratio veces la mediana de ±1 s. Detecta elementos que entran o salen
    sobre un fondo estable (overlays, tarjetas, títulos) además de los cortes; no los distingue entre sí."""
    ev = []
    for i in range(len(serie)):
        vec = np.r_[serie[max(0, i - ventana):i], serie[i + 1:i + ventana + 1]]
        med = float(np.median(vec)) if len(vec) else 0.0
        if serie[i] >= minfrac and serie[i] >= ratio * max(med, 0.02) and serie[i] == serie[max(0, i - 2):i + 3].max():
            ev.append({"t": round((i + 1) / fps, 2), "fraccion": round(float(serie[i]), 3), "origen": "codigo"})
    return ev


def capa_cambios_visuales(ctx):
    a = ctx["args"]; ev = eventos_cambio(serie_cambios(ctx["reel"]), 10, a.ratio_cambio, a.frac_cambio); dur = ctx["duracion"]
    return {"fuente": ["ffmpeg", "diferencia por celdas 8x6"],
            "datos": {"eventos": ev, "n_eventos": len(ev), "por_minuto": round(len(ev) / (dur / 60), 1) if dur else None, "ratio": a.ratio_cambio, "frac": a.frac_cambio,
                      "nota": "recall 92 % de los cambios visuales etiquetados en 5 reels; precisión sin medir (hay eventos que no estaban en la verdad)"},
            "no_medido": [nm("eventos[].capa", "no distingue corte de plano, overlay, pantalla ni título: requiere clasificación con visión"),
                          nm("precision", "la verdad de terreno solo etiqueta candidatos de los detectores de cortes")]}


# ---------- pausas ----------
def palabras_whisper(reel, modelo, idioma=None):
    with tempfile.TemporaryDirectory() as td:
        p = subprocess.run(["npx", "hyperframes", "transcribe", str(reel), "-d", td, "-m", modelo, *(["-l", idioma] if idioma else []), "--no-runtime-install", "--json"],
                           capture_output=True, text=True, cwd=RAIZ)
        f = os.path.join(td, "transcript.json")
        if p.returncode or not os.path.exists(f): raise RuntimeError("la transcripción falló: " + (p.stderr or p.stdout)[-200:])
        t = json.load(open(f)); idioma = t.get("language") if isinstance(t, dict) else None
        t = t if isinstance(t, list) else t.get("words", [])
        return {"idioma": idioma, "palabras": [[round(x["start"], 3), round(x["end"], 3), x["text"].strip()] for x in t if x.get("text", "").strip()]}


def pausas(palabras, min_s):
    return [{"t": a[1], "dur_s": round(b[0] - a[1], 3), "antes": a[2], "despues": b[2], "origen": "codigo"}
            for a, b in zip(palabras, palabras[1:]) if b[0] - a[1] > min_s]


def cortes_en_pausas(cortes, huecos, tol):
    det = [{"t": t, "en_pausa": any(a - tol <= t <= b + tol for a, b in huecos)} for t in cortes]
    n = sum(d["en_pausa"] for d in det)
    return {"origen": "codigo", "cortes_en_pausa": n, "cortes_total": len(det), "fraccion": round(n / len(det), 3) if det else None, "detalle": det}


def capa_pausas(ctx):
    a = ctx["args"]; p = ctx.get("transcripcion")
    if p is None:
        return {"fuente": [], "datos": {}, "no_medido": [nm("*", ctx["error_whisper"], "npx hyperframes transcribe <reel> --json")]}
    pal = p["palabras"]; ps = pausas(pal, a.pausa_min); d = sorted(x["dur_s"] for x in ps)
    ctx["pausas_huecos"] = [(x[1], y[0]) for x, y in zip(pal, pal[1:]) if y[0] > x[1]] if pal else None
    idioma = p.get("idioma") or a.idioma
    falta = [] if idioma else [nm("idioma", "hyperframes transcribe no informa el idioma", "pasa --idioma en|es al medir (y --forzar para repetir la transcripción)")]
    if not pal: falta.append(nm("pausas", "no se detectó voz"))
    return {"fuente": ["whisper " + a.modelo],
            "datos": {"idioma": {"valor": idioma, "origen": "codigo" if a.idioma and not p.get("idioma") else ("modelo" if idioma else "no_medido")}, "n_palabras": len(pal),
                      "pausas": ps, "n_pausas": len(ps), "pausa_max_s": d[-1] if d else None,
                      "pausa_mediana_s": round(statistics.median(d), 3) if d else None,
                      "pausa_p90_s": d[min(len(d) - 1, int(0.9 * len(d)))] if d else None}, "no_medido": falta}


# ---------- colores ----------
def capa_colores(ctx):
    from PIL import Image
    cuadro = ctx["pantallas"].cuadro; cnt, por_plano = {}, []
    for t in ctx["analisis"]["tramos"]:
        img = cuadro(ctx["reel"], t["medido_en"])
        if img is None: continue
        q = Image.fromarray(img).quantize(12, method=Image.MEDIANCUT); pal = q.getpalette(); usos = sorted(q.getcolors(), reverse=True)
        for n, i in usos:
            h = "#%02X%02X%02X" % tuple(pal[3 * i:3 * i + 3]); cnt[h] = cnt.get(h, 0) + n
        por_plano.append({"t": t["medido_en"], "hex_dominante": "#%02X%02X%02X" % tuple(pal[3 * usos[0][1]:3 * usos[0][1] + 3])})
    tot = sum(cnt.values()) or 1
    ent = [{"hex": h, "peso": round(n / tot, 3)} for h, n in sorted(cnt.items(), key=lambda x: -x[1])[:12]]
    return {"fuente": ["PIL mediancut 12"], "datos": {"origen": "codigo", "entorno": ent, "por_plano": por_plano},
            "no_medido": [nm("roles", "los roles de marca de paleta.py son una propuesta, no una medida")]}


# ---------- texto ----------
def capa_texto(ctx):
    tr = ctx["pantallas"].medir_tramos(ctx["reel"], ctx["analisis"]["tramos"]); por = {t["n"]: t for t in ctx["analisis"]["tramos"]}; datos = []
    for r in tr:
        t = por[r["n"]]; pant = {k: v for k, v in r.items() if k not in ("n", "inicio", "dur")}
        datos.append({"t": t["inicio"], "dur": t["dur"], "ink": t["texto"], "pantalla": pant, "origen": "codigo"})
    ys = [d["pantalla"]["y_centro"] for d in datos if isinstance(d["pantalla"].get("y_centro"), (int, float))]
    return {"fuente": ["hyperframes ink", "pantallas"], "datos": {"por_tramo": datos, "y_centro_mediana": round(statistics.median(ys), 3) if ys else None},
            "no_medido": [nm("estilo", "solo se mide dónde y cuánto hay de texto; el estilo lo decide una persona")]}


# ---------- sonido ----------
def capa_sonido(ctx):
    a, carpeta = ctx["args"], ctx["carpeta"]; tl = carpeta / "timeline.json"
    if a.sonido and not tl.exists():
        sh = pathlib.Path(a.raiz) / "tools/escuchar_referencia.sh"
        p = subprocess.run([str(sh), str(ctx["reel"])], capture_output=True, text=True, cwd=a.raiz)
        if p.returncode: return {"fuente": [], "datos": {}, "no_medido": [nm("*", "escuchar_referencia.sh falló: " + (p.stderr or p.stdout)[-200:])]}
    if not tl.exists():
        return {"fuente": [], "datos": {}, "no_medido": [nm("*", "no hay timeline.json", f"./tools/escuchar_referencia.sh {ctx['reel']}  (o python3 tools/medidas.py {ctx['reel']} --sonido)")]}
    t = json.load(open(tl)); datos = {"timeline": {k: t.get(k) for k in ("loudness", "music", "events")}, "origen": "codigo"}; falta = []
    try:
        s = cargar_modulo("sonidos", RAIZ / "tools/calidad/sonidos.py")
        datos["golpes"] = s.medir_golpes(ctx["reel"], ctx["analisis"].get("sonido_fuerte") or [])
    except Exception as e:
        falta.append(nm("golpes", f"sonidos.py no pudo medir: {e}"))
    return {"fuente": ["earshot timeline.json", "sonidos.py"], "datos": datos, "no_medido": falta}


def main():
    ap = argparse.ArgumentParser(description="Medidas por capas de un reel (solo lee el reel).")
    ap.add_argument("reel"); ap.add_argument("--salida"); ap.add_argument("--forzar", action="store_true"); ap.add_argument("--sonido", action="store_true")
    ap.add_argument("--raiz", default=str(RAIZ)); ap.add_argument("--idioma", help="código del idioma hablado (en, es...): hyperframes transcribe no lo detecta ni lo informa"); ap.add_argument("--modelo", default="small", choices=["small", "medium"])
    ap.add_argument("--umbral-fondo", type=float, default=UMBRAL_FONDO); ap.add_argument("--relacion-zoom", type=float, default=RELACION_ZOOM)
    ap.add_argument("--tolerancia-pausa", type=float, default=TOLERANCIA_PAUSA_S); ap.add_argument("--tolerancia-cortes", type=float, default=TOLERANCIA_CORTES_S)
    ap.add_argument("--pausa-min", type=float, default=pausa_min_defecto())
    ap.add_argument("--ratio-cambio", type=float, default=RATIO_CAMBIO); ap.add_argument("--frac-cambio", type=float, default=FRAC_CAMBIO)
    a = ap.parse_args(); reel = pathlib.Path(a.reel); dur, fps = sondear(reel) if reel.exists() else (None, None)
    if dur is None: print("no existe el reel o no tiene video legible:", reel, file=sys.stderr); return 1
    carpeta = reel.with_suffix(""); inter = {}
    ar = cargar_modulo("analizar_reel", RAIZ / "tools/calidad/analizar_reel.py"); pa = cargar_modulo("pantallas", RAIZ / "tools/calidad/pantallas.py")
    ctx = {"reel": reel, "carpeta": carpeta, "args": a, "duracion": dur, "pantallas": pa}
    try:
        ctx["analisis"], inter["analisis.json"] = cargar_o(carpeta / "analisis.json", lambda: ar.analizar(reel, carpeta / "eventos"), a.forzar)
    except Exception as e:
        print("no se pudo medir los planos:", e, file=sys.stderr); return 1
    try:
        ctx["transcripcion"], inter["palabras.json"] = cargar_o(carpeta / "palabras.json", lambda: palabras_whisper(reel, a.modelo, a.idioma), a.forzar)
    except Exception as e:
        ctx["error_whisper"] = str(e); inter["palabras.json"] = "falta"
    capas = {}
    negro = video_en_negro(reel, dur, pa.cuadro)
    if negro: ctx["cortes"] = []
    orden = (("planos", capa_planos), ("cambios_visuales", capa_cambios_visuales), ("subtitulos", capa_subtitulos), ("titulos", capa_titulos), ("pausas", capa_pausas), ("edicion", capa_edicion), ("colores", capa_colores), ("texto", capa_texto), ("sonido", capa_sonido))
    for nombre, f in orden:
        if negro and nombre in ("planos", "cambios_visuales", "edicion", "colores", "texto", "subtitulos", "titulos"):
            capas[nombre] = {"fuente": [], "datos": {}, "no_medido": [nm("*", "el video del reel está en negro (la captura no grabó imagen)", "volver a grabarlo: node tools/grabar_referencia.mjs <url> <nombre>")]}
            continue
        try: capas[nombre] = f(ctx)
        except Exception as e: capas[nombre] = {"fuente": [], "datos": {}, "no_medido": [nm("*", f"la capa falló: {e}")]}
    inter["timeline.json"] = "leido" if (carpeta / "timeline.json").exists() else "falta"
    res = {"version": 1, "reel": a.reel, "duracion_s": dur, "fps": fps, "generado": datetime.date.today().isoformat(),
           "umbrales": {"umbral_fondo": a.umbral_fondo, "relacion_zoom": a.relacion_zoom, "tolerancia_pausa_s": a.tolerancia_pausa,
                        "tolerancia_cortes_s": a.tolerancia_cortes, "pausa_min_s": a.pausa_min,
                        "nota": "umbrales de rea-video, sin medir en nuestros reels"},
           "intermedios": inter, "capas": capas}
    out = pathlib.Path(a.salida) if a.salida else carpeta / "medidas.json"; out.parent.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
    for n, c in capas.items(): print(f"{n}: {len(c['datos'])} datos, no medido: {len(c['no_medido'])}")
    print("escrito", out); return 0


if __name__ == "__main__":
    sys.exit(main())
