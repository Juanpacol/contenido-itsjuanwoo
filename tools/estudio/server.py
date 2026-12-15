# Servidor local del Estudio: sirve esta carpeta y guarda la selección en estudio-seleccion.json
import http.server, json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
class H(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/api/save": return self.send_error(404)
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        json.loads(body)  # valida
        open("estudio-seleccion.json", "wb").write(body)
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(b'{"ok":true}')
    def log_message(self, *a): pass
port = int(sys.argv[1]) if len(sys.argv) > 1 else 4323
http.server.ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
