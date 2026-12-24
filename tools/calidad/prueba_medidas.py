#!/usr/bin/env python3
"""Prueba de tools/medidas.py sin red, sin hyperframes, sin scenedetect y sin Whisper: reel sintético de ffmpeg e intermedios sembrados."""
import importlib.util, json, pathlib, subprocess, sys, tempfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent.parent
n = 0
def ok(c, m):
    global n
    if not c: print("FALLA", m); sys.exit(1)
    n += 1
def cargar(nombre, ruta):
    sp = importlib.util.spec_from_file_location(nombre, RAIZ / ruta); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m

M = cargar("medidas", "tools/medidas.py")
# los 3 scripts se importan sin ejecutar nada
for r in ("analizar_reel", "pantallas"): cargar(r, f"tools/calidad/{r}.py")
ok(hasattr(cargar("analizar_reel", "tools/calidad/analizar_reel.py"), "analizar"), "analizar_reel expone analizar()")
# cruce de cortes: 0.200 exacto cuenta, lo de una sola fuente es dudoso, cada corte se usa una vez
c = M.cruzar_cortes([1.0, 5.0, 9.0], [1.2, 5.5, 9.05], 0.2)
ok([(x["t"], x["estado"]) for x in c if x["estado"] == "confirmado"] == [(1.0, "confirmado"), (9.0, "confirmado")], "cruce confirmados")
ok(sum(x["estado"] == "dudoso" for x in c) == 2, "cruce dudosos")
# estadísticas
e = M.estadisticas_planos([2.0, 6.0], 10.0)
ok(e["planos"] == 3 and e["dur_max_s"] == 4.0 and e["dur_max_desde_s"] == 2.0 and e["planos_por_minuto"] == 18.0, "estadísticas de planos")
# pausas (misma definición que reglas.py) y cortes en pausas
pal = [[0, 1, "a"], [1.2, 2, "b"], [2.5, 3, "c"]]
p = M.pausas(pal, 0.30); ok(len(p) == 1 and p[0]["dur_s"] == 0.5, "pausas mayores a 0.30")
cp = M.cortes_en_pausas([1.1, 2.0, 2.2], [(1, 1.2), (2, 2.5)], 0.25)
ok(cp["cortes_en_pausa"] == 3 and cp["fraccion"] == 1.0, "cortes en pausas")
# detector de caras (Vision de macOS): una imagen negra no tiene cara; en otra plataforma declara que no está disponible
import numpy as np
try:
    ok(M.cajas_cara([np.zeros((120, 160, 3), np.uint8)]) == [None], "sin cara en una imagen negra")
except RuntimeError as e:
    ok("no disponible" in str(e), "sin swift: el detector lo declara")
# analizar_reel: un «ink» en texto (sin texto en pantalla) no rompe
AR = cargar("analizar_reel", "tools/calidad/analizar_reel.py")
ok(AR.tinta({"ink": "none: nothing stands out from its surroundings"}) == {} and AR.tinta({"ink": {"lines": 2}}) == {"lines": 2} and AR.tinta({}) == {}, "tinta() acepta texto, dict o nada")
# vocabularios
ok(M.canonico(M.TIPO_UNION, "Corte Seco") == "corte_seco" and M.canonico(M.TIPO_UNION, "Pantalla gráfica") == "pantalla_grafica", "canónico")
ok(M.canonico(M.TIPO_UNION, "wipe") is None, "canónico desconocido")
ok(M.relacion_planos(True, 1.0, 1.2) == "salto_de_corte" and M.relacion_planos(True, 1.5, 1.2) == "zoom"
   and M.relacion_planos(False, None, 1.2) == "cambio_de_posicion" and M.relacion_planos(None, None, 1.2) == "no_medido", "relación de planos")
