# Inicio del Estudio: la lista de videos, cada uno con su miniatura y en qué paso va.
#   python3 tools/estudio/inicio.py            -> http://localhost:4300
# Al tocar un video arranca su servidor (server.py) en un puerto propio y siempre el mismo, para que
# el navegador no mezcle lo que guarda un video con lo de otro. Al cerrar este programa se cierran también.
import glob, html, http.server, json, os, subprocess, sys, time, urllib.request, zlib
from urllib.parse import parse_qs, quote, urlparse

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.realpath(__file__)), "../.."))
VIDEOS = os.path.join(RAIZ, "videos")
PUERTO = int(sys.argv[1]) if len(sys.argv) > 1 else 4300
HIJOS = []


def lista():
    """Videos que tienen Estudio, del más reciente al más viejo. Los de prueba (prueba*, zz-*) no salen."""
    out = []
    for d in glob.glob(os.path.join(VIDEOS, "*")):
        s = os.path.basename(d)
        if s.startswith(("prueba", "zz-")) or not all(os.path.exists(os.path.join(d, f)) for f in ("estudio.html", "server.py", "estudio-data.json")):
            continue
        cambios = [os.path.getmtime(p) for p in glob.glob(os.path.join(d, "*.json"))]
        out.append((max(cambios), s))
    return [s for _, s in sorted(out, reverse=True)]


def paso(slug):
    d = os.path.join(VIDEOS, slug)
    hay = lambda f: bool(glob.glob(os.path.join(d, f)))
    if hay("render/renders/*.mp4"): return "Ya tiene video exportado"
    if hay("render/bake.json"): return "Falta exportar"
    if hay("estudio-seleccion.json"): return "Eligiendo el estilo"
    if hay("cortes.json"): return "Cortado, falta el estilo"
    return "Sin empezar"


def miniatura(slug):
    d = os.path.join(VIDEOS, slug)
    for f in (f"{slug}_miniatura_3x4.png", f"{slug}_miniatura.png"):
        if os.path.exists(os.path.join(d, f)): return open(os.path.join(d, f), "rb").read(), "image/png"
    tomas = sorted(glob.glob(os.path.join(d, "assets/proxy/*.mp4")))
    if not tomas: return None, None
    jpg = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", "1", "-i", tomas[0], "-frames:v", "1", "-vf", "scale=360:-2", "-f", "image2pipe", "-c:v", "mjpeg", "-"],
                         capture_output=True, timeout=20).stdout
    return (jpg, "image/jpeg") if jpg else (None, None)


def sirve(puerto):
    """Qué video atiende ese puerto: su nombre, "" si lo usa otra cosa o None si está libre."""
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{puerto}/api/video", timeout=1) as r: return json.load(r)
    except urllib.error.HTTPError: return ""
    except Exception as e: return None if isinstance(getattr(e, "reason", None), ConnectionRefusedError) else ""


def abrir(slug):
    base = 4400 + zlib.crc32(slug.encode()) % 500
    for puerto in range(base, base + 20):
        quien = sirve(puerto)
        if quien == slug: return puerto
        if quien is not None: continue
        HIJOS.append(subprocess.Popen([sys.executable, "server.py", str(puerto)], cwd=os.path.join(VIDEOS, slug), stdout=subprocess.DEVNULL))
        for _ in range(50):
            time.sleep(.1)
            if sirve(puerto) == slug: return puerto
        return None
    return None


def pagina():
    tarjetas = "".join(f'<a href="/abrir?v={quote(s)}"><img src="/miniatura?v={quote(s)}" alt=""><b>{html.escape(s)}</b><span>{paso(s)}</span></a>' for s in lista())
    return f"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Estudio · tus videos</title>
<style>body{{margin:0;background:#101012;color:#ececf0;font:14px/1.4 Inter,system-ui,sans-serif;padding:32px}}h1{{font-size:20px;margin:0 0 4px}}p{{color:#9a9aa5;margin:0 0 24px}}
main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:18px;max-width:1100px}}a{{display:block;color:inherit;text-decoration:none;background:#19191c;border:1px solid #2a2a30;border-radius:14px;padding:10px}}
a:hover,a:focus-visible{{border-color:#E11D2E;outline:none}}img{{width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:8px;background:#222;display:block;margin-bottom:10px}}b{{display:block}}span{{color:#9a9aa5;font-size:12px}}</style>
<h1>Tus videos</h1><p>Toca uno para abrirlo en el Estudio.</p><main>{tarjetas or "Todavía no hay videos preparados."}</main></html>"""


class H(http.server.BaseHTTPRequestHandler):
    def _dar(self, cuerpo, tipo):
        self.send_response(200); self.send_header("Content-Type", tipo); self.send_header("Cache-Control", "no-store"); self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/": return self._dar(pagina().encode(), "text/html; charset=utf-8")
        slug = parse_qs(u.query).get("v", [""])[0]
        if slug not in lista(): return self.send_error(404)  # solo nombres de la lista: nada de rutas sueltas
        if u.path == "/miniatura":
            datos, tipo = miniatura(slug)
            return self._dar(datos, tipo) if datos else self.send_error(404)
        if u.path == "/abrir":
            puerto = abrir(slug)
            if not puerto: return self.send_error(500, "No se pudo abrir el video")
            self.send_response(302); self.send_header("Location", f"http://localhost:{puerto}/estudio.html"); return self.end_headers()
        self.send_error(404)

    def log_message(self, *a): pass


if __name__ == "__main__":
    try:
        servidor = http.server.ThreadingHTTPServer(("127.0.0.1", PUERTO), H)
        print(f"Inicio del Estudio: http://localhost:{PUERTO}", flush=True)
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        for p in HIJOS: p.terminate()
