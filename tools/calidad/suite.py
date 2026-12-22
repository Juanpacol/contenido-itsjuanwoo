#!/usr/bin/env python3
"""Suite de salud del sistema: corre TODAS las comprobaciones automáticas y dice si algo se rompió. No toca ningún video tuyo.
Uso: python3 tools/calidad/suite.py [--rapida] [--sin-videos] [--actualizar-base]
  --sin-videos        para espacios de trabajo sin la carpeta videos/ (agentes de apoyo): omite lo que necesita tus videos (notas con alcance, anti-parpadeo, casos de calidad); el resto corre igual
  --rapida            salta la prueba de punta a punta y los casos de calidad (solo sintaxis, anti-parpadeo, marcas y catálogo)
  --actualizar-base   guarda las cifras actuales de los casos como línea base (hacerlo solo cuando se verificó que están bien)
Comprueba: sintaxis de todo · prueba del sistema de punta a punta (video.sh con render en un proyecto aparte) · validar del catálogo ·
           anti-parpadeo de los 20 estilos · casos de calidad contra su línea base (regresiones) · resolución de marcas del reel · reglas de edición.
Sale con código 1 si algo falla. Tarda ~3 min y solo gasta cómputo local."""
import glob, json, os, re, socket, subprocess, sys, time

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(RAIZ)
BASE_F = "tools/calidad/linea-base.json"
RAPIDA = "--rapida" in sys.argv; ACTUALIZAR = "--actualizar-base" in sys.argv; SIN_VIDEOS = "--sin-videos" in sys.argv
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
    # 2b-bis) formato de receta v2: esquema, migración, conservación, receta_propia, reglas medibles y zona segura (corre también con --rapida y --sin-videos)
    rc, out = ejecutar([sys.executable, "tools/calidad/prueba_receta.py"])
    registrar("recetas v2: esquema, migración, receta propia, reglas medibles y zona segura", rc == 0, "" if rc == 0 else next((l for l in out.split("\n") if l.startswith("FALLA")), out.strip().split("\n")[-1])[:110])
    rc, out = ejecutar([sys.executable, "tools/receta_esquema.py", "validar"])
    registrar("recetas de referentes y propias cumplen el formato v2", rc == 0, out.strip().split("\n")[-1][:90])
    # 2b-ter) medidas.json por capas: cruces, pausas, origen e intermedios (reel sintético, sin red; corre también con --rapida y --sin-videos)
    rc, out = ejecutar([sys.executable, "tools/calidad/prueba_medidas.py"])
    registrar("medidas.json por capas: cruces, pausas, origen, intermedios y scripts importables", rc == 0, "" if rc == 0 else next((l for l in out.split("\n") if l.startswith("FALLA")), out.strip().split("\n")[-1])[:110])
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
    # 2d) medidor de audio: cifras correctas con señales de nivel conocido y propuesta sin tocar el audio
    try:
        import importlib.util
        sp = importlib.util.spec_from_file_location("am", "tools/audio_medir.py"); am = importlib.util.module_from_spec(sp); sp.loader.exec_module(am)
        with tempfile.TemporaryDirectory() as td:
            def gen(nombre, *args):
                subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-c:a", "pcm_s16le", f"{td}/{nombre}.wav"], check=True)
            gen("fuerte", "-f", "lavfi", "-i", "sine=frequency=1000:duration=6", "-af", "volume=12.06dB")
            gen("bajo", "-f", "lavfi", "-i", "sine=frequency=1000:duration=6", "-af", "volume=-20dB")
            gen("recorte", "-f", "lavfi", "-i", "sine=frequency=1000:duration=6", "-af", "volume=30dB")
            gen("ruido", "-f", "lavfi", "-i", "anoisesrc=d=6:c=white:a=0.004")
            gen("voz", "-f", "lavfi", "-i", "sine=frequency=800:duration=6", "-f", "lavfi", "-i", "anoisesrc=d=6:c=white:a=0.004", "-filter_complex", "[0]volume=-2dB,volume='if(lt(mod(t,1),0.5),1,0)':eval=frame[v];[v][1]amix=inputs=2:normalize=0")
            gen("silencio", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "3")
            M = {n: am.medir(f"{td}/{n}.wav") for n in ("fuerte", "bajo", "recorte", "ruido", "voz", "silencio")}; C = am.CFG0
            av = lambda n: " ".join(am.veredicto(M[n], C))
            checks = {"sonoridad de un tono a −6 dB ≈ −9,1 LUFS y pico −6": abs(M["fuerte"]["lufs"] + 9.07) < 0.5 and abs(M["fuerte"]["pico_real_dbtp"] + 6.0) < 0.4 and "muy fuerte" in av("fuerte"),
                      "tono bajo: −41 LUFS, aviso y ganancia ≈ +25 dB": abs(M["bajo"]["lufs"] + 41.1) < 0.5 and "muy bajo" in av("bajo") and abs(am.propuesta(M["bajo"], C)["ganancia_db"] - 25.1) < 0.7,
                      "señal recortada se marca": "recorte" in av("recorte"),
                      "piso de ruido de la mezcla ≈ el del ruido solo (±3 dB) y relación ≥ 25 dB": M["voz"]["ruido_dbfs"] is not None and abs(M["voz"]["ruido_dbfs"] - M["ruido"]["voz_dbfs"]) <= 3 and M["voz"]["relacion_db"] >= 25,
                      "señal continua no inventa un ruido de fondo": M["fuerte"]["ruido_dbfs"] is None,
                      "un clip en silencio total no rompe el medidor y se avisa": bool(M["silencio"].get("silencio")) and "silencio" in av("silencio")}
            malos = [k for k, v in checks.items() if not v]
            registrar("medidor de audio: sonoridad, pico, recorte y ruido con señales de nivel conocido", not malos, "; ".join(malos)[:150])
        if os.path.isdir("videos/prueba-sistema/assets/clips-cortados") or os.path.isdir("videos/prueba-sistema/assets/clips"):
            import hashlib
            fs = am.clips_de("prueba-sistema"); h0 = [hashlib.sha256(open(f, "rb").read()).hexdigest() for f in fs]
            subprocess.run(["rm", "-rf", "videos/prueba-sistema/audio-pulido"])
            rc, out = ejecutar([sys.executable, "tools/audio_medir.py", "prueba-sistema", "--json"]); sin_copia = not os.path.exists("videos/prueba-sistema/audio-pulido")
            rc2, out2 = ejecutar([sys.executable, "tools/audio_medir.py", "prueba-sistema", "--copia-prueba", "--json"])
            wavs = glob.glob("videos/prueba-sistema/audio-pulido/*.wav"); lu = am.medir(wavs[0])["lufs"] if wavs else None
            h1 = [hashlib.sha256(open(f, "rb").read()).hexdigest() for f in fs]
            ok2 = rc == 0 and rc2 == 0 and sin_copia and wavs and lu is not None and abs(lu + 16.0) < 3.0 and h0 == h1
            registrar("audio: medir no escribe nada, la copia de prueba llega a ≈ −16 LUFS y el clip original queda intacto", bool(ok2), "" if ok2 else f"copia={bool(wavs)}, LUFS copia={lu}, clip intacto={h0 == h1}")
    except Exception as e: registrar("medidor de audio", False, str(e)[:110])
    # 2e) revisiones por tiempo: ubica bien el clip y la frase, separa subtítulo de título, rechaza tiempos mal escritos y no escribe nada
    try:
        import hashlib
        sp = importlib.util.spec_from_file_location("rv", "tools/revisiones.py"); rv = importlib.util.module_from_spec(sp); sp.loader.exec_module(rv)
        datos = {"clips": [{"id": "a", "start": 0.0, "dur": 10.0}, {"id": "b", "start": 10.0, "dur": 10.0}], "total": 20.0,
                 "words": [[1.0, 1.4, "hola"], [1.5, 1.9, "mundo"], [12.0, 12.4, "adiós"]]}
        u = rv.ubicar(datos, {"sub": "x"}, 12.2); u2 = rv.ubicar(datos, {}, 25.0); u3 = rv.ubicar(datos, {}, 1.2)
        areas = lambda n: [d for rx, d, _ in rv.AREAS if re.search(rx, n, re.I)]
        try: rv.tiempo("9:99"); malo = False
        except ValueError: malo = True
        f = "videos/cv-v2/estudio-seleccion.json"; h0 = hashlib.sha256(open(f, "rb").read()).hexdigest() if os.path.exists(f) else ""
        subprocess.run([sys.executable, "tools/revisiones.py", "cv-v2", "0:12 el subtítulo tapa la cara"], capture_output=True, text=True)
        solo = (hashlib.sha256(open(f, "rb").read()).hexdigest() if os.path.exists(f) else "") == h0
        c = {"clip y tiempo local": u["clip"] == "b" and abs(u["t_en_clip"] - 2.2) < .01 and u["palabra"] == "adiós",
             "fuera del video": "error" in u2, "frase cercana": "hola" in u3["frase"] and "mundo" in u3["frase"],
             "subtítulo no cuenta como título": len(areas("el subtítulo tapa")) == 1 and "Subtítulos" in areas("el subtítulo tapa")[0],
             "título sí": any("Títulos" in d for d in areas("el título es largo")), "9:99 rechazado": malo, "no escribe": solo}
        malos = [k for k, v in c.items() if not v]
        registrar("revisiones por tiempo: ubica clip y frase, separa subtítulo de título, rechaza tiempos mal escritos, solo lee", not malos, "; ".join(malos))
    except Exception as e: registrar("revisiones por tiempo", False, str(e)[:110])
    # 2f) ingestar toma: copia, proxy y datos con los tiempos corridos; rechaza lo que no es video; si falla a medias limpia lo copiado
    try:
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=duration=3:size=320x568:rate=25", "-f", "lavfi", "-i", "sine=frequency=440:duration=3", "-c:v", "libx264", "-c:a", "aac", "-shortest", f"{td}/t.mp4"], check=True)
            open(f"{td}/falso.mp4", "w").write("no es video"); open(f"{td}/x.txt", "w").write("x"); os.makedirs(f"{td}/p")
            ing = lambda *x: subprocess.run([sys.executable, "tools/ingestar_toma.py", f"{td}/p", *x], capture_output=True, text=True)
            r1 = ing(f"{td}/t.mp4", "--nombre", "Uno Ñandú", "--sin-transcribir"); r2 = ing(f"{td}/t.mp4", "--sin-transcribir")
            d = json.load(open(f"{td}/p/estudio-data.json")); ids = [c["id"] for c in d["clips"]]; ant = open(f"{td}/p/estudio-data.json").read()
            malos = [ing(f"{td}/falso.mp4", "--sin-transcribir"), ing(f"{td}/x.txt", "--sin-transcribir"), ing(f"{td}/no-existe.mp4", "--sin-transcribir")]
            fallo = ing(f"{td}/t.mp4", "--idioma", "zz"); sobran = [f for f in os.listdir(f"{td}/p/assets/clips") if "tomas-sobran" in f]
            c = {"dos tomas con id limpio y consecutivo": r1.returncode == 0 and r2.returncode == 0 and ids == ["01-uno-nandu", "02-t"],
                 "tiempos corridos (segunda empieza donde termina la primera)": abs(d["clips"][1]["start"] - d["clips"][0]["dur"]) < .01 and abs(d["total"] - sum(x["dur"] for x in d["clips"])) < .01,
                 "archivos copiados y proxy creados": all(os.path.exists(f"{td}/p/assets/{k}/{i}.{e}") for i in ids for k, e in (("clips", "mov"), ("proxy", "mp4"))),
                 "rechaza falso, extensión y archivo inexistente": all(m.returncode != 0 for m in malos),
                 "transcripción fallida no deja nada a medias": fallo.returncode != 0 and sorted(os.listdir(f"{td}/p/assets/clips")) == ["01-uno-nandu.mov", "02-t.mov"] and open(f"{td}/p/estudio-data.json").read() == ant}
            malos_ = [k for k, v in c.items() if not v]
            registrar("ingestar toma: ids, tiempos corridos, rechazos y limpieza si falla", not malos_, "; ".join(malos_)[:160])
    except Exception as e: registrar("ingestar toma", False, str(e)[:110])
    # 2g) subir archivos al Estudio: protecciones del servidor, las tres rutas y la zona de soltar en Chrome
    srv2, d2 = None, "videos/zz-suite-subida"
    try:
        import urllib.request, urllib.error, shutil
        shutil.rmtree(d2, ignore_errors=True); os.makedirs(d2)
        for n, o in (("server.py", "../../tools/estudio/server.py"), ("estudio.html", "../../tools/estudio/estudio.html")): os.symlink(o, f"{d2}/{n}")
        open(f"{d2}/estudio-data.json", "w").write('{"clips":[],"words":[],"total":0}')
        pt = puerto_libre(); srv2 = subprocess.Popen([sys.executable, "server.py", str(pt)], cwd=d2, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.5)
        B = f"http://127.0.0.1:{pt}"
        def post(q, data, h="si", cl=None):
            r = urllib.request.Request(f"{B}/api/subir?{q}", data=data, method="POST", headers={"Origin": B} if h == "si" else ({"Origin": h} if h else {}))
            if cl: r.add_header("Content-Length", str(cl))
            try:
                with urllib.request.urlopen(r, timeout=60) as x: return x.status, x.read().decode()
            except urllib.error.HTTPError as e: return e.code, ""
        png = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=red:s=64x64", "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=duration=2:size=320x568:rate=25", "-f", "lavfi", "-i", "sine=frequency=440:duration=2", "-c:v", "libx264", "-c:a", "aac", "-shortest", f"{d2}/v.mp4"], check=True)
        vid = open(f"{d2}/v.mp4", "rb").read()
        a1, a2 = post("destino=recurso&nombre=Mi%20Captura.png", png), post("destino=recurso&nombre=Mi%20Captura.png", png)
        raiz = sorted(os.listdir(f"{d2}/assets/recursos"))
        trav = post("destino=recurso&nombre=..%2F..%2Fescapa.png", png)
        ref = post("destino=referencia&nombre=ZZ-suite-ref.mp4", vid); t1 = post("destino=toma&nombre=Primera.mp4", vid); t2 = post("destino=toma&nombre=Segunda.mp4", vid)
        for _ in range(60):
            e = json.load(urllib.request.urlopen(B + "/api/subida"))
            if not e["corriendo"]: break
            time.sleep(0.5)
        dd = json.load(open(f"{d2}/estudio-data.json")) if os.path.exists(f"{d2}/estudio-data.json") else {}
        ui = subprocess.run(["node", "tools/calidad/subir.mjs", str(pt)], capture_output=True, text=True, timeout=120)
        c = {"imagen real se guarda y la repetida no pisa": a1[0] == 200 and a2[0] == 200 and raiz[:2] == ["mi-captura-2.png", "mi-captura.png"],
             "texto disfrazado de .png, extensión y destino inválidos se rechazan": post("destino=recurso&nombre=f.png", b"no soy imagen")[0] == 415 and post("destino=recurso&nombre=a.exe", png)[0] == 415 and post("destino=../x&nombre=a.png", png)[0] == 400,
             "sin Origin o con Origin ajeno: 403": post("destino=recurso&nombre=a.png", png, h=None)[0] == 403 and post("destino=recurso&nombre=a.png", png, h="http://evil.example")[0] == 403,
             "tamaño por encima del tope: 413": post("destino=recurso&nombre=g.png", b"x", cl=26 * 1024 * 1024)[0] == 413,
             "el nombre con ../ no sale de la carpeta": trav[0] == 200 and not os.path.exists("videos/escapa.png") and not os.path.exists(f"{d2}/escapa.png"),
             "referencia va a referencias/": ref[0] == 200 and os.path.exists("referencias/zz-suite-ref.mp4"),
             "toma: se transcribe sola, una a la vez, y no deja copias en .subidas": t1[0] == 200 and t2[0] == 409 and e.get("codigo") == 0 and len(dd.get("clips", [])) == 1 and not os.listdir(f"{d2}/.subidas"),
             "zona de soltar en Chrome (aparece, guarda, rechaza falsos)": ui.returncode == 0}
        malos = [k for k, v in c.items() if not v]
        registrar("subir archivos: protecciones, tres destinos y zona de soltar", not malos, "; ".join(malos)[:170])
    except Exception as e: registrar("subir archivos", False, str(e)[:110])
    finally:
        if srv2: srv2.terminate()
        time.sleep(0.3); shutil.rmtree(d2, ignore_errors=True)
        for f in glob.glob("referencias/zz-suite-*"): os.remove(f)
    # 2h) barra de edición: imán a palabras, arrastre, etiqueta, zoom y fotograma con eventos simulados en Chrome
    srv3, d3 = None, "videos/zz-suite-linea"
    try:
        import shutil
        shutil.rmtree(d3, ignore_errors=True); os.makedirs(d3)
        for n, o in (("server.py", "../../tools/estudio/server.py"), ("estudio.html", "../../tools/estudio/estudio.html")): os.symlink(o, f"{d3}/{n}")
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=duration=10:size=320x568:rate=30", "-f", "lavfi", "-i", "sine=frequency=440:duration=10", "-c:v", "libx264", "-c:a", "aac", "-shortest", f"{td}/l.mp4"], check=True)
            for nom in ("prueba", "segunda"): subprocess.run([sys.executable, "tools/ingestar_toma.py", d3, f"{td}/l.mp4", "--nombre", nom, "--sin-transcribir"], capture_output=True, text=True, check=True)
        dd = json.load(open(f"{d3}/estudio-data.json")); dd["words"] = [[2.0, 2.4, "hola"], [2.5, 2.9, "mundo"], [6.0, 6.5, "adiós"]]; json.dump(dd, open(f"{d3}/estudio-data.json", "w"))
        pl = puerto_libre(); srv3 = subprocess.Popen([sys.executable, "server.py", str(pl)], cwd=d3, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.5)
        r = subprocess.run(["node", "tools/calidad/linea.mjs", str(pl)], capture_output=True, text=True, timeout=120)
        registrar("barra de edición: imán, arrastre, etiqueta, zoom, fotograma y cortes (ajuste a palabras, devolver, deshacer, guardar)", r.returncode == 0, (r.stdout or r.stderr)[-170:] if r.returncode else "")
    except Exception as e: registrar("barra de edición", False, str(e)[:110])
    finally:
        if srv3: srv3.terminate()
        time.sleep(0.3); shutil.rmtree(d3, ignore_errors=True)
    # 2i) notas con alcance: guardar, listar, borrar, que reglas.py las muestre solo donde corresponde y que no toquen archivos reales
    if SIN_VIDEOS: registrar("notas con alcance: guardar, listar/borrar, reglas.py las aplica donde toca", True, "omitida: --sin-videos")
    else:
        try:
            import hashlib
            with tempfile.TemporaryDirectory() as td:
                env = {**os.environ, "NOTAS_ARCHIVO": f"{td}/n.json", "CORRECCIONES_ARCHIVO": f"{td}/c.md"}; open(f"{td}/c.md", "w").write("| Fecha | Video |\n|---|---|\n| 2026-01-01 | x | y | z | No |")
                rv = lambda *x: subprocess.run([sys.executable, "tools/revisiones.py", "cv-v2", *x], capture_output=True, text=True, env=env)
                rg = lambda v: subprocess.run([sys.executable, "tools/calidad/reglas.py", v, "--json"], capture_output=True, text=True, env=env)
                reales = ["tools/estudio/notas.json", "knowledge/correcciones.md"]; h0 = [hashlib.sha256(open(f, "rb").read()).hexdigest() if os.path.exists(f) else "" for f in reales]
                solo = rv("0:12 el subtítulo tapa la cara"); sin_escribir = not os.path.exists(f"{td}/n.json")
                p = rv("0:12 el subtítulo tapa la cara", "--guardar", "--alcance", "perfil"); v = rv("1:05 sobra una pausa", "--guardar", "--alcance", "video"); pz = rv("0:30 el subtítulo es muy grande", "--guardar", "--alcance", "pieza")
                amb = rv("0:30 texto sin tema", "--guardar", "--alcance", "pieza"); L = json.load(open(f"{td}/n.json"))
                casos = lambda v_: next((x["casos"] for x in json.loads(rg(v_).stdout) if x["id"] == "notas-guardadas"), [])
                en_cv, en_otro = casos("cv-v2"), casos("prueba-sistema") if os.path.isdir("videos/prueba-sistema") else None
                pid = [n["id"] for n in L if n["alcance"] == "perfil"][0]; bor = subprocess.run([sys.executable, "tools/revisiones.py", "--borrar", pid], capture_output=True, text=True, env=env)
                c = {"sin --guardar no escribe nada": solo.returncode == 0 and sin_escribir,
                     "guarda perfil, video y pieza (pieza = la activa en esa selección)": all(x.returncode == 0 for x in (p, v, pz)) and [n["alcance"] for n in L] == ["perfil", "video", "pieza"] and L[2]["pieza"] == "palabra-pastilla",
                     "pieza ambigua se rechaza pidiendo --pieza": amb.returncode != 0 and "--pieza" in amb.stdout and len(L) == 3,
                     "perfil agrega fila a correcciones.md": open(f"{td}/c.md").read().rstrip().endswith("se muestra en reglas.py |") and open(f"{td}/c.md").read().count("\n") >= 4,
                     "reglas.py muestra las 3 en cv-v2": len(en_cv) == 3,
                     "en otro video solo la de perfil": en_otro is None or len(en_otro) == 1,
                     "borrar quita la nota y reglas.py ya no la muestra": bor.returncode == 0 and len(casos("cv-v2")) == 2,
                     "no toca notas.json ni correcciones.md reales": h0 == [hashlib.sha256(open(f, "rb").read()).hexdigest() if os.path.exists(f) else "" for f in reales]}
                malos = [k for k, ok in c.items() if not ok]
                registrar("notas con alcance: guardar, listar/borrar, reglas.py las aplica donde toca", not malos, "; ".join(malos)[:170])
        except Exception as e: registrar("notas con alcance", False, str(e)[:110])
    # 2j) etapa 4: cambios visuales por minuto (cuenta exacta, sin contar recortes de borde) y sonoridad por plataforma
    try:
        sp = importlib.util.spec_from_file_location("rg", "tools/calidad/reglas.py"); rg = importlib.util.module_from_spec(sp); sp.loader.exec_module(rg)
        bake = {"total": 13.0, "titles": [{"a": 1.0}], "cvw": [{"a": 6.0}], "trans": [8.0, 13.0, 0.0], "clips": [{"id": "a", "start": 0.0, "dur": 8.0}, {"id": "b", "start": 8.0, "dur": 5.0}]}
        ev, tot = rg.eventos_visuales(bake, {"clips": {"a": {"quitar": [[0, 0.5], [3, 4], [9.5, 10]]}}})
        c = {"eventos: título 1 s, salto en 2,5 s (3 s menos 0,5 s ya quitado), CV 6 s, transición 8 s": [(round(t, 2), k) for t, k in ev] == [(1.0, "título"), (2.5, "salto de corte"), (6.0, "CV en pantalla"), (8.0, "transición")],
             "los recortes de borde de un clip no cuentan como salto": sum(1 for _, k in ev if k == "salto de corte") == 1}
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=1000:duration=4", "-af", "volume=-20dB", "-c:a", "pcm_s16le", f"{td}/t.wav"], check=True)
            ap = lambda *x: subprocess.run([sys.executable, "tools/audio_medir.py", "--archivo", f"{td}/t.wav", "--json", *x], capture_output=True, text=True)
            g = lambda r: json.loads(r.stdout)[0]["propuesta"]["ganancia_db"]
            base, ig, tk = ap(), ap("--plataforma", "instagram"), ap("--plataforma", "tiktok")
            c["sin --plataforma el objetivo sigue en −16 (+25,1 dB)"] = abs(g(base) - 25.1) < 0.7
            c["--plataforma instagram usa −14 (+27,1 dB)"] = abs(g(ig) - 27.1) < 0.7
            c["plataforma sin cifra se rechaza sin inventar"] = tk.returncode != 0 and "Disponibles" in (tk.stderr + tk.stdout)
        malos = [k for k, ok in c.items() if not ok]
        registrar("etapa 4: cambios visuales por minuto y sonoridad por plataforma", not malos, "; ".join(malos)[:170])
    except Exception as e: registrar("etapa 4 medidas", False, str(e)[:110])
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
            # los stickers y el encogimiento que eliges en el Estudio tienen que llegar al render (los stickers no llegaban)
            sf = "videos/prueba-sistema/estudio-seleccion.json"
            try:
                json.dump({"stk": "rebote", "face": ["encogimiento"]}, open(sf, "w"))
                rc, out = ejecutar(["sh", "tools/video.sh", "prueba-sistema", "--sin-render"], 300)
                h = open("videos/prueba-sistema/render/index.html", encoding="utf-8").read() if os.path.exists("videos/prueba-sistema/render/index.html") else ""
                registrar("al render llegan los stickers (rebote) y el encogimiento", rc == 0 and h.count('class="clip stk"') >= 1 and "📅" in h and 'tl.set("#inner",{scale:0.78}' in h and 'tl.set("#inner",{scale:0.64}' in h, "" if rc == 0 else out.strip().split("\n")[-1][:110])
            finally:
                if os.path.exists(sf): os.remove(sf)
        else: registrar("prueba de punta a punta", True, "omitida: falta referencias/ref-DzV8EyqJu.mp4")
    # 5) servidor para las pruebas de página: anti-parpadeo
    if SIN_VIDEOS: registrar("anti-parpadeo de los estilos de subtítulo", True, "omitida: --sin-videos")
    else:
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
    # 5b) adaptación de las recetas en el navegador (proyecto sintético fuera de videos/); necesita Chrome, por eso no corre con --rapida
    if RAPIDA: registrar("adaptación de las recetas v2 en el navegador", True, "omitida: --rapida")
    else:
        rc, out = ejecutar(["node", "tools/calidad/adaptacion_receta.mjs"], 400)
        registrar("adaptación de las recetas v2 en el navegador (6 recetas, 3 escenarios)", rc == 0 and "todo en orden" in out, "" if rc == 0 else (next((l for l in out.split("\n") if l.startswith("FALLA") or l.startswith("adaptacion_receta")), out.strip().split("\n")[-1]))[:110])
    # 5c) subtítulos con parámetros: cada estilo calibrado, escala y centro pedidos se cumplen y una receta con parametros.sub se aplica (Chrome y macOS con swift; no corre con --rapida)
    if RAPIDA: registrar("subtítulos con parámetros (escala, centro, palabras) medidos en el navegador", True, "omitida: --rapida")
    else:
        rc, out = ejecutar(["node", "tools/calidad/calibrar_subtitulos.mjs", "--verificar"], 400)
        registrar("subtítulos con parámetros (escala, centro, palabras) medidos en el navegador", rc == 0 and ("omitido" in out or "receta con parametros.sub" in out), "" if rc == 0 else next((l for l in out.split("\n") if "FALLA" in l), out.strip().split("\n")[-1])[:110])
    # 5d) capturas de la interfaz del Estudio: las 9 pestañas cargan sin errores de consola y salen estables (no corre con --rapida)
    if RAPIDA: registrar("capturas de la interfaz del Estudio (una por pestaña)", True, "omitida: --rapida")
    else:
        rc, out = ejecutar(["node", "tools/calidad/captura_estudio.mjs", "--verificar"], 300)
        registrar("capturas de la interfaz del Estudio (una por pestaña)", rc == 0 and "estables en dos tomas" in out, "" if rc == 0 else out[-300:])
    # 6) casos de calidad contra la línea base
    if not RAPIDA and not SIN_VIDEOS:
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