# de punta a punta con un reel sintético y los intermedios sembrados
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td); reel = td / "sint.mp4"
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=size=320x240:rate=10:duration=6", "-pix_fmt", "yuv420p", str(reel)])
    ok(r.returncode == 0, "ffmpeg crea el reel sintético")
    d = td / "sint"; d.mkdir()
    tr = [{"n": i, "inicio": 2.0 * i, "fin": 2.0 * i + 2, "dur": 2.0, "medido_en": 2.0 * i + 0.25, "texto": {"caja": None, "lineas": 0, "cobertura": 0}, "color_celdas": None, "hold": False} for i in range(3)]
    json.dump({"video": str(reel), "duracion": 6.0, "fps": 10, "conteo": {"cut": 2}, "sonido_fuerte": [], "tramos": tr, "nota": ""}, open(d / "analisis.json", "w"))
    json.dump({"idioma": "en", "palabras": pal}, open(d / "palabras.json", "w"))
    out = td / "m.json"
    r = subprocess.run([sys.executable, str(RAIZ / "tools/medidas.py"), str(reel), "--salida", str(out), "--raiz", str(td)], capture_output=True, text=True)
    ok(r.returncode == 0, "medidas.py termina en 0: " + r.stderr[-200:])
    m = json.load(open(out)); c = m["capas"]
    ok(m["version"] == 1 and set(c) == {"planos", "cambios_visuales", "subtitulos", "titulos", "edicion", "pausas", "colores", "texto", "sonido"}, "nueve capas")
    ok(m["intermedios"]["analisis.json"] == "leido" and m["intermedios"]["palabras.json"] == "leido" and m["intermedios"]["timeline.json"] == "falta", "intermedios leídos")
    ok(any("scenedetect" in x["causa"] for x in c["planos"]["no_medido"]), "scenedetect ausente declarado")
    ok(c["planos"]["datos"]["confirmados"] is None and all(k["estado"] == "dudoso" for k in c["planos"]["datos"]["cortes"]), "sin scenedetect todo es dudoso")
    ok(all((k["tipo_union"]["valor"] in M.TIPO_UNION) == (k["tipo_union"]["origen"] == "codigo") for k in c["planos"]["datos"]["cortes"]), "tipo de unión: valor del vocabulario solo con origen codigo")
    ok(c["pausas"]["datos"]["n_pausas"] == 1 and c["pausas"]["datos"]["idioma"]["origen"] == "modelo", "pausas desde palabras sembradas")
    ok(len(c["colores"]["datos"]["entorno"]) > 0 and c["colores"]["datos"]["entorno"][0]["hex"].startswith("#"), "colores en hex")
    ok(c["sonido"]["no_medido"] and "escuchar_referencia" in c["sonido"]["no_medido"][0]["como_medirlo"], "sonido sin timeline declarado")
    ok(m["umbrales"]["umbral_fondo"] == 18.0 and "sin medir" in m["umbrales"]["nota"], "umbrales marcados sin medir")
    ok(M.cargar_o(d / "analisis.json", lambda: 1 / 0, False)[1] == "leido", "cargar_o lee sin regenerar")
    bor = td / "b.json"
    r = subprocess.run([sys.executable, str(RAIZ / "tools/receta_desde_medidas.py"), str(out), "--id", "sintetico", "--salida", str(bor)], capture_output=True, text=True)
    ok(r.returncode == 0, "borrador de receta termina en 0: " + r.stderr[-200:])
    b = json.load(open(bor))
    ok(b["borrador"] and all(b["piezas"][k] is None for k in ("sub", "title", "trans", "face", "cv", "cta", "tarj", "stk", "sfx")), "borrador deja las 9 piezas sin clasificar")
    ok(b["reglas_medibles"]["ritmo_plano_s"] == 2.0 and len(b["piezas_sin_clasificar"]) == 9 and b["no_derivado"], "borrador con ritmo medido y lo no derivado")
    ok(subprocess.run([sys.executable, str(RAIZ / "tools/receta_desde_medidas.py"), str(td / "nada.json"), "--id", "x"], capture_output=True).returncode == 1, "borrador sin medidas sale con 1")
    r = subprocess.run([sys.executable, str(RAIZ / "tools/medidas.py"), str(td / "no_existe.mp4")], capture_output=True, text=True)
    ok(r.returncode == 1, "reel inexistente sale con 1")
