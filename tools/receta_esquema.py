#!/usr/bin/env python3
"""Formato de receta v2 del Estudio: valida y migra las recetas de referentes (index.json) y las propias (recetas-propias.json).
SOLO LEE, salvo `migrar --escribir` (reescribe tools/estudio/recetas/index.json). No toca videos/.

Uso:
  python3 tools/receta_esquema.py validar               (sale con 1 si alguna receta no cumple el formato)
  python3 tools/receta_esquema.py migrar [--escribir]   (sin --escribir solo muestra qué claves se añadirían)
Contrato en tools/estudio/README.md, sección «Formato de receta (v2)»."""
import copy, json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(RAIZ, "tools/estudio/recetas/index.json")
CATEGORIAS = ["sub", "title", "trans", "face", "cv", "cta", "tarj", "stk", "sfx"]
AJUSTES = ["base", "color", "pal", "logos", "recurso", "subY", "titleY"]
LISTAS = {"face", "sfx", "recurso"}
# Qué guarda el Estudio cuando una categoría vale null (apagada). Igual que NULO en tools/estudio/nucleo.js.
NULO = {"sub": "ninguno", "title": "ninguno", "trans": "corte-limpio", "face": [], "cv": "ninguno", "cta": "ninguno", "tarj": "ninguna", "stk": "ninguno", "sfx": []}
ROLES = ["acento", "fondo", "texto", "tinta"]
ANCLAS = ["gancho_inicio", "gancho_fin", "frase_clave"]
# Copia de los valores de estilo de DEF (tools/estudio/nucleo.js); prueba_receta.py vigila que no se separen.
DEF_ESTILO = {"sub": "tech-bold", "base": "pop", "subY": 1150, "title": "kicker-serif", "titleY": 300, "trans": "corte-limpio", "face": ["push-in"], "cv": "resaltado-colores",
              "color": "natural", "stk": "ninguno", "pal": "hibrida", "cta": "cta-visor", "tarj": "ninguna", "sfx": ["whoosh"], "logos": "si",
              "recurso": ["tarjeta-recurso", "contador-seccion", "etiquetas-recurso"]}
# claves de la selección que son ESTILO de una receta propia
ESTILO_SEL = ["sub", "base", "subY", "title", "titleY", "trans", "face", "cv", "color", "pal", "stk", "cta", "tarj", "sfx", "logos", "recurso", "tlf"]

def _num(x): return isinstance(x, (int, float)) and not isinstance(x, bool)

def errores_receta(r, cat):
    """Devuelve los problemas de una receta v2 como lista de textos «<clave>: <problema>». Lista vacía = válida."""
    err = []
    ids = {k: {p["id"] for p in v} for k, v in cat["piezas"].items()}
    if r.get("esquema") != 2: err.append("esquema: debe ser 2")
    if not isinstance(r.get("id"), str) or not r.get("id"): err.append("id: debe ser un texto")
    if r.get("origen") not in ("referente", "propia"): err.append("origen: debe ser «referente» o «propia»")
    P = r.get("piezas")
    if not isinstance(P, dict): return err + ["piezas: debe ser un diccionario"]
    for k in CATEGORIAS:
        if k not in P: err.append(f"piezas.{k}: falta la categoría (usa null para apagarla)"); continue
        v = P[k]
        if v is None: continue
        if k in LISTAS:
            if not isinstance(v, list): err.append(f"piezas.{k}: debe ser una lista o null"); continue
            for x in v:
                if x not in ids[k]: err.append(f"piezas.{k}: «{x}» no existe en el catálogo")
        elif v not in ids[k]: err.append(f"piezas.{k}: «{v}» no existe en el catálogo")
    for k in AJUSTES:
        if k not in P or P[k] is None: err.append(f"piezas.{k}: falta el ajuste (no acepta null)"); continue
        v = P[k]
        if k in ("subY", "titleY"):
            if not _num(v): err.append(f"piezas.{k}: debe ser un número")
        elif k == "recurso":
            if not isinstance(v, list): err.append("piezas.recurso: debe ser una lista"); continue
            for x in v:
                if x not in ids["recurso"]: err.append(f"piezas.recurso: «{x}» no existe en el catálogo")
        elif v not in ids[k]: err.append(f"piezas.{k}: «{v}» no existe en el catálogo")
    if "tlf" in P:
        if not isinstance(P["tlf"], dict): err.append("piezas.tlf: debe ser un diccionario")
        else:
            for kk in P["tlf"]:
                if kk not in cat["valores"]: err.append(f"piezas.tlf.{kk}: no es un parámetro del catálogo")
    for k in P:
        if k not in CATEGORIAS and k not in AJUSTES and k != "tlf": err.append(f"piezas.{k}: clave desconocida")
    col = r.get("colores")
    if col is not None:
        if not isinstance(col, dict): err.append("colores: debe ser un diccionario")
        else:
            for k, rol in col.items():
                if k not in cat["valores"]: err.append(f"colores.{k}: no es un parámetro del catálogo")
                elif not (isinstance(cat["valores"][k], str) and cat["valores"][k].startswith("#")): err.append(f"colores.{k}: el valor del catálogo no es un color hex")
                if rol not in ROLES: err.append(f"colores.{k}: rol «{rol}» desconocido (usa {', '.join(ROLES)})")
    t = r.get("tiempos")
    if t is not None:
        if not isinstance(t, dict): err.append("tiempos: debe ser un diccionario")
        else:
            e = t.get("escini")
            if e is not None:
                if e.get("ancla") not in ANCLAS: err.append(f"tiempos.escini.ancla: debe ser una de {', '.join(ANCLAS)}")
                if not _num(e.get("desfase_s")): err.append("tiempos.escini.desfase_s: debe ser un número")
                if e.get("ancla") == "frase_clave" and not (e.get("palabra") and e.get("clip")): err.append("tiempos.escini: frase_clave necesita palabra y clip")
            m = t.get("momentos")
            if m is not None:
                if "cada_n_planos" in m:
                    n = m["cada_n_planos"]
                    if not (isinstance(n, int) and not isinstance(n, bool) and n >= 1): err.append("tiempos.momentos.cada_n_planos: debe ser un entero de 1 o más")
                elif isinstance(m.get("frases"), list):
                    for f in m["frases"]:
                        if not (isinstance(f, dict) and f.get("clip") and f.get("palabra")): err.append("tiempos.momentos.frases: cada frase necesita clip y palabra")
                else: err.append("tiempos.momentos: usa cada_n_planos o frases")
            for k in t:
                if k not in ("escini", "momentos"): err.append(f"tiempos.{k}: clave desconocida")
    rm = r.get("reglas_medibles")
    if rm is not None:
        if not isinstance(rm, dict): err.append("reglas_medibles: debe ser un diccionario")
        else:
            for k, v in rm.items():
                if k in ("ritmo_plano_s", "pausa_max_s"):
                    if v is not None and not _num(v): err.append(f"reglas_medibles.{k}: debe ser un número o null")
                elif k == "color_unico":
                    if v is not None and not isinstance(v, bool): err.append("reglas_medibles.color_unico: debe ser true, false o null")
                else: err.append(f"reglas_medibles.{k}: clave desconocida")
    pm = r.get("parametros")
    if pm is not None:
        if not isinstance(pm, dict): err.append("parametros: debe ser un diccionario")
        else:
            for k, v in pm.items():
                if k not in ("sub", "title"): err.append(f"parametros.{k}: clave desconocida (por ahora «sub» y «title»)"); continue
                if not isinstance(v, dict): err.append("parametros.sub: debe ser un diccionario"); continue
                for kk, vv in v.items():
                    if kk == "palabras":
                        if vv is not None and not (isinstance(vv, int) and not isinstance(vv, bool) and vv >= 1): err.append("parametros.sub.palabras: debe ser un entero de 1 o más, o null")
                    elif kk == "alto_px":
                        if vv is not None and not (_num(vv) and vv > 0): err.append("parametros.sub.alto_px: debe ser un número mayor que 0, o null")
                    elif kk == "entrada":
                        if vv is not None and vv not in ("de_golpe", "por_lineas", "progresiva"): err.append("parametros.*.entrada: debe ser de_golpe, por_lineas, progresiva o null")
                    elif kk == "lineas":
                        if vv is not None and not (isinstance(vv, int) and not isinstance(vv, bool) and vv >= 1): err.append("parametros.*.lineas: debe ser un entero de 1 o más, o null")
                    elif kk == "centro":
                        if vv is not None and not (_num(vv) and 0 <= vv <= 1): err.append("parametros.sub.centro: debe estar entre 0 y 1, o null")
                    else: err.append(f"parametros.sub.{kk}: clave desconocida")
    return err

