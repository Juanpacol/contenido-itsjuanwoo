#!/usr/bin/env python3
"""Suite de salud del sistema: corre TODAS las comprobaciones automáticas y dice si algo se rompió. No toca ningún video tuyo.
Uso: python3 tools/calidad/suite.py [--rapida] [--actualizar-base]
  --rapida            salta la prueba de punta a punta y los casos de calidad (solo sintaxis, anti-parpadeo, marcas y catálogo)
  --actualizar-base   guarda las cifras actuales de los casos como línea base (hacerlo solo cuando se verificó que están bien)
Comprueba: sintaxis de todo · prueba del sistema de punta a punta (video.sh con render en un proyecto aparte) · validar del catálogo ·
           anti-parpadeo de los 20 estilos · casos de calidad contra su línea base (regresiones) · resolución de marcas del reel · reglas de edición.
Sale con código 1 si algo falla. Tarda ~3 min y solo gasta cómputo local."""
import glob, json, os, re, socket, subprocess, sys, time

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(RAIZ)
BASE_F = "tools/calidad/linea-base.json"
RAPIDA = "--rapida" in sys.argv; ACTUALIZAR = "--actualizar-base" in sys.argv
res = []
try:  # macOS deja 256 archivos abiertos por proceso: la prueba de ráfaga abre cientos de conexiones y fallaría por el cliente, no por el servidor
    import resource
    _s, _h = resource.getrlimit(resource.RLIMIT_NOFILE); resource.setrlimit(resource.RLIMIT_NOFILE, (min(_h, 8192) if _h != resource.RLIM_INFINITY else 8192, _h))
except Exception: pass

def ejecutar(cmd, timeout=600):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout); return p.returncode, (p.stdout or "") + (p.stderr or "")

def registrar(nombre, ok, detalle=""):
    res.append((nombre, ok, detalle)); print(("  ok    " if ok else "  FALLA ") + nombre + (f" — {detalle}" if detalle else ""), flush=True)

def puerto_libre():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p