# un reel en negro no se reporta como «0 cortes»: las capas visuales quedan no_medido
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td); reel = td / "negro.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=black:size=320x240:rate=10:duration=4", "-pix_fmt", "yuv420p", str(reel)])
    d = td / "negro"; d.mkdir()
    json.dump({"video": str(reel), "duracion": 4.0, "fps": 10, "conteo": {"cut": 0}, "sonido_fuerte": [], "tramos": [{"n": 0, "inicio": 0, "fin": 4.0, "dur": 4.0, "medido_en": 0.25, "texto": {"caja": None, "lineas": 0, "cobertura": 0}, "color_celdas": None, "hold": False}], "nota": ""}, open(d / "analisis.json", "w"))
    json.dump({"idioma": "en", "palabras": []}, open(d / "palabras.json", "w"))
    out = td / "n.json"
    r = subprocess.run([sys.executable, str(RAIZ / "tools/medidas.py"), str(reel), "--salida", str(out), "--raiz", str(td)], capture_output=True, text=True)
    ok(r.returncode == 0, "reel en negro termina en 0: " + r.stderr[-200:])
    c = json.load(open(out))["capas"]
    ok(all(c[x]["datos"] == {} and "negro" in c[x]["no_medido"][0]["causa"] for x in ("planos", "cambios_visuales", "subtitulos", "titulos", "edicion", "colores", "texto")), "reel en negro: capas visuales no_medido")
# verdad_cortes: fusionar candidatos y evaluar precisión y cobertura de los detectores
VC = cargar("verdad_cortes", "tools/calidad/verdad_cortes.py")
ok(VC.fusionar([1.0, 1.1, 3.0, 3.25, 5.0]) == [1.0, 3.0, 3.25, 5.0] or VC.fusionar([1.0, 1.1, 3.0, 3.25, 5.0]) == [1.0, 3.0, 5.0], "fusionar candidatos cercanos")
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    json.dump({"cortes": [{"t": 2.0, "real": True}, {"t": 4.0, "real": False}, {"t": 6.0, "real": True}], "cortes_no_detectados": [{"t": 8.0}]}, open(td / "v.json", "w"))
    json.dump({"capas": {"planos": {"datos": {"cortes": [{"t": 2.1, "fuentes": ["scenedetect", "analizar_reel"]}, {"t": 4.0, "fuentes": ["scenedetect"]}]}}}}, open(td / "m.json", "w"))
    r = subprocess.run([sys.executable, str(RAIZ / "tools/calidad/verdad_cortes.py"), "evaluar", str(td / "v.json"), str(td / "m.json")], capture_output=True, text=True)
    ok(r.returncode == 0 and "reales etiquetados: 3" in r.stdout.replace("cortes reales etiquetados: 3", "reales etiquetados: 3") and "scenedetect: detecta 2, acierta 1 (precisión 50%), cubre 1 de 3" in r.stdout, "evaluar: precisión y cobertura " + r.stdout[-200:])
# cambios visuales: un recuadro que entra y sale sobre un fondo estable se detecta; un fondo estático no da eventos
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td); reel = td / "caja.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=gray:size=320x240:rate=10:duration=6,drawbox=x=40:y=60:w=120:h=90:color=red:t=fill:enable='between(t,2,4)'", "-pix_fmt", "yuv420p", str(reel)])
    ev = M.eventos_cambio(M.serie_cambios(reel), 10); ts = [e["t"] for e in ev]
    ok(any(abs(t - 2.0) <= 0.2 for t in ts) and any(abs(t - 4.0) <= 0.2 for t in ts), "recuadro que entra y sale: eventos en 2 s y 4 s, hay " + str(ts))
    est = td / "fijo.mp4"; subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=gray:size=320x240:rate=10:duration=4", "-pix_fmt", "yuv420p", str(est)])
    ok(M.eventos_cambio(M.serie_cambios(est), 10) == [], "fondo fijo: sin eventos")
