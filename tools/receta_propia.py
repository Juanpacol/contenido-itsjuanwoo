#!/usr/bin/env python3
"""Guarda el estilo de un video terminado como TU receta propia (el «preset» que guarda tu gusto), para que el siguiente video parta de ahí.
SOLO LEE la selección del video: no modifica ni hornea nada. Guarda el ESTILO (piezas elegidas y sus ajustes), no el contenido (textos, palabras).

Uso:
  python3 tools/receta_propia.py guardar <slug> "<nombre>" ["nota"] [--archivo selección.json]
  python3 tools/receta_propia.py listar
  python3 tools/receta_propia.py borrar <id>
  python3 tools/receta_propia.py validar          (comprueba que todas las recetas propias usan piezas que existen en el catálogo)
Se guardan en tools/estudio/recetas-propias.json y aparecen en el Estudio, pestaña Recetas → «Mis recetas» (aplicar todo o por grupos).
Cuándo usarlo: al terminar un video que quedó como te gusta. Es el paso «bake what you learned into the preset» del curso de Cooperson."""
import datetime, json, os, re, sys, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCH = os.environ.get("RECETAS_PROPIAS_ARCHIVO") or os.path.join(RAIZ, "tools/estudio/recetas-propias.json")  # la variable solo se usa en las pruebas
# claves de la selección que son ESTILO (la categoría del catálogo tiene el mismo nombre que la clave). Los textos y palabras del video no se guardan.
ESTILO = ["sub", "base", "subY", "title", "titleY", "trans", "face", "cv", "color", "pal", "stk", "cta", "tarj", "sfx", "logos", "recurso", "tlf"]
POSICION = {"subY", "titleY"}; MULTI = {"face", "sfx", "recurso"}
GRUPOS = {"Subtítulos": ["sub", "base", "subY"], "Títulos": ["title", "titleY"], "Transiciones": ["trans"], "Efectos": ["face", "cv", "color", "stk", "tarj", "recurso"],
          "Sonidos": ["sfx"], "Cierre": ["cta"], "Ajustes finos": ["tlf"]}

def catalogo(): return json.load(open(os.path.join(RAIZ, "tools/estudio/catalogo.json")))
def cargar(): return json.load(open(ARCH)) if os.path.exists(ARCH) else []
def guardar_archivo(L): json.dump(L, open(ARCH, "w"), ensure_ascii=False, indent=1)

def errores_de(piezas, cat):
    """Devuelve los problemas de una receta: piezas que no existen en el catálogo o valores mal formados."""
    err = []
    ids = {k: {p["id"] for p in v} for k, v in cat["piezas"].items()}
    for k, v in piezas.items():
        if k in POSICION:
            if not isinstance(v, (int, float)): err.append(f"{k}: debe ser un número")
        elif k == "tlf":
            if not isinstance(v, dict): err.append("tlf: debe ser un diccionario"); continue
            for kk in v:
                if kk not in cat["valores"]: err.append(f"tlf.{kk}: no es un parámetro del catálogo")
        elif k in ids:
            for x in (v if isinstance(v, list) else [v]):
                if x not in ids[k]: err.append(f"{k}: «{x}» no existe en el catálogo")
        else: err.append(f"{k}: categoría desconocida")
    return err

def resumen(piezas, cat):
    nom = lambda k, i: next((p["nombre"] for p in cat["piezas"].get(k, []) if p["id"] == i), i)
    partes = []
    for k, etq in (("sub", "Subtítulos"), ("title", "Títulos"), ("trans", "Transición")):
        if k in piezas: partes.append(f"{etq}: {nom(k, piezas[k])}")
    if piezas.get("cv"): partes.append(f"CV: {nom('cv', piezas['cv'])}")
    if piezas.get("sfx"): partes.append(f"{len(piezas['sfx'])} sonidos")
    return " · ".join(partes)

def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    cmd, cat = a[0], catalogo()
    if cmd == "guardar":
        if len(a) < 3: sys.exit(__doc__)
        slug, nombre = a[1], a[2]
        nota = next((x for x in a[3:] if not x.startswith("--") and a[a.index(x) - 1] != "--archivo"), "")
        ruta = a[a.index("--archivo") + 1] if "--archivo" in a else os.path.join(RAIZ, "videos", slug, "estudio-seleccion.json")
        if not os.path.exists(ruta): sys.exit(f"No existe {ruta}: abre el video en el Estudio y elige su estilo primero.")
        sel = json.load(open(ruta))
        piezas = {k: sel[k] for k in ESTILO if k in sel}
        err = errores_de(piezas, cat)
        if err: sys.exit("No se guardó: la selección usa algo que el catálogo no tiene:\n  - " + "\n  - ".join(err))
        ident = re.sub(r"[^a-z0-9]+", "-", "".join(c for c in unicodedata.normalize("NFD", nombre.lower()) if unicodedata.category(c) != "Mn")).strip("-")
        if not ident: sys.exit("El nombre no puede estar vacío.")
        r = {"id": "mia-" + ident, "nombre": nombre, "origen": f"video {slug}" if "--archivo" not in a else "archivo", "creado": datetime.date.today().isoformat(),
             "nota": nota, "resumen": resumen(piezas, cat), "piezas": piezas}
        if sel.get("sfxMap"): r["sfxMap"] = sel["sfxMap"]
        L = [x for x in cargar() if x["id"] != r["id"]]; L.append(r); guardar_archivo(L)
        print(f"Guardada «{nombre}» ({r['id']}): {len(piezas)} ajustes de estilo. {r['resumen']}\nEn el Estudio: pestaña Recetas → «Mis recetas». (No se tocó ningún video.)")
    elif cmd == "listar":
        L = cargar()
        if not L: print("Todavía no tienes recetas propias. Guarda la primera con: python3 tools/receta_propia.py guardar <slug> \"<nombre>\"")
        for r in L: print(f"- {r['nombre']} ({r['id']}) · {r['origen']} · {r['creado']}\n    {r['resumen']}" + (f"\n    nota: {r['nota']}" if r.get("nota") else ""))
    elif cmd == "borrar":
        if len(a) < 2: sys.exit(__doc__)
        L = cargar(); N = [x for x in L if x["id"] != a[1]]
        if len(N) == len(L): sys.exit(f"No existe la receta {a[1]}. Mira: python3 tools/receta_propia.py listar")
        guardar_archivo(N); print(f"Borrada {a[1]}.")
    elif cmd == "validar":
        mal = 0
        for r in cargar():
            e = errores_de(r.get("piezas", {}), cat)
            for x in e: print(f"  {r['id']}: {x}")
            mal += bool(e)
        print("Recetas propias: " + ("todas válidas" if not mal else f"{mal} con problemas")); sys.exit(1 if mal else 0)
    else: sys.exit(__doc__)

main()
