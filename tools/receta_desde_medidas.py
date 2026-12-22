#!/usr/bin/env python3
"""Genera un BORRADOR de receta v2 a partir de referencias/<reel>/medidas.json (solo lee; no toca recetas/index.json).

Uso: python3 tools/receta_desde_medidas.py <medidas.json> --id <id> [--creador X] [--link URL] [--salida borrador.json]

Solo pasa a la receta lo que el código midió: reglas_medibles.ritmo_plano_s (duración media de plano) y pausa_max_s, más un
resumen de medidas. Las categorías quedan en null y marcadas en `piezas_sin_clasificar`: ningún código decide qué pieza es, eso lo hace la clasificación con visión o una persona.
Única excepción: `sub`, `title` y `trans` (por el tipo de unión medido) reciben una PROPUESTA (el estilo calibrado más parecido) con su confianza en `propuestas`: subtítulos por color del texto, mayúsculas, tamaño y palabras; título (el del gancho) por cómo entra y su tamaño. Aquí null significa «sin clasificar», no «apagada»: el borrador no se aplica
en el Estudio hasta que se complete. Lo que no se midió y lo que no se derivó queda en `no_medido` y `no_derivado`.
"""
import argparse, datetime, importlib.util, json, pathlib, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def cargar(nombre, ruta):
    sp = importlib.util.spec_from_file_location(nombre, RAIZ / ruta); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


def _rgb(h): return [int(h[i:i + 2], 16) for i in (1, 3, 5)] if h else None


def elegir_estilos(sb, catalogo, k=3):
    """Ordena los estilos de subtítulo calibrados por parecido con lo medido. Puntaje (menor es mejor): distancia de color del texto (0 a 1) + 0.5 si no coinciden las
    mayúsculas + 0.3 por el logaritmo de la escala que haría falta + 0.2 por el logaritmo de la diferencia de palabras. Solo mira rasgos medibles: la fuente, la sombra y la
    caja no se miden, así que dos estilos con color y tamaño parecidos quedan empatados. Devuelve (lista de {id, puntaje}, confianza)."""
    import math
    out = []
    for p in catalogo["piezas"]["sub"]:
        c = p.get("calibracion")
        if not c or not c.get("alto_px"): continue
        d = 0.0; a, b = _rgb(sb.get("color_texto")), _rgb(c.get("color_texto"))
        d += 0.05 if p.get("param_color_texto") else ((math.dist(a, b) / 441.7) if a and b else 0.3)   # con control de color, la receta aplica el color medido
        if sb.get("mayusculas") is not None and c.get("mayusculas") is not None and (sb["mayusculas"] >= 0.5) != c["mayusculas"]: d += 0.5
        d += 0.3 * abs(math.log(sb["alto_px_a_1080"] / c["alto_px"]))
        d += 0.2 * abs(math.log(max(sb["palabras_por_subtitulo"], 1) / max(c.get("palabras") or 1, 1)))
        out.append({"id": p["id"], "puntaje": round(d, 3)})
    out.sort(key=lambda x: x["puntaje"])
    if not out: return [], "ninguna"
    margen = (out[1]["puntaje"] - out[0]["puntaje"]) if len(out) > 1 else 1
    empatados = sum(1 for x in out if x["puntaje"] - out[0]["puntaje"] < 0.08)
    return out[:k], ("media" if (out[0]["puntaje"] < 0.35 and margen >= 0.08) else "baja") + f" ({empatados} estilos empatados a menos de 0.08)"


def gancho(tit):
    """El título del gancho: el primero que empieza antes de 2 s y dura al menos 1 s. None si no hay."""
    c = [t for t in (tit or {}).get("titulos", []) if t["t"] <= 2.0 and t["dur_s"] >= 1.0]
    return min(c, key=lambda t: t["t"]) if c else None