# subtítulos: palabras de una en una a 0.65 de la altura se miden con Vision (se salta sin macOS o sin swift); el texto se dibuja con PIL
if sys.platform == "darwin" and __import__("shutil").which("swift"):
    from PIL import Image, ImageDraw, ImageFont
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td); reel = td / "subs.mp4"; pal = "ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT".split()
        fuente = ImageFont.load_default(size=70); cuadros = []
        for f in range(50):
            im = Image.new("RGB", (540, 960), (48, 48, 48)); w = pal[min(f // 6, 7)]; dr = ImageDraw.Draw(im)
            an = dr.textlength(w, font=fuente); dr.text(((540 - an) / 2, 960 * 0.65 - 35), w, fill=(255, 255, 255), font=fuente); cuadros.append(im.tobytes())
        r = subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "540x960", "-r", "10", "-i", "-", "-pix_fmt", "yuv420p", str(reel)], input=b"".join(cuadros), capture_output=True)
        ok(r.returncode == 0, "ffmpeg crea el reel con texto")
        cs = M.capa_subtitulos({"reel": reel}); d = cs["datos"]
        ok(d and 6 <= d["n_subtitulos"] <= 9, "subtítulos sintéticos: 8 palabras, hay " + str(d and d.get("n_subtitulos")) + str(cs["no_medido"][:1]))
        voz = {"palabras": [[0.6 * i + 0.05, 0.6 * i + 0.4, w] for i, w in enumerate(pal)]}; cv = M.capa_subtitulos({"reel": reel, "transcripcion": voz})
        ok(cv["datos"] and cv["datos"]["filtrado_por_voz"] and cv["datos"]["n_subtitulos"] >= 6, "con voz que coincide se conservan los subtítulos")
        ajena = {"palabras": [[0.6 * i, 0.6 * i + 0.3, w] for i, w in enumerate("zzzz qqqq xxxx jjjj kkkk wwww vvvv bbbb".split())]}; cx = M.capa_subtitulos({"reel": reel, "transcripcion": ajena})
        ok(not cx["datos"], "con voz que no coincide el texto se descarta: " + str(cx["no_medido"][:1]))
        pobre = M.capa_subtitulos({"reel": reel, "transcripcion": {"palabras": [[0.1, 0.4, "xq"]]}})
        ok(pobre["datos"] and not pobre["datos"]["filtrado_por_voz"] and any(x["campo"] == "filtro_por_voz" for x in pobre["no_medido"]), "con una transcripción muy pobre no se filtra y se avisa")
        ok(abs(d["y_centro"] - 0.65) <= 0.05 and d["palabras_por_subtitulo"] == 1.0 and abs(d["dur_mediana_s"] - 0.6) <= 0.2, "subtítulo sintético: altura 0.65, una palabra, 0.6 s: " + str((d["y_centro"], d["palabras_por_subtitulo"], d["dur_mediana_s"])))
# receta v2: parametros.sub se valida y el borrador lo rellena desde medidas
E = cargar("receta_esquema", "tools/receta_esquema.py"); cat = json.load(open(RAIZ / "tools/estudio/catalogo.json")); rec = json.load(open(RAIZ / "tools/estudio/recetas/index.json"))[0]
rec["parametros"] = {"sub": {"palabras": 1, "alto_px": 80, "centro": 0.65}}; ok(E.errores_receta(rec, cat) == [], "parametros.sub válidos: " + str(E.errores_receta(rec, cat)))
for malo in ({"sub": {"palabras": 0}}, {"sub": {"alto_px": -1}}, {"sub": {"centro": 1.5}}, {"sub": {"color": "x"}}, {"titulo": {}}):
    rec["parametros"] = malo; ok(E.errores_receta(rec, cat) != [], "parametros inválidos se rechazan: " + str(malo))
RD = cargar("receta_desde_medidas", "tools/receta_desde_medidas.py")
mm = {"version": 1, "duracion_s": 10, "capas": {"planos": {"datos": {}}, "pausas": {"datos": {}}, "edicion": {"datos": {}}, "colores": {"datos": {}}, "texto": {"datos": {}, "no_medido": []},
     "subtitulos": {"datos": {"n_subtitulos": 9, "palabras_por_subtitulo": 1.4, "alto_px_a_1080": 79, "y_centro": 0.652}}}}
