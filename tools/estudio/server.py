# Servidor local del Estudio: sirve la carpeta del video, guarda la selección del video
# en estudio-seleccion.json y las preferencias generales (favoritos y ocultos) en
# tools/estudio/preferencias.json, que comparten todos los videos.
import http.server, json, os, sys
PREFS = os.path.join(os.path.dirname(os.path.realpath(__file__)), "preferencias.json")
os.chdir(os.path.dirname(os.path.abspath(__file__)))
class H(http.server.SimpleHTTPRequestHandler):
    def _json(self, data):
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.path == "/api/prefs":
            return self._json(open(PREFS, "rb").read() if os.path.exists(PREFS) else b'{"ocultos":[],"favoritos":[]}')
        rng = self.headers.get("Range")
        path = self.translate_path(self.path.split("?")[0])
        if rng and rng.startswith("bytes=") and os.path.isfile(path):
            size = os.path.getsize(path)
            a, _, b = rng[6:].split(",")[0].partition("-")
            start = int(a) if a else max(0, size - int(b))
            end = min(int(b), size - 1) if a and b else size - 1
            if start > end or start >= size:
                self.send_response(416); self.send_header("Content-Range", f"bytes */{size}"); self.end_headers(); return
            self.send_response(206)
            self.send_header("Content-Type", self.guess_type(path))
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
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
            return
        return super().do_GET()
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        json.loads(body)  # valida
        if self.path == "/api/save": dest = "estudio-seleccion.json"
        elif self.path == "/api/prefs": dest = PREFS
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
http.server.ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
