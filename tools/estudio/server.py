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
        return super().do_GET()
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        json.loads(body)  # valida
        if self.path == "/api/save": dest = "estudio-seleccion.json"
        elif self.path == "/api/prefs": dest = PREFS
        else: return self.send_error(404)
        open(dest, "wb").write(body)
        self._json(b'{"ok":true}')
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, max-age=0")
        super().end_headers()
    def log_message(self, *a): pass
port = int(sys.argv[1]) if len(sys.argv) > 1 else 4323
http.server.ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