bp = RD.borrador(mm, "x", None, None, E)["parametros"]["sub"]
cat2 = json.load(open(RAIZ / "tools/estudio/catalogo.json"))
eleg, _ = RD.elegir_estilos({"color_texto": "#0523E8", "mayusculas": 0.0, "alto_px_a_1080": 80, "palabras_por_subtitulo": 1.0}, cat2)
ok(eleg[0]["id"] in ("palabra-color", "palabra-pastilla", "palabra-gigante"), "un color azul medido favorece un estilo con control de color: " + str(eleg[:2]))
br = RD.borrador({**mm, "capas": {**mm["capas"], "subtitulos": {"datos": {**mm["capas"]["subtitulos"]["datos"], "color_texto": "#0523E8", "mayusculas": 0.0}}}}, "x", None, None, E)
ok(br["piezas"]["sub"] in ("palabra-color", "palabra-pastilla", "palabra-gigante") and list(br["piezas"]["tlf"].values()) == ["#0523E8"] and E.errores_receta(br, cat2) == [], "el borrador aplica el color medido en el control del estilo: " + str(br["piezas"].get("tlf")) + str(E.errores_receta(br, cat2)))
ok(bp == {"palabras": 1, "alto_px": 79, "centro": 0.652}, "el borrador copia los parámetros de subtítulo medidos: " + str(bp))
# títulos: dos líneas grandes arriba que entran una tras otra y terminan juntas se miden como UN título que entra por líneas; el texto pequeño de abajo no cuenta (solo macOS con swift)
if sys.platform == "darwin" and __import__("shutil").which("swift"):
    from PIL import Image, ImageDraw, ImageFont
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td); reel = td / "tit.mp4"; grande = ImageFont.load_default(size=80); chico = ImageFont.load_default(size=30); cuadros = []
        for f in range(50):
            im = Image.new("RGB", (540, 960), (30, 30, 30)); dr = ImageDraw.Draw(im)
            if f >= 5: dr.text((60, 150), "BIG TITLE", fill=(255, 255, 255), font=grande)
            if f >= 20: dr.text((60, 260), "SECOND LINE", fill=(255, 255, 255), font=grande)
            if f >= 5: dr.text((60, 800), "tiny caption", fill=(200, 200, 200), font=chico)
            cuadros.append(im.tobytes())
        r = subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "540x960", "-r", "10", "-i", "-", "-pix_fmt", "yuv420p", str(reel)], input=b"".join(cuadros), capture_output=True)
        ok(r.returncode == 0, "ffmpeg crea el reel con títulos")
        ct = M.capa_titulos({"reel": reel}); d = ct["datos"]
        gr = [t for t in (d["titulos"] if d else []) if t["lineas"] == 2]
        ok(len(gr) == 1 and gr[0]["entrada"] == "por_lineas", "dos líneas que entran por separado: un título que entra por líneas: " + str(d and [(t["lineas"], t["entrada"], t["texto"]) for t in d["titulos"]]))
        ok(abs(gr[0]["t"] - 0.5) <= 0.3 and gr[0]["y_centro"] < 0.4 and gr[0]["alto_linea_px_a_1080"] > 80, "el título empieza hacia 0.5 s, está arriba y es grande: " + str((gr[0]["t"], gr[0]["y_centro"], gr[0]["alto_linea_px_a_1080"])))
# receta: parametros.title se valida; el borrador toma el gancho y propone un título según cómo entra
rec["parametros"] = {"title": {"alto_px": 120, "centro": 0.44, "entrada": "por_lineas", "lineas": 5}}; ok(E.errores_receta(rec, cat) == [], "parametros.title válidos: " + str(E.errores_receta(rec, cat)))
for malo in ({"title": {"entrada": "volando"}}, {"title": {"lineas": 0}}, {"title": {"centro": 2}}):
    rec["parametros"] = malo; ok(E.errores_receta(rec, cat) != [], "parametros.title inválidos se rechazan: " + str(malo))
