# Servidor local del Estudio: sirve la carpeta del video, guarda la selección del video
# en estudio-seleccion.json y las preferencias generales (favoritos y ocultos) en
# tools/estudio/preferencias.json, que comparten todos los videos.
# También: los cortes (cortes.json), el render con tools/video.sh y el estado de cada paso.
import glob, http.server, json, os, re, subprocess, sys, unicodedata, uuid
from urllib.parse import urlparse, parse_qs
AQUI = os.path.dirname(os.path.realpath(__file__))  # tools/estudio
PREFS = os.path.join(AQUI, "preferencias.json")
SONIDOS = os.path.join(AQUI, "sonidos-estado.json")  # veredicto por sonido: {archivo: "aprobado"|"descartado"}; no entra en la huella
os.chdir(os.path.dirname(os.path.abspath(__file__)))  # videos/<slug>
SLUG, RAIZ = os.path.basename(os.getcwd()), os.path.abspath("../..")
LOG = "render/ultimo-proceso.log"
PROC = None


IDEAS = os.path.join(AQUI, "ideas-estado.json")  # decisiones sobre las piezas de referencia, comunes a todos los videos


def referencias():
    """Piezas de cada reel: las descritas en efectos/*.json (tools/efectos.py) y las fichas antiguas (tools/fichas.py)."""
    hechas = json.load(open(IDEAS)) if os.path.exists(IDEAS) else {}
    def clip(reel, carpeta, archivo):
        return f"/ref-clip/{reel}/{carpeta}/{archivo}" if os.path.isfile(os.path.join(RAIZ, "referencias", reel, carpeta, archivo)) else None
    out = []
    for f in sorted(glob.glob(os.path.join(AQUI, "efectos", "*.json"))):
        r = json.load(open(f, encoding="utf-8"))
        piezas = [{**p, "id": f"{r['reel']}:{p['id']}", "clip": clip(r["reel"], "efectos", p["id"] + ".mp4"),
                   "tiempo": f"seg. {p['desde']:g} a {p['hasta']:g}"} for p in r["piezas"]]
        out.append({"fuente": r.get("fuente") or r["reel"], "estilo": r.get("estilo", []), "piezas": piezas})
    for f in sorted(glob.glob(os.path.join(RAIZ, "referencias", "*", "ideas.json"))):
        r = json.load(open(f, encoding="utf-8"))
        piezas = [{"id": i["id"], "nombre": i["categoria"], "categoria": i["categoria"], "clip": clip(r["reel"], "ideas", i["clip"]),
                   "tiempo": f"seg. {i['segundo']:g}", "que_hace": i["describe"]} for i in r["ideas"]]
        out.append({"fuente": r["reel"], "estilo": [], "piezas": piezas})
    for r in out:
        r["video"] = os.path.basename(os.getcwd())  # el Estudio corre dentro de videos/<slug>
        for p in r["piezas"]: p["decision"] = hechas.get(p["id"])
    return out


def mtime(p): return os.path.getmtime(p) if os.path.exists(p) else 0


def estado_render():
    lineas = open(LOG, encoding="utf-8", errors="replace").read().splitlines() if os.path.exists(LOG) else []
    paso = next((l.strip("= ") for l in reversed(lineas) if l.startswith("== ")), "")
    listo = next((l for l in reversed(lineas) if l.startswith("Listo")), "")
    mp4 = listo.split("Listo: videos/" + SLUG + "/", 1)[1].split(" (")[0] if "Listo: videos/" in listo else ""
    corriendo = PROC is not None and PROC.poll() is None
    return {"corriendo": corriendo, "codigo": None if corriendo or PROC is None else PROC.returncode,
            "paso": paso, "cola": lineas[-14:], "mp4": mp4}


