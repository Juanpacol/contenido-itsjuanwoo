#!/usr/bin/env python3
"""Guarda una variante del laboratorio como 'Mi estilo' de esa pieza (tools/estudio/estilos-propios.json).
Uso: python3 tools/laboratorio/elegir.py <pieza> <número> "<nombre>" ["nota"]
No cambia ninguna selección de video: el estilo aparece como botón '★ nombre' en el Estudio, junto a los ajustes de la pieza, y solo se aplica cuando lo pulsas.
Para quitar uno: edita tools/estudio/estilos-propios.json."""
import datetime, json, os, re, sys, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def main():
    if len(sys.argv) < 4: sys.exit(__doc__)
    pieza, num, nombre = sys.argv[1], int(sys.argv[2]), sys.argv[3]; nota = sys.argv[4] if len(sys.argv) > 4 else ""
    base = next((os.path.join(RAIZ, "referencias/laboratorio", d) for d in (os.listdir(os.path.join(RAIZ, "referencias/laboratorio")) if os.path.isdir(os.path.join(RAIZ, "referencias/laboratorio")) else []) if d.endswith("-" + pieza)), None)
    if not base: sys.exit("No hay variantes de " + pieza + ": corre primero tools/laboratorio/variantes.mjs")
    datos = json.load(open(os.path.join(base, "variantes.json")))
    v = next((x for x in datos["variantes"] if x["id"] == num), None)
    if not v: sys.exit(f"No existe la variante {num}.")
    if not v["tlf"]: sys.exit("La variante 0 es el original: no hay nada que guardar.")
    if any(("'" in str(x) or '"' in str(x)) for x in v["tlf"].values()): sys.exit("Un valor trae comillas y rompería el botón del Estudio.")
    ident = re.sub(r"[^a-z0-9]+", "-", "".join(c for c in unicodedata.normalize("NFD", nombre.lower()) if unicodedata.category(c) != "Mn")).strip("-")
    p = os.path.join(RAIZ, "tools/estudio/estilos-propios.json")
    L = [e for e in json.load(open(p)) if not (e["id"] == ident and e["pieza"] == pieza)]
    L.append({"id": ident, "nombre": nombre, "cat": datos["cat"], "pieza": pieza, "tlf": v["tlf"], "nota": nota or v["nombre"],
              "origen": "laboratorio", "creado": datetime.date.today().isoformat()})
    json.dump(L, open(p, "w"), ensure_ascii=False, indent=1)
    print(f"Guardado «{nombre}» ({v['nombre']}) como Mi estilo de {pieza}. Recarga el Estudio para verlo en Títulos.")

main()