tit = {"datos": {"titulos": [{"t": 0.1, "fin": 3.7, "dur_s": 3.6, "lineas": 5, "alto_linea_px_a_1080": 121, "y_centro": 0.443, "entrada": "por_lineas"}, {"t": 9.0, "fin": 10.0, "dur_s": 1.0, "lineas": 1, "alto_linea_px_a_1080": 90, "y_centro": 0.5, "entrada": "de_golpe"}]}}
ok(RD.gancho(tit["datos"])["t"] == 0.1 and RD.gancho({"titulos": [{"t": 5.0, "dur_s": 2.0}]}) is None, "el gancho es el título que empieza antes de 2 s y dura 1 s o más")
et, ct = RD.elegir_titulos(RD.gancho(tit["datos"]), cat2); ok(et and all(cat2["piezas"]["title"][[p["id"] for p in cat2["piezas"]["title"]].index(x["id"])]["calibracion"]["entrada"] == "por_lineas" for x in et[:2]), "una entrada por líneas favorece estilos que entran por líneas: " + str(et[:3]))
bt = RD.borrador({**mm, "capas": {**mm["capas"], "titulos": tit}}, "x", None, None, E)
ok(bt["piezas"]["title"] == et[0]["id"] and bt["parametros"]["title"] == {"alto_px": 121, "centro": 0.443, "entrada": "por_lineas", "lineas": 5} and E.errores_receta(bt, cat2) == [], "el borrador trae título propuesto y parametros.title válidos: " + str(E.errores_receta(bt, cat2)))
# tipos de unión sobre pares sintéticos de ffmpeg (xfade); wipe cae en 'disuelto' (no hay 'cortina' en el vocabulario)
with tempfile.TemporaryDirectory() as d:
    esperado = {"fade": "disuelto", "slideleft": "empuje", "slideup": "empuje", "fadewhite": "destello", "fadeblack": "destello"}
    for tr, tipo in esperado.items():
        f = pathlib.Path(d) / f"{tr}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=270x480:r=30:d=2", "-f", "lavfi", "-i", "mandelbrot=s=270x480:r=30", "-filter_complex",
                        f"[0]format=yuv420p[a];[1]trim=duration=2,setpts=PTS-STARTPTS,format=yuv420p[b];[a][b]xfade=transition={tr}:duration=0.5:offset=1.5", "-t", "2", str(f)], check=True)
        ok(M.tipos_union(f, [1.75])[0][0] == tipo, f"unión {tr} -> {tipo}")
    f = pathlib.Path(d) / "seco.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=270x480:r=30:d=1.5", "-f", "lavfi", "-i", "mandelbrot=s=270x480:r=30", "-filter_complex",
                    "[1]trim=duration=0.5,setpts=PTS-STARTPTS[b];[0][b]concat=n=2:v=1:a=0", str(f)], check=True)
    ok(M.tipos_union(f, [1.5])[0][0] == "corte_seco", "unión corte seco")
    ok(M.tipos_union(f, [0.0, 99.0])[0][0] is None and M.tipos_union(f, [0.0, 99.0])[1][0] is None, "fuera de rango queda sin tipo")
# propuesta de la pieza trans desde el tipo de unión
def _u(*tipos): return [{"tipo_union": {"valor": v, "detalle": d} if v else {"valor": None}} for v, d in tipos]
ok(RD.elegir_union(_u(("corte_seco", None), ("disuelto", None))) is None, "con menos de 3 uniones medidas no se propone trans")
ok(RD.elegir_union(_u(("corte_seco", None)) * 5)["id"] == "corte-limpio", "solo cortes secos propone corte-limpio")
ok(RD.elegir_union(_u(*[("corte_seco", None)] * 4 + [("empuje", "vertical")] * 2))["id"] == "empuje-abajo", "una firma de empuje vertical sobre 25 % propone empuje-abajo")
ok(RD.elegir_union(_u(*[("destello", "blanco")] * 2 + [("corte_seco", None)] * 3))["id"] == "flash-through-white", "destello blanco propone flash")
ok(RD.elegir_union(_u(*[("disuelto", None)] * 5 + [(None, None)]))["id"] == "fade-through" and RD.elegir_union(_u(*[("corte_seco", None)] * 9 + [("disuelto", None)]))["id"] == "corte-limpio", "una unión rara entre muchos cortes no es la firma")
# la verdad de subtítulos y títulos mide como el flujo real: usa el palabras.json del reel (filtro por voz)
VS = cargar("verdad_subtitulos", "tools/calidad/verdad_subtitulos.py")
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); (d / "r.mp4").write_bytes(b""); ok(VS.cargar_voz(d / "r.mp4") is None, "sin palabras.json no hay transcripción")
    (d / "r").mkdir(); (d / "r" / "palabras.json").write_text('{"palabras": [[0, 1, "hola"]]}'); ok(VS.cargar_voz(d / "r.mp4")["palabras"][0][2] == "hola", "se usa el palabras.json junto al reel")
print(f"ok {n} comprobaciones")