def estado():
    D, C = "estudio-data-cortado.json", "cortes.json"
    cortes = "ok" if os.path.exists(D) and mtime(D) >= max(mtime(C), mtime("estudio-data.json")) else ("sin" if not os.path.exists(C) else "pendiente")
    sel = json.load(open("estudio-seleccion.json")) if os.path.exists("estudio-seleccion.json") else {}
    bake = json.load(open("render/bake.json")) if os.path.exists("render/bake.json") else {}
    try:
        h = subprocess.run(["node", "--input-type=module", "-e", f"import {{huella}} from './tools/huella.mjs'; console.log(huella(process.cwd(), {json.dumps(SLUG)}))"],
                           cwd=RAIZ, capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception:
        h = ""
    horneado = "ok" if bake.get("huella") and bake.get("huella") == h else ("sin" if not bake else "viejo")
    mp4s = sorted((m for m in glob.glob("render/renders/*.mp4") if not m.endswith("_ligero.mp4")), key=os.path.getmtime)
    ult = mp4s[-1] if mp4s else ""
    render = "ok" if ult and horneado == "ok" and mtime(ult) >= mtime("render/bake.json") else ("sin" if not ult else "viejo")
    return {"cortes": cortes, "estilo": sel.get("saved", ""), "horneado": horneado, "render": render, "ultimo": ult, "renderizando": estado_render()["corriendo"]}
# ---------- subir archivos al Estudio (arrastrar y soltar) ----------
MB = 1024 * 1024
VIDEO, IMAGEN = {".mov", ".mp4", ".m4v"}, {".png", ".jpg", ".jpeg", ".webp"}
DESTINOS = {"toma": (3072 * MB, VIDEO), "referencia": (3072 * MB, VIDEO), "recurso": (25 * MB, IMAGEN)}  # tope de tamaño y extensiones permitidas
INGESTA, LOG_INGESTA = None, "render/ingesta.log"


def nombre_limpio(n):
    base, ext = os.path.splitext(os.path.basename(n))
    base = unicodedata.normalize("NFD", base.lower()); base = "".join(c for c in base if unicodedata.category(c) != "Mn")
    return (re.sub(r"[^a-z0-9]+", "-", base).strip("-")[:60] or "archivo"), ext.lower()


def libre(carpeta, base, ext):
    """Nombre que no pisa nada: base.ext, base-2.ext, ..."""
    i, n = 1, f"{base}{ext}"
    while os.path.exists(os.path.join(carpeta, n)):
        i += 1; n = f"{base}-{i}{ext}"
    return n


def es_imagen_real(f):  # no se confía en la extensión: se miran los primeros bytes
    c = open(f, "rb").read(12)
    return c.startswith(b"\x89PNG\r\n\x1a\n") or c.startswith(b"\xff\xd8\xff") or (c[:4] == b"RIFF" and c[8:12] == b"WEBP")


def es_video_real(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_type", "-of", "csv=p=0", f], capture_output=True, text=True)
    return "video" in r.stdout


def estado_ingesta():
    corriendo = INGESTA is not None and INGESTA.poll() is None
    cola = open(LOG_INGESTA, encoding="utf-8", errors="replace").read().splitlines()[-6:] if os.path.exists(LOG_INGESTA) else []
    return {"corriendo": corriendo, "codigo": None if corriendo or INGESTA is None else INGESTA.returncode, "cola": cola}


class H(http.server.SimpleHTTPRequestHandler):
    def _json(self, data):
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.path == "/api/video": return self._json(json.dumps(SLUG).encode())  # lo usa inicio.py
        if self.path == "/api/estado": return self._json(json.dumps(estado()).encode())
        if self.path == "/api/render": return self._json(json.dumps(estado_render()).encode())
        if self.path == "/api/subida": return self._json(json.dumps(estado_ingesta()).encode())
        if self.path.startswith("/_estudio/") and ("/" not in self.path[10:] or (self.path[10:].startswith("miniaturas/") and "/" not in self.path[21:] and ".." not in self.path)):  # archivos del Estudio compartidos (tools/estudio) y sus miniaturas
            p = os.path.join(AQUI, self.path[10:].split("?")[0])
            if not os.path.isfile(p): return self.send_error(404)
            self.send_response(200); self.send_header("Content-Type", self.guess_type(p)); self.end_headers()
            return self.wfile.write(open(p, "rb").read())
        if self.path == "/api/referencias": return self._json(json.dumps(referencias()).encode())
        m = re.fullmatch(r"/ref-clip/([\w-][\w.-]*)/(efectos|ideas)/([\w-]+\.mp4)", self.path)  # clips de las piezas: solo dentro de referencias/<reel>/
        if m:
            p = os.path.join(RAIZ, "referencias", m[1], m[2], m[3])
            if not os.path.isfile(p): return self.send_error(404)
            return self._archivo(p)
        if self.path == "/api/recursos":  # imágenes subidas a este video, para ponerlas sobre ti
            d = "assets/recursos"
            L = sorted(n for n in os.listdir(d) if n.lower().endswith(tuple(IMAGEN))) if os.path.isdir(d) else []
            return self._json(json.dumps(L).encode())
        if self.path == "/api/sonidos":
            return self._json(open(SONIDOS, "rb").read() if os.path.exists(SONIDOS) else b"{}")
        if self.path == "/api/prefs":
            return self._json(open(PREFS, "rb").read() if os.path.exists(PREFS) else b'{"ocultos":[],"favoritos":[]}')
        path = self.translate_path(self.path.split("?")[0])
        if self.headers.get("Range") and os.path.isfile(path): return self._archivo(path)
        return super().do_GET()
    def _archivo(self, path):  # archivo entero o el tramo que pida el navegador (para saltar dentro de un video)
        size = os.path.getsize(path); rng = self.headers.get("Range") or ""
        start, end = 0, size - 1
        if rng.startswith("bytes="):
            a, _, b = rng[6:].split(",")[0].partition("-")
            start = int(a) if a else max(0, size - int(b))
            end = min(int(b), size - 1) if a and b else size - 1
            if start > end or start >= size:
                self.send_response(416); self.send_header("Content-Range", f"bytes */{size}"); self.end_headers(); return
        self.send_response(206 if rng else 200)
        self.send_header("Content-Type", self.guess_type(path))
        if rng: self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        with open(path, "rb") as f:
            f.seek(start); left = end - start + 1
            while left > 0:
                chunk = f.read(min(65536, left))
                if not chunk: break
                try: self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError): break
                left -= len(chunk)
    def _subir(self):
        """POST /api/subir?destino=toma|recurso|referencia&nombre=archivo.ext — cuerpo = el archivo en bruto, escrito a disco por trozos."""
        global INGESTA
        if self.headers.get("Origin") not in (f"http://127.0.0.1:{port}", f"http://localhost:{port}"): return self.send_error(403)
        q = parse_qs(urlparse(self.path).query); destino = (q.get("destino") or [""])[0]
        if destino not in DESTINOS: return self.send_error(400, "destino")
        tope, exts = DESTINOS[destino]; base, ext = nombre_limpio((q.get("nombre") or ["archivo"])[0])
        if ext not in exts: return self.send_error(415, "extension")
        try: n = int(self.headers.get("Content-Length", "-1"))
        except ValueError: n = -1
        if n <= 0: return self.send_error(411)
        if n > tope: return self.send_error(413, "tamano")
        if destino == "toma" and INGESTA is not None and INGESTA.poll() is None: return self.send_error(409, "ocupado")
        os.makedirs(".subidas", exist_ok=True); tmp = os.path.join(".subidas", uuid.uuid4().hex + ext)
        try:
            with open(tmp, "wb") as f:
                left = n
                while left > 0:
                    b = self.rfile.read(min(1 * MB, left))
                    if not b: raise ConnectionError("subida cortada")
                    f.write(b); left -= len(b)
            ok = es_imagen_real(tmp) if destino == "recurso" else es_video_real(tmp)
            if not ok: return self.send_error(415, "contenido")
            if destino == "toma":
                os.makedirs("render", exist_ok=True)
                final = os.path.join(".subidas", base + ext); os.replace(tmp, final); tmp = None
                INGESTA = subprocess.Popen([sys.executable, "tools/ingestar_toma.py", SLUG, os.path.abspath(final), "--nombre", base, "--mover"], cwd=RAIZ, stdout=open(LOG_INGESTA, "w"), stderr=subprocess.STDOUT, start_new_session=True)
                return self._json(b'{"ok":true,"ingesta":true}')
            carpeta = os.path.abspath("assets/recursos") if destino == "recurso" else os.path.join(RAIZ, "referencias")
            os.makedirs(carpeta, exist_ok=True); nombre = libre(carpeta, base, ext); os.replace(tmp, os.path.join(carpeta, nombre)); tmp = None
            return self._json(json.dumps({"ok": True, "archivo": nombre, "carpeta": "assets/recursos" if destino == "recurso" else "referencias"}).encode())
        except (ConnectionError, OSError):
            return self.send_error(400, "subida")
        finally:
            if tmp and os.path.exists(tmp): os.remove(tmp)

    def do_POST(self):
        global PROC
        if self.path.startswith("/api/subir"): return self._subir()
        if self.path == "/api/chat":  # solo el Estudio de esta misma página (gasta del plan de Claude)
            if self.headers.get("Origin") not in (f"http://127.0.0.1:{port}", f"http://localhost:{port}"): return self.send_error(403)
            try:
                p = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 20000)))
                pedido = (str(p["texto"]), str(p["modelo"]), dict(p["estado"]))
            except Exception: return self.send_error(400)
            sys.path.insert(0, AQUI); import chat
            return self._json(json.dumps(chat.responder(*pedido)).encode())
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        datos = json.loads(body)  # valida
        mio = self.headers.get("Origin") in (f"http://127.0.0.1:{port}", f"http://localhost:{port}")
        if self.path == "/api/cortes":  # {clip: [[a,b],...]}: reemplaza "quitar" de cada clip; lo demás de cortes.json se conserva
            if not mio: return self.send_error(403)
            E = json.load(open("cortes.json")) if os.path.exists("cortes.json") else {"clips": {}}
            for cid, rangos in datos.items():
                c = E["clips"].setdefault(cid, {})
                r = sorted([round(float(a), 3), round(float(b), 3)] for a, b in rangos if float(b) > float(a))
                if r != sorted(c.get("quitar", [])):
                    c["quitar"] = r; c.pop("quitar_datos", None)  # los subtítulos de ese clip se recalculan
            json.dump(E, open("cortes.json", "w"), ensure_ascii=False, indent=1)
            return self._json(b'{"ok":true}')
        if self.path == "/api/render":  # {"sinRender": bool}: corre tools/video.sh en segundo plano
            if not mio: return self.send_error(403)
            if PROC is not None and PROC.poll() is None: return self._json(b'{"ok":false,"error":"Ya hay un render corriendo."}')
            os.makedirs("render", exist_ok=True)
            cmd = ["sh", "tools/video.sh", SLUG] + (["--sin-render"] if datos.get("sinRender") else [])
            PROC = subprocess.Popen(cmd, cwd=RAIZ, stdout=open(LOG, "w"), stderr=subprocess.STDOUT, start_new_session=True)
            return self._json(b'{"ok":true}')
        if self.path == "/api/referencias":  # {id, estado}: estado null borra la decisión
            if not mio: return self.send_error(403)
            if datos.get("estado") not in (None, "guardada", "tengo", "descartada"): return self.send_error(400)
            hechas = json.load(open(IDEAS)) if os.path.exists(IDEAS) else {}
            if datos["estado"]: hechas[str(datos["id"])] = datos["estado"]
            else: hechas.pop(str(datos["id"]), None)
            json.dump(hechas, open(IDEAS, "w"), ensure_ascii=False, indent=1)
            return self._json(b'{"ok":true}')
        if self.path == "/api/save": dest = "estudio-seleccion.json"
        elif self.path == "/api/prefs": dest = PREFS
        elif self.path == "/api/sonidos":
            if self.headers.get("Origin") not in (f"http://127.0.0.1:{port}", f"http://localhost:{port}"): return self.send_error(403)
            dest = SONIDOS
        elif self.path == "/api/bake":  # solo el Estudio de esta misma página puede escribir el bake del render
            if self.headers.get("Origin") not in (f"http://127.0.0.1:{port}", f"http://localhost:{port}"): return self.send_error(403)
            dest = "render/bake.json"
        else: return self.send_error(404)
        open(dest, "wb").write(body)
        self._json(b'{"ok":true}')
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, max-age=0")
        self.send_header("Accept-Ranges", "bytes")
        super().end_headers()
    def log_message(self, *a): pass
port = int(sys.argv[1]) if len(sys.argv) > 1 else 4323
class Servidor(http.server.ThreadingHTTPServer):
    # La cola de conexiones pendientes de Python es de 5: al cargar el Estudio el navegador pide decenas de archivos a la vez y,
    # si se llena, algunas conexiones se rechazan al azar (medido: 11 a 94 de 120 peticiones simultáneas fallaban) y la página cargaba a medias.
    request_queue_size = 256
    daemon_threads = True
Servidor(("127.0.0.1", port), H).serve_forever()