def migrar_v1(r):
    """Pasa una receta v1 al formato v2. Una categoría que no declara queda apagada (null): la receta solo lleva lo que tiene su reel. Los ajustes salen de DEF_ESTILO y recurso queda vacío. Idempotente."""
    n = copy.deepcopy(r)
    if n.get("esquema") == 2: return n
    P = n.setdefault("piezas", {})
    for k in CATEGORIAS: P.setdefault(k, None)
    for k in AJUSTES:
        if k not in P: P[k] = [] if k == "recurso" else copy.deepcopy(DEF_ESTILO[k])
    n["esquema"] = 2
    n["origen"] = "referente"
    if not n.get("nombre") and n.get("creador"): n["nombre"] = "@" + n["creador"]
    if "fuente" not in n and n.get("link"): n["fuente"] = n["link"]
    return n

def estilo_de_seleccion(sel):
    """Toma las claves de estilo de una selección y rellena desde DEF_ESTILO las que falten."""
    P = {k: sel[k] for k in ESTILO_SEL if k in sel}
    for k in CATEGORIAS + AJUSTES:
        if k not in P: P[k] = copy.deepcopy(DEF_ESTILO[k])
    return P

def cargar(ruta): return json.load(open(ruta)) if os.path.exists(ruta) else []

def archivo_propias(): return os.environ.get("RECETAS_PROPIAS_ARCHIVO") or os.path.join(RAIZ, "tools/estudio/recetas-propias.json")

def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("validar", "migrar"): sys.exit(__doc__)
    cat = json.load(open(os.path.join(RAIZ, "tools/estudio/catalogo.json")))
    if a[0] == "validar":
        mal = 0
        for etq, ruta in (("referentes", INDEX), ("propias", archivo_propias())):
            for r in cargar(ruta):
                e = errores_receta(r, cat)
                for x in e: print(f"  {r.get('id')}: {x}")
                mal += bool(e)
        print("Recetas (formato v2): " + ("todas válidas" if not mal else f"{mal} con problemas")); sys.exit(1 if mal else 0)
    L = cargar(INDEX); N = [migrar_v1(r) for r in L]
    for v, n in zip(L, N):
        print(f"- {n['id']}: " + (", ".join(f"piezas.{k}" for k in n["piezas"] if k not in v.get("piezas", {})) or "sin cambios"))
    if "--escribir" in a:
        json.dump(N, open(INDEX, "w"), ensure_ascii=False, indent=1); print("index.json reescrito.")

if __name__ == "__main__": main()
