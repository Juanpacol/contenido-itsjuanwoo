# Chat del Estudio: convierte un pedido en una lista de cambios de estilo usando Claude Code.
# Claude corre SIN herramientas (--tools ""), sin MCP ni personalizaciones: no puede leer archivos, correr comandos
# ni publicar. Solo responde JSON; el Estudio revisa cada cambio y lo aplica él (así Deshacer funciona).
import json, os, subprocess, tempfile

AQUI = os.path.dirname(os.path.realpath(__file__))
MODELOS = ("sonnet", "opus")
PIEZAS = {"subtitulos": "sub", "titulos": "title", "transicion": "trans", "color": "color"}
ACCIONES = [*PIEZAS, "poner_efecto", "quitar_efecto", "poner_sonido", "quitar_sonido", "quitar_transiciones", "devolver_transiciones", "aplicar_mi_receta"]
ESQUEMA = {"type": "object", "additionalProperties": False, "required": ["respuesta", "cambios"], "properties": {
    "respuesta": {"type": "string"},
    "cambios": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["accion", "valor"],
                "properties": {"accion": {"enum": ACCIONES}, "valor": {"type": "string"}}}}}}


def instrucciones(estado):
    cat = json.load(open(os.path.join(AQUI, "catalogo.json"), encoding="utf-8"))
    op = lambda k: "; ".join(f"{p['id']} ({p['nombre']}: {p.get('desc', '')})" for p in cat["piezas"].get(k, []))
    return f"""Eres el asistente de un estudio de edición de video. Conviertes el pedido en cambios de estilo.
Solo puedes usar las acciones del esquema y los identificadores de estas listas. Si algo no se puede, dilo en respuesta y no inventes un cambio.
No puedes cortar, exportar, publicar, ni poner imágenes. Responde en español de Colombia, en una o dos frases.

Acciones y valores:
- subtitulos: {op('sub')}
- titulos: {op('title')}
- transicion: {op('trans')}
- color: {op('color')}
- poner_efecto / quitar_efecto: {op('face')}
- poner_sonido / quitar_sonido (valor = un sonido): {', '.join(cat['sonidos'])}
- quitar_transiciones / devolver_transiciones / aplicar_mi_receta: valor vacío.

Estado actual del video: {json.dumps(estado, ensure_ascii=False)}"""


def responder(texto, modelo, estado):
    """Devuelve {"respuesta", "cambios"} o {"error"}. El texto entra por la entrada estándar: nunca como argumento."""
    if modelo not in MODELOS or not texto.strip(): return {"error": "Pedido no válido."}
    try:
        with tempfile.TemporaryDirectory() as vacia:
            r = subprocess.run(["claude", "-p", "--model", modelo, "--tools", "", "--strict-mcp-config", "--safe-mode", "--no-session-persistence",
                                "--system-prompt", instrucciones(estado), "--json-schema", json.dumps(ESQUEMA), "--output-format", "json"],
                               input=texto[:2000], cwd=vacia, capture_output=True, text=True, timeout=150)
        j = json.loads(r.stdout)
        if j.get("is_error") or not j.get("structured_output"): return {"error": "Claude no pudo responder: " + str(j.get("result") or "")[:200]}
        return j["structured_output"]
    except FileNotFoundError: return {"error": "No encuentro Claude Code en este computador."}
    except subprocess.TimeoutExpired: return {"error": "Claude tardó demasiado. Prueba otra vez."}
    except ValueError: return {"error": "Claude no pudo responder. Revisa en la terminal que tengas la sesión iniciada."}
