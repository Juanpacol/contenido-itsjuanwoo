#!/usr/bin/env python3
"""Verdad de terreno de los títulos de un reel: prepara hojas para etiquetar y evalúa la capa `titulos` de medidas.py. SOLO LEE el reel.

Uso:
  python3 tools/calidad/verdad_titulos.py preparar <reel.mp4> [--salida dir] [--n 25] [--controles 10] [--voz palabras.json]
      mide subtítulos (para conocer su banda) y títulos; toma `n` títulos repartidos y `controles` instantes SIN título medido.
      Escribe hoja-NN.png (cuadro a mitad de cada título con la caja medida en rojo; los controles sin caja) y verdad.json.
  python3 tools/calidad/verdad_titulos.py evaluar <verdad.json>
      precisión (es_titulo), cajas correctas y títulos que se perdieron (controles con título visible).
Etiquetar títulos: es_titulo=true si el texto dentro de la caja roja es un título o texto grande puesto por la edición (gancho, encabezado de sección, palabra clave
grande); false si es texto de una captura o menú, un logo, una marca de agua, un subtítulo de la voz o nada. texto=lo que dice; caja_ok=true|false (¿cubre todo el título?).
Controles: hay_titulo=true|false (¿se ve algún título o texto grande de edición, sin contar subtítulos?).
"""
import argparse, json, pathlib, random, subprocess, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import verdad_subtitulos as VS


def preparar(a):
    from PIL import Image, ImageDraw
    reel = pathlib.Path(a.reel); out = pathlib.Path(a.salida or reel.with_suffix("") / "verdad-titulos"); out.mkdir(parents=True, exist_ok=True)
    M = VS.modulo("medidas", "tools/medidas.py"); ctx = {"reel": reel}
    voz = VS.cargar_voz(reel, a.voz)
    if voz: ctx["transcripcion"] = voz
    else: print("AVISO: sin transcripción (palabras.json): se mide sin el filtro por voz, no como medidas.py")
    M.capa_subtitulos(ctx); cap = M.capa_titulos(ctx); d = cap["datos"]
    if not d or not d.get("titulos"): print("no se midieron títulos:", cap["no_medido"][0]["causa"]); return 1
    ts = d["titulos"]; k = max(1, len(ts) // a.n); elegidos = ts[::k][:a.n]
    dur = float(json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(reel)], capture_output=True, text=True).stdout)["format"]["duration"])
    rnd = random.Random(7); controles = []
    for _ in range(5000):   # acotado: si un título cubre todo el reel no hay instantes sin título y no debe quedar en bucle
        if len(controles) >= a.controles: break
        t = round(rnd.uniform(0.3, dur - 0.3), 2)
        if not any(s["t"] - 0.15 <= t <= s["fin"] + 0.15 for s in ts): controles.append(t)
    items = [("T", i, (s["t"] + s["fin"]) / 2, s["caja"]) for i, s in enumerate(elegidos)] + [("C", i, t, None) for i, t in enumerate(sorted(controles))]
    hojas = []
    for h in range(0, len(items), 8):
        celdas = []
        for tipo, i, t, caja in items[h:h + 8]:
            raw, w = VS.cuadro(reel, t); alto = len(raw) // (3 * w) if raw else 480
            im = Image.frombytes("RGB", (w, alto), raw) if raw and len(raw) == 3 * w * alto else Image.new("RGB", (w, alto))
            c = Image.new("RGB", (w, alto + 14), (30, 30, 30)); c.paste(im, (0, 14)); dr = ImageDraw.Draw(c)
            if caja: dr.rectangle([caja[0] * w, 14 + caja[1] * alto, (caja[0] + caja[2]) * w, 14 + (caja[1] + caja[3]) * alto], outline=(255, 0, 0), width=2)
            dr.text((3, 1), f"{tipo}{i} {t:.2f}s", fill=(255, 255, 0)); celdas.append(c)
        cw, ch = celdas[0].size; hoja = Image.new("RGB", (4 * cw, 2 * ch), (0, 0, 0))
        for j, c in enumerate(celdas): hoja.paste(c, ((j % 4) * cw, (j // 4) * ch))
        nombre = f"hoja-{h // 8 + 1:02d}.png"; hoja.save(out / nombre); hojas.append(nombre)
    ver = {"reel": str(reel), "version": 1, "como_etiquetar": __doc__.split("Etiquetar títulos:")[1].strip(),
           "titulos": [{"id": f"T{i}", "t": round((s["t"] + s["fin"]) / 2, 2), "texto_medido": s["texto"], "lineas": s["lineas"], "entrada": s["entrada"], "caja": s["caja"], "hoja": hojas[i // 8], "es_titulo": None, "texto": None, "caja_ok": None} for i, s in enumerate(elegidos)],
           "controles": [{"id": f"C{i}", "t": t, "hoja": hojas[(len(elegidos) + i) // 8], "hay_titulo": None} for i, t in enumerate(sorted(controles))], "n_medidos": len(ts)}
    json.dump(ver, open(out / "verdad.json", "w"), ensure_ascii=False, indent=1)
    print(f"{len(elegidos)} de {len(ts)} títulos y {len(controles)} controles en {len(hojas)} hojas -> {out}"); return 0


def evaluar(a):
    v = json.load(open(a.verdad)); s = v["titulos"]; c = v["controles"]
    pend = [x for x in s if x["es_titulo"] is None] + [x for x in c if x["hay_titulo"] is None]
    if pend: print(f"AVISO: {len(pend)} elementos sin etiquetar")
    es = [x for x in s if x["es_titulo"] is not None]; ok = [x for x in es if x["es_titulo"]]
    print(f"títulos medidos que son título: {len(ok)} de {len(es)} ({len(ok) / max(len(es), 1):.0%}) de {v.get('n_medidos')} medidos en total")
    cj = [x for x in ok if x["caja_ok"] is not None]; print(f"cajas que cubren el título: {sum(bool(x['caja_ok']) for x in cj)} de {len(cj)}")
    ct = [x for x in c if x["hay_titulo"] is not None]; print(f"controles (instantes sin título medido): {sum(bool(x['hay_titulo']) for x in ct)} de {len(ct)} tenían un título visible (títulos que se perdieron)")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("preparar"); p.add_argument("reel"); p.add_argument("--salida"); p.add_argument("--n", type=int, default=25); p.add_argument("--controles", type=int, default=10); p.add_argument("--voz"); p.set_defaults(f=preparar)
    e = sp.add_parser("evaluar"); e.add_argument("verdad"); e.set_defaults(f=evaluar)
    a = ap.parse_args(); return a.f(a)


if __name__ == "__main__":
    sys.exit(main())
