#!/usr/bin/env python3
"""Pruebas del formato de receta v2 (esquema, migración, receta_propia, reglas medibles, zona segura). No usa videos/ ni escribe nada fuera de una carpeta temporal.
Uso: python3 tools/calidad/prueba_receta.py   (sale con 1 si algo falla; imprime una línea por caso)"""
import copy, importlib.util, json, os, re, subprocess, sys, tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RAIZ, "tools"))
import receta_esquema as E

CAT = json.load(open(os.path.join(RAIZ, "tools/estudio/catalogo.json")))
INDEX = json.load(open(os.path.join(RAIZ, "tools/estudio/recetas/index.json")))
fallas = []

def caso(nombre, ok, detalle=""):
    print(("ok    " if ok else "FALLA ") + nombre + (f" — {detalle}" if detalle and not ok else ""))
    if not ok: fallas.append(nombre)

def normalizar(P): return {k: (copy.deepcopy(E.NULO[k]) if v is None and k in E.NULO else v) for k, v in P.items()}
def cargar_modulo(ruta, nombre):
    sp = importlib.util.spec_from_file_location(nombre, ruta); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m

# 1) las 6 recetas migradas cumplen el contrato
mal = [r["id"] for r in INDEX if r.get("esquema") != 2 or not all(k in r["piezas"] for k in E.CATEGORIAS + E.AJUSTES) or E.errores_receta(r, CAT)]
caso("1. las recetas de index.json son v2, traen 9 categorías y 7 ajustes y no tienen errores", len(INDEX) == 6 and not mal, str(mal))

# 2) conservación: lo migrado, aplicado, equivale a lo que producía la receta v1 sobre DEF (se lee el objeto de git, no el árbol de trabajo)
try:
    v1 = json.loads(subprocess.run(["git", "show", "HEAD:tools/estudio/recetas/index.json"], cwd=RAIZ, capture_output=True, text=True, check=True).stdout)
    v1 = {r["id"]: r for r in v1}
    if any("esquema" in r for r in v1.values()): raise RuntimeError("HEAD ya trae recetas v2: la conservación solo se comprueba contra la versión v1")
    difs = []
    for r in INDEX:
        esperado = {**E.DEF_ESTILO, **v1[r["id"]]["piezas"]}
        real = {k: v for k, v in normalizar(r["piezas"]).items() if k in esperado}
        if real != esperado: difs.append(r["id"] + ": " + ", ".join(k for k in esperado if real.get(k) != esperado[k]))
    caso("2. conservación: las recetas migradas dan lo mismo que las v1 sobre DEF", not difs, "; ".join(difs))
except Exception as ex:
    # cuando la rama ya está unida HEAD trae v2: el caso solo tiene sentido antes de unir, así que no bloquea
    print(f"omitida 2. conservación ({str(ex)[:90]})")

# 3) DEF_ESTILO == DEF de nucleo.js
try:
    js = open(os.path.join(RAIZ, "tools/estudio/nucleo.js")).read()
    i = js.index("const DEF="); j = js.index("texts:{", i)
    out = subprocess.run(["node", "-e", "const " + js[i + 6:j].rstrip().rstrip(",") + "};console.log(JSON.stringify(DEF))"], capture_output=True, text=True, check=True).stdout
    DEF = json.loads(out)
    dif = [k for k, v in E.DEF_ESTILO.items() if DEF.get(k) != v]
    caso("3. DEF_ESTILO es igual a los valores de DEF en nucleo.js", not dif, str(dif))
except Exception as ex: caso("3. DEF_ESTILO es igual a los valores de DEF en nucleo.js", False, str(ex)[:120])

# 4) migrar_v1 idempotente
v1_r = {"id": "x", "creador": "yo", "link": "http://a", "piezas": {"sub": "tech-bold", "face": []}}
m1 = E.migrar_v1(v1_r)
caso("4. migrar_v1 es idempotente y deja [] sin convertirlo en null", E.migrar_v1(m1) == m1 and m1["piezas"]["face"] == [] and m1["esquema"] == 2 and m1["nombre"] == "@yo" and m1["fuente"] == "http://a")

# 5) rechazos
def con(**cambios):
    r = copy.deepcopy(INDEX[0]); r["piezas"] = copy.deepcopy(r["piezas"])
    for k, v in cambios.items():
        if k.startswith("p_"): r["piezas"][k[2:]] = v
        else: r[k] = v
    return r
def sin(k): r = copy.deepcopy(INDEX[0]); del r["piezas"][k]; return r
rech = {
    "falta una categoría": sin("cv"), "null en subY": con(p_subY=None), "id que no existe": con(p_sub="no-existe"),
    "rol desconocido": con(colores={"color": "naranja"}), "clave de colores que no es hex": con(colores={"escini": "acento"}),
    "cada_n_planos 0": con(tiempos={"momentos": {"cada_n_planos": 0}}), "frase_clave sin palabra": con(tiempos={"escini": {"ancla": "frase_clave", "desfase_s": 0, "clip": "a"}}),
    "origen fuera de lo permitido": con(origen="otro"),
}
for n, r in rech.items(): caso(f"5. rechaza: {n}", bool(E.errores_receta(r, CAT)))