def elegir_titulos(g, catalogo, k=3):
    """Ordena los estilos de título calibrados por parecido con el gancho medido: 0 si entra igual (de golpe, por líneas o progresiva) y 1 si no, más 0.3 por el logaritmo de la
    escala necesaria. No se compara el número de líneas (depende del texto) ni la fuente, el color o el efecto (no se miden)."""
    import math
    out = []
    for p in catalogo["piezas"]["title"]:
        c = p.get("calibracion")
        if not c or not c.get("alto_linea_px"): continue
        out.append({"id": p["id"], "puntaje": round((0 if c.get("entrada") == g["entrada"] else 1) + 0.3 * abs(math.log(g["alto_linea_px_a_1080"] / c["alto_linea_px"])), 3)})
    out.sort(key=lambda x: x["puntaje"])
    if not out: return [], "ninguna"
    emp = sum(1 for x in out if x["puntaje"] - out[0]["puntaje"] < 0.08)
    return out[:k], ("media" if emp <= 2 else "baja") + f" ({emp} estilos empatados a menos de 0.08)"


PIEZA_UNION = {("disuelto", None): "fade-through", ("destello", "blanco"): "flash-through-white", ("destello", "negro"): "fade-through",
               ("empuje", "vertical"): "empuje-abajo", ("empuje", "horizontal"): "whip-pan-cut"}


def elegir_union(cortes, min_medidos=3, min_firma=0.25):
    """Propone la pieza `trans` desde cortes[].tipo_union. Si una unión que no es corte seco llega a min_firma de las medidas, esa es la firma del reel;
    si no, corte-limpio. Umbrales sin validar con reels etiquetados. Devuelve None si hay menos de min_medidos uniones medidas."""
    med = [(c["tipo_union"]["valor"], c["tipo_union"].get("detalle")) for c in cortes if (c.get("tipo_union") or {}).get("valor")]
    if len(med) < min_medidos: return None
    cuenta = {}
    for v, d in med: cuenta[(v, d)] = cuenta.get((v, d), 0) + 1
    firma = max(((k, n) for k, n in cuenta.items() if k[0] != "corte_seco"), key=lambda x: x[1], default=None)
    if firma and firma[1] / len(med) >= min_firma:
        return {"id": PIEZA_UNION.get(firma[0], "fade-through"), "confianza": "media" if firma[1] / len(med) >= 0.5 else "baja", "tipo": firma[0][0], "detalle": firma[0][1],
                "uniones": {f"{v}{':' + d if d else ''}": n for (v, d), n in cuenta.items()}, "medidas": len(med),
                "nota": "propuesta por código a partir del tipo de unión de cada corte; sin validar con reels etiquetados; revisar"}
    return {"id": "corte-limpio", "confianza": "media" if cuenta.get(("corte_seco", None), 0) / len(med) >= 0.75 else "baja", "tipo": "corte_seco", "detalle": None,
            "uniones": {f"{v}{':' + d if d else ''}": n for (v, d), n in cuenta.items()}, "medidas": len(med),
            "nota": "casi todas las uniones medidas son corte seco; revisar"}