def main():
    t0 = time.time(); print("Suite de salud del sistema\n")
    # 1) sintaxis
    malos = []
    for f in glob.glob("tools/estudio/*.js") + glob.glob("tools/**/*.mjs", recursive=True):
        if ejecutar(["node", "--check", f])[0]: malos.append(f)
    for f in glob.glob("tools/**/*.py", recursive=True):
        if ejecutar([sys.executable, "-m", "py_compile", f])[0]: malos.append(f)
    for f in glob.glob("tools/*.sh") + glob.glob("tools/**/*.sh", recursive=True):
        if ejecutar(["sh", "-n", f])[0]: malos.append(f)
    for f in glob.glob("tools/**/__pycache__", recursive=True): subprocess.run(["rm", "-rf", f])
    registrar("sintaxis de js, mjs, py y sh", not malos, ", ".join(malos[:4]))
    # 2) JSON del catálogo y datos
    try:
        for f in ("tools/estudio/catalogo.json", "tools/estudio/reglas-edicion.json", "tools/estudio/estilos-propios.json", "tools/plantillas/tipos.json", "tools/plantillas/lista-de-recursos.json", "tools/laboratorio/ejes.json"): json.load(open(f))
        registrar("archivos JSON del catálogo, reglas, estilos y plantillas", True)
    except Exception as e: registrar("archivos JSON del catálogo, reglas, estilos y plantillas", False, str(e)[:100])
    # 2b) recetas propias: el archivo real es válido y el comando guarda solo estilo, rechaza piezas inexistentes y borra
    rc, out = ejecutar([sys.executable, "tools/receta_propia.py", "validar"])
    registrar("recetas propias: el archivo usa solo piezas del catálogo", rc == 0, out.strip().split("\n")[-1][:90])
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        env = {**os.environ, "RECETAS_PROPIAS_ARCHIVO": td + "/rp.json"}
        ok_sel = {"sub": "palabra-pastilla", "title": "dos-lineas", "trans": "corte-color", "face": ["vignette"], "sfx": ["whoosh"], "tlf": {"ppfondo": "#112233"}, "texts": {"hookM": "CONTENIDO PRIVADO"}, "clipText": {"a": "x"}}
        mal_sel = {**ok_sel, "sub": "no-existe"}
        json.dump(ok_sel, open(td + "/ok.json", "w")); json.dump(mal_sel, open(td + "/mal.json", "w"))
        def cli(*a): p = subprocess.run([sys.executable, "tools/receta_propia.py", *a], capture_output=True, text=True, env=env); return p.returncode
        r1 = cli("guardar", "x", "Prueba", "--archivo", td + "/ok.json"); contenido = open(td + "/rp.json").read() if os.path.exists(td + "/rp.json") else ""
        r2 = cli("guardar", "x", "Mala", "--archivo", td + "/mal.json"); n_tras_mala = len(json.loads(open(td + "/rp.json").read()))
        r3 = cli("borrar", "mia-prueba"); vacio = json.loads(open(td + "/rp.json").read()) == []
        good = r1 == 0 and "CONTENIDO PRIVADO" not in contenido and "clipText" not in contenido and r2 == 1 and n_tras_mala == 1 and r3 == 0 and vacio
        registrar("recetas propias: guarda solo estilo, rechaza piezas que no existen y borra", good, "" if good else f"códigos {r1}/{r2}/{r3}, texto privado guardado: {'CONTENIDO PRIVADO' in contenido}")
    # 2c) propuesta de cortes: encuentra lo que debe, no inventa en texto normal, respeta lo ya cortado y NUNCA escribe cortes.json
    try:
        import importlib.util, hashlib
        sp = importlib.util.spec_from_file_location("pc", "tools/proponer_cortes.py"); pc = importlib.util.module_from_spec(sp); sp.loader.exec_module(pc)
        def W(txt, t0, paso=0.4): return [[round(t0 + i * paso, 3), round(t0 + i * paso + paso - 0.05, 3), w] for i, w in enumerate(txt.split())]
        words = W("hola a todos hoy vamos a ver", 0.5) + W("el sistema de de edición funciona", 5.0) + W("esto es lo que quiero decir", 10.0) + W("esto es lo que quiero decir y listo", 14.0) + W("ahora una pausa larga", 20.0) + W("y seguimos hablando normal", 23.5)
        datos = {"clips": [{"id": "c1", "start": 0.0, "dur": 30.0}], "words": words, "total": 30.0}
        r = pc.proponer(datos, {"clips": {}})["c1"]
        tart = any(abs(p["ini"] - 5.8) < .02 and abs(p["fin"] - 6.2) < .02 and "repetida" in p["motivo"] for p in r)
        toma = any(abs(p["ini"] - 10.0) < .02 and abs(p["fin"] - 14.0) < .02 and "toma" in p["motivo"] for p in r)
        normal = pc.proponer({"clips": [{"id": "c", "start": 0.0, "dur": 10.0}], "words": W("hola a todos hoy vamos a ver como se hace esto", 0.5)}, {"clips": {}})["c"] == []
        ya = not any("palabra repetida" in p["motivo"] for p in pc.proponer(datos, {"clips": {"c1": {"quitar": [[5.8, 6.2]]}}})["c1"])
        f = "videos/cv-v2/cortes.json"; h0 = hashlib.sha256(open(f, "rb").read()).hexdigest() if os.path.exists(f) else ""
        subprocess.run([sys.executable, "tools/proponer_cortes.py", "cv-v2"], capture_output=True, text=True)
        solo_lee = (hashlib.sha256(open(f, "rb").read()).hexdigest() if os.path.exists(f) else "") == h0
        registrar("propuesta de cortes: tartamudeo, toma repetida, texto normal, lo ya cortado y solo-lectura", all([tart, toma, normal, ya, solo_lee]), "" if all([tart, toma, normal, ya, solo_lee]) else f"tartamudeo {tart}, toma {toma}, normal {normal}, ya-cortado {ya}, solo-lee {solo_lee}")
    except Exception as e: registrar("propuesta de cortes", False, str(e)[:100])
    # 3) marcas del reel
    t = "referencias/ref-DzV8EyqJu/transcript.json"
    if os.path.exists(t):
        rc, out = ejecutar([sys.executable, "tools/plantillas/marcas.py", "tools/plantillas/ejemplo-lista-de-recursos.txt", t, "--plantilla", "lista-de-recursos"])
        registrar("resolver marcas del guion de ejemplo (14 de 14 ok)", rc == 0 and out.count("[ok   ]") == 14, f"{out.count('[ok   ]')} ok")
    else: registrar("resolver marcas del guion de ejemplo", True, "omitida: falta la transcripción local del reel")
    # 4) prueba de punta a punta + validar + reglas sobre el proyecto de prueba
    if not RAPIDA:
        if os.path.exists("referencias/ref-DzV8EyqJu.mp4"):
            rc, out = ejecutar(["sh", "tools/calidad/prueba_sistema.sh"], 900)
            registrar("prueba de punta a punta (video.sh con render)", rc == 0 and "PRUEBA OK" in out, "" if rc == 0 else out.strip().split("\n")[-1][:110])
            rc, out = ejecutar([sys.executable, "tools/validar.py", "prueba-sistema"])
            registrar("validar el proyecto de prueba (catálogo y miniaturas, sin avisos)", rc == 0 and "Aviso" not in out, out.strip().split("\n")[-1][:90])
            rc, out = ejecutar([sys.executable, "tools/calidad/reglas.py", "prueba-sistema"])
            registrar("comprobador de reglas de edición corre sin romperse", "Traceback" not in out and "Reglas de edición" in out)
        else: registrar("prueba de punta a punta", True, "omitida: falta referencias/ref-DzV8EyqJu.mp4")
    # 5) servidor para las pruebas de página: anti-parpadeo
    p = puerto_libre()
    srv = subprocess.Popen([sys.executable, "server.py", str(p)], cwd="videos/cv-v2", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try: socket.create_connection(("127.0.0.1", p), 0.2).close(); break
            except OSError: time.sleep(0.1)
        from concurrent.futures import ThreadPoolExecutor
        import urllib.request
        def pedir(i):
            try: urllib.request.urlopen(f"http://127.0.0.1:{p}/_estudio/{['nucleo.js', 'escena.js', 'cuadro.js', 'panel.js', 'catalogo.json'][i % 5]}", timeout=15).read(); return None
            except Exception as e: return str(getattr(e, "reason", e))[:50]
        with ThreadPoolExecutor(max_workers=64) as ex: fallos = [x for x in ex.map(pedir, range(400)) if x]  # 64 conexiones a la vez: más que cualquier carga real del navegador
        registrar("el servidor del Estudio aguanta 400 peticiones con 64 a la vez", not fallos, f"{len(fallos)} fallaron: {sorted(set(fallos))[:2]} (la cola de conexiones se llena y la página carga a medias)" if fallos else "")
        rc, out = ejecutar(["node", "tools/calidad/parpadeo.mjs", str(p)], 400)
        n = out.count("\nok ") + (1 if out.startswith("ok ") else 0)
        registrar("anti-parpadeo de los estilos de subtítulo", rc == 0 and "Sin parpadeo" in out, "" if rc == 0 else out.strip().split("\n")[-1][:100])
    finally: srv.kill()
    # 6) casos de calidad contra la línea base
    if not RAPIDA:
        base = json.load(open(BASE_F)) if os.path.exists(BASE_F) else {}; nueva = {}; reg = []
        for f in sorted(glob.glob("tools/calidad/casos/*.json")):
            nombre = os.path.basename(f)[:-5]
            rc, out = ejecutar([sys.executable, "tools/calidad/comparar.py", nombre], 300)
            m = {k: re.search(rf"^{k}\s+([0-9.]+)\s+([0-9.]+)\s+([+-][0-9.]+)%", out, re.M) for k in ("ancho", "alto_w")}
            if rc or not all(m.values()): reg.append(f"{nombre}: no se pudo medir"); continue
            cifras = {k: float(m[k].group(3)) for k in m}; nueva[nombre] = cifras
            if nombre in base:
                for k, v in cifras.items():
                    if abs(v - base[nombre][k]) > 2.0: reg.append(f"{nombre} {k}: {base[nombre][k]:+.1f} % → {v:+.1f} %")
        if ACTUALIZAR: json.dump(nueva, open(BASE_F, "w"), indent=1); print(f"  (línea base guardada: {len(nueva)} casos)")
        registrar(f"casos de calidad contra su línea base ({len(nueva)} casos)", not reg, "; ".join(reg[:3]) if reg else ("línea base creada ahora" if ACTUALIZAR and not base else ("sin línea base: corre con --actualizar-base" if not base else "")))
    ok = all(o for _, o, _ in res); print(f"\n{'TODO EN ORDEN' if ok else 'HAY FALLAS'} — {sum(o for _, o, _ in res)} de {len(res)} comprobaciones, {time.time() - t0:.0f} s")
    sys.exit(0 if ok else 1)

main()