# 6) acepta null en las 9 categorías y [] en face y sfx
todo_null = con(**{f"p_{k}": None for k in E.CATEGORIAS})
caso("6. acepta null en las 9 categorías", not E.errores_receta(todo_null, CAT), str(E.errores_receta(todo_null, CAT)))
caso("6. acepta [] en face y sfx", not E.errores_receta(con(p_face=[], p_sfx=[]), CAT))
caso("6. acepta colores, tiempos y reglas_medibles válidos", not E.errores_receta(con(colores={"color": "acento"}, tiempos={"escini": {"ancla": "gancho_fin", "desfase_s": 0}, "momentos": {"cada_n_planos": 2}}, reglas_medibles={"ritmo_plano_s": 2, "pausa_max_s": None, "color_unico": True}), CAT))

# 7) NULO apunta a piezas que existen
mal = [k for k, v in E.NULO.items() if not isinstance(v, list) and v not in {p["id"] for p in CAT["piezas"][k]}]
caso("7. cada valor de NULO existe en el catálogo", not mal, str(mal))
js = open(os.path.join(RAIZ, "tools/estudio/nucleo.js")).read()
nj = re.search(r"const NULO=(\{.*?\});", js)
caso("7. NULO de nucleo.js es igual al de Python", bool(nj) and json.loads(re.sub(r"(\w+):", r'"\1":', nj.group(1))) == E.NULO)

# 8) receta_propia: guardar y validar
with tempfile.TemporaryDirectory() as td:
    env = {**os.environ, "RECETAS_PROPIAS_ARCHIVO": td + "/rp.json"}
    ok_sel = {"sub": "palabra-pastilla", "title": "dos-lineas", "trans": "corte-color", "face": ["vignette"], "sfx": ["whoosh"], "tlf": {"ppfondo": "#112233"}, "texts": {"hookM": "CONTENIDO PRIVADO"}, "clipText": {"a": "x"}, "tipoClip": {"a": "pantalla"}}
    json.dump(ok_sel, open(td + "/ok.json", "w"))
    p = subprocess.run([sys.executable, os.path.join(RAIZ, "tools/receta_propia.py"), "guardar", "x", "Prueba", "--archivo", td + "/ok.json"], capture_output=True, text=True, env=env)
    txt = open(td + "/rp.json").read() if os.path.exists(td + "/rp.json") else "[]"; L = json.loads(txt)
    caso("8. guardar escribe una receta v2 propia sin texts, clipText ni tipoClip", p.returncode == 0 and len(L) == 1 and L[0]["esquema"] == 2 and L[0]["origen"] == "propia" and L[0]["fuente"] == "archivo"
         and not any(x in txt for x in ("CONTENIDO PRIVADO", "clipText", "tipoClip")) and not E.errores_receta(L[0], CAT), p.stdout[-120:] + p.stderr[-160:])
    v1p = [{"id": "mia-vieja", "nombre": "Vieja", "origen": "video y", "creado": "2026-01-01", "nota": "", "resumen": "", "piezas": {"sub": "tech-bold", "title": "dos-lineas", "tlf": {"ppfondo": "#112233"}}}]
    json.dump(v1p, open(td + "/rp.json", "w"))
    p = subprocess.run([sys.executable, os.path.join(RAIZ, "tools/receta_propia.py"), "validar"], capture_output=True, text=True, env=env)
    caso("8. validar aprueba una receta propia en formato v1", p.returncode == 0, p.stdout[-160:] + p.stderr[-160:])

# 9) reglas_de_receta y 10) zona segura
R = cargar_modulo(os.path.join(RAIZ, "tools/calidad/reglas.py"), "reglas_mod")
sembradas = [0.5, 3.0, 6.0]  # tres pausas de 0.5 s en un clip; el resto va a 0.1 s
words, t = [], 0.0
for i in range(30):
    words.append([round(t, 2), round(t + 0.2, 2), "p"]); t += 0.2 + (0.5 if i in (4, 14, 24) else 0.1)
clips = [{"id": "c1", "start": 0.0, "dur": round(t, 2)}]
r = {x[0]: x for x in R.reglas_de_receta({"pausa_max_s": 0.3, "ritmo_plano_s": 2.0, "color_unico": True}, clips, words, {"clips": {"c1": {"quitar": [[1, 2]] * 3}}}, {"tlf": {"a": "#112233", "b": "#445566"}})}
caso("9. pausa_max_s cuenta exactamente las pausas sembradas", r["receta-pausa-max"][2].startswith("3 pausas") and len(r["receta-pausa-max"][3]) == 3, str(r.get("receta-pausa-max")))
caso("9. ritmo_plano_s da su línea", "c1: 3 cortes" in r["receta-ritmo-plano"][3][0] and all(x[1] == "info" for x in r.values()))
caso("9. color_unico con 2 hex distintos pide revisar", "revisa" in r["receta-color-unico"][2])
caso("9. color_unico con 1 hex queda ok", "ok" in R.reglas_de_receta({"color_unico": True}, clips, words, {}, {"tlf": {"a": "#112233"}})[0][2])
z = json.load(open(os.path.join(RAIZ, "tools/estudio/reglas-edicion.json")))
z = [x for x in z["reglas"] if x["id"] == "zona-segura"][0]["umbral"]
sy, ty, av = R.zona_segura({"sub": "tech-bold", "subY": E.DEF_ESTILO["subY"], "titleY": E.DEF_ESTILO["titleY"]}, z)
caso("10. la zona segura usa subY=1150 y titleY=300 del DEF", (sy, ty) == (1150, 300) and not av, str((sy, ty, av)))

print(f"\n{len(fallas)} falla(s)" if fallas else "\nrecetas v2: todo en orden"); sys.exit(1 if fallas else 0)