def borrador(m, id_, creador, link, E):
    c = m["capas"]; pl = c["planos"]["datos"]; pa = c["pausas"]["datos"]; ed = c["edicion"]["datos"]; co = c["colores"]["datos"]; tx = c["texto"]["datos"]
    todos = pl.get("todos") or {}; conf = pl.get("confirmados")
    dudosos = sum(1 for x in pl.get("cortes", []) if x.get("estado") == "dudoso")
    sb = (c.get("subtitulos") or {}).get("datos") or {}; g = gancho((c.get("titulos") or {}).get("datos"))
    parametros = {"sub": {"palabras": max(1, round(sb["palabras_por_subtitulo"])), "alto_px": sb["alto_px_a_1080"], "centro": sb["y_centro"]}} if sb.get("n_subtitulos") else {}
    if g: parametros["title"] = {"alto_px": g["alto_linea_px_a_1080"], "centro": g["y_centro"], "entrada": g["entrada"], "lineas": g["lineas"]}
    parametros = parametros or None
    cat = json.load(open(RAIZ / "tools/estudio/catalogo.json"))
    prop_t, conf_t = elegir_titulos(g, cat) if g else ([], "ninguna")
    propuestas, conf = (elegir_estilos(sb, cat) if sb.get("n_subtitulos") else ([], "ninguna"))
    piezas = {k: None for k in E.CATEGORIAS}
    piezas.update({k: E.DEF_ESTILO[k] for k in E.AJUSTES})
    if propuestas: piezas["sub"] = propuestas[0]["id"]
    if prop_t: piezas["title"] = prop_t[0]["id"]
    prop_u = elegir_union(pl.get("cortes", []))
    if prop_u and prop_u["id"] in {p["id"] for p in cat["piezas"]["trans"]}: piezas["trans"] = prop_u["id"]
    else: prop_u = None
    color_aplicado = None
    if propuestas and sb.get("color_texto"):
        par = next((p.get("param_color_texto") for p in cat["piezas"]["sub"] if p["id"] == propuestas[0]["id"]), None)
        if par: piezas["tlf"] = {par: sb["color_texto"]}; color_aplicado = {par: sb["color_texto"]}
    medidas = {"duracion_s": m.get("duracion_s"), "planos": todos.get("planos"), "planos_por_minuto": todos.get("planos_por_minuto"),
               "dur_mediana_s": todos.get("dur_mediana_s"), "dur_max_s": todos.get("dur_max_s"),
               "cortes_dudosos": dudosos, "scenedetect_disponible": conf is not None,
               "cortes_en_pausas": (ed.get("cortes_en_pausas") or {}).get("fraccion"), "n_pausas_mayores_al_umbral": pa.get("n_pausas"),
               "idioma": (pa.get("idioma") or {}).get("valor"), "colores_dominantes": [x["hex"] for x in (co.get("entorno") or [])[:5]],
               "texto_y_centro_mediana": tx.get("y_centro_mediana"), "umbrales": m.get("umbrales")}
    no_med = [{"capa": n, **x} for n, cap in c.items() for x in cap.get("no_medido", [])]
    return {"esquema": 2, "origen": "referente", "id": id_, "nombre": creador or id_, "creador": creador or "", "link": link or "", "fuente": link or "",
            "fecha": datetime.date.today().isoformat(), "tema": "", "borrador": True,
            "resumen": "Borrador generado por código desde medidas.json: solo lo medido. Las piezas están sin clasificar.",
            "piezas": piezas, **({"parametros": parametros} if parametros else {}), "piezas_sin_clasificar": [k for k in E.CATEGORIAS if piezas[k] is None], "propuestas": {**({"sub": {"candidatos": propuestas, "confianza": conf, "color_aplicado": color_aplicado, "nota": "propuesta por código a partir de color del texto, mayúsculas, tamaño y palabras; revisar"}} if propuestas else {}), **({"title": {"candidatos": prop_t, "confianza": conf_t, "nota": "propuesta por código a partir de cómo entra el gancho y su tamaño; revisar"}} if prop_t else {}), **({"trans": prop_u} if prop_u else {})}, "reglas": [], "medidas": medidas,
            "reglas_medibles": {"ritmo_plano_s": todos.get("dur_media_s"), "pausa_max_s": pa.get("pausa_max_s")},
            "no_medido": no_med,
            "no_derivado": ["color_unico (no hay una medida clara)", "subY y titleY (la conversión de la altura del texto a píxeles no está verificada)",
                            "tiempos.momentos y tiempos.escini (requieren saber qué efecto es y dónde)", "colores por rol (no se asigna sin clasificar)"]}


def main():
    ap = argparse.ArgumentParser(description="Borrador de receta v2 desde medidas.json (solo lee).")
    ap.add_argument("medidas"); ap.add_argument("--id", required=True); ap.add_argument("--creador"); ap.add_argument("--link"); ap.add_argument("--salida")
    a = ap.parse_args(); ruta = pathlib.Path(a.medidas)
    if not ruta.exists(): print("no existe", ruta, file=sys.stderr); return 1
    m = json.load(open(ruta)); E = cargar("receta_esquema", "tools/receta_esquema.py")
    if m.get("version") != 1: print("medidas.json: versión no soportada", m.get("version"), file=sys.stderr); return 1
    r = borrador(m, a.id, a.creador, a.link, E)
    cat = json.load(open(RAIZ / "tools/estudio/catalogo.json")); err = E.errores_receta(r, cat)
    if err: print("el borrador no cumple el formato v2:\n  " + "\n  ".join(err), file=sys.stderr); return 1
    out = pathlib.Path(a.salida) if a.salida else ruta.with_name("receta-borrador.json")
    json.dump(r, open(out, "w"), ensure_ascii=False, indent=1)
    print(f"borrador escrito en {out}: ritmo_plano_s={r['reglas_medibles']['ritmo_plano_s']}, pausa_max_s={r['reglas_medibles']['pausa_max_s']}; piezas sin clasificar")
    return 0


if __name__ == "__main__":
    sys.exit(main())
