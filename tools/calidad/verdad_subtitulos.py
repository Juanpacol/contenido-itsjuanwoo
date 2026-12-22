#!/usr/bin/env python3
"""Verdad de terreno de los subtítulos de un reel: prepara hojas para etiquetar y evalúa la capa `subtitulos` de medidas.py. SOLO LEE el reel.

Uso:
  python3 tools/calidad/verdad_subtitulos.py preparar <reel.mp4> [--salida dir] [--n 25] [--controles 10]
      mide los subtítulos (capa_subtitulos), toma `n` segmentos repartidos por el reel y `controles` instantes SIN segmento detectado.
      Escribe hoja-NN.png (cuadro de mitad de segmento con la caja medida en rojo; los controles van sin caja) y verdad.json.
  python3 tools/calidad/verdad_subtitulos.py evaluar <verdad.json>
      precisión (es_subtitulo), cajas correctas (caja_ok) y cobertura estimada con los controles (hay_subtitulo).
Etiquetar subtitulos: es_subtitulo=true|false (¿lo que está dentro de la caja roja es un subtítulo de las palabras que se dicen?), texto=lo que dice
de verdad, caja_ok=true|false (¿la caja roja cubre el texto?). Etiquetar controles: hay_subtitulo=true|false (¿se ve algún subtítulo en el cuadro?).
La verdad solo mide posición, texto y presencia; los tiempos de inicio y fin no se pueden comprobar con un cuadro.
"""
import argparse, importlib.util, json, pathlib, random, subprocess, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent.parent


def modulo(nombre, ruta):
    sp = importlib.util.spec_from_file_location(nombre, RAIZ / ruta); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


def cuadro(reel, t, ancho=270):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(max(0, t)), "-i", str(reel), "-frames:v", "1", "-vf", f"scale={ancho}:-2", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    return p.stdout, ancho


def cargar_voz(reel, voz=None):
    """Transcripción para el filtro por voz: --voz, o palabras.json junto al reel (el que escribe medidas.py). Sin ella la medición NO es la del flujo real (no descarta texto de capturas ni de menús)."""
    r = pathlib.Path(voz) if voz else pathlib.Path(reel).with_suffix("") / "palabras.json"
    return json.load(open(r)) if r.exists() else None


def preparar(a):
    from PIL import Image, ImageDraw
    reel = pathlib.Path(a.reel); out = pathlib.Path(a.salida or reel.with_suffix("") / "verdad-subtitulos"); out.mkdir(parents=True, exist_ok=True)
    M = modulo("medidas", "tools/medidas.py"); voz = cargar_voz(reel, a.voz); ctx = {"reel": reel, **({"transcripcion": voz} if voz else {})}
    if not voz: print("AVISO: sin transcripción (palabras.json): se mide sin el filtro por voz, no como medidas.py")
    cap = M.capa_subtitulos(ctx); d = cap["datos"]
    if not d: print("no se midieron subtítulos:", cap["no_medido"][0]["causa"]); return 1
    segs = d["subtitulos"]; k = max(1, len(segs) // a.n); elegidos = segs[::k][:a.n]
    dur = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(reel)], capture_output=True, text=True).stdout)["format"]["duration"]
    rnd = random.Random(7); controles = []
    while len(controles) < a.controles:
        t = round(rnd.uniform(0.3, float(dur) - 0.3), 2)
        if not any(s["t"] - 0.15 <= t <= s["fin"] + 0.15 for s in segs): controles.append(t)
    items = [("S", i, s["t"] + s["dur_s"] / 2, s["caja"]) for i, s in enumerate(elegidos)] + [("C", i, t, None) for i, t in enumerate(sorted(controles))]
    hojas = []
    for h in range(0, len(items), 8):
        celdas = []
        for tipo, i, t, caja in items[h:h + 8]:
            raw, w = cuadro(reel, t); alto = len(raw) // (3 * w) if raw else 480
            im = Image.frombytes("RGB", (w, alto), raw) if raw and len(raw) == 3 * w * alto else Image.new("RGB", (w, alto))
            c = Image.new("RGB", (w, alto + 14), (30, 30, 30)); c.paste(im, (0, 14)); dr = ImageDraw.Draw(c)
            if caja: dr.rectangle([caja[0] * w, 14 + caja[1] * alto, (caja[0] + caja[2]) * w, 14 + (caja[1] + caja[3]) * alto], outline=(255, 0, 0), width=2)
            dr.text((3, 1), f"{tipo}{i} {t:.2f}s", fill=(255, 255, 0)); celdas.append(c)
        cw, ch = celdas[0].size; hoja = Image.new("RGB", (4 * cw, 2 * ch), (0, 0, 0))
        for j, c in enumerate(celdas): hoja.paste(c, ((j % 4) * cw, (j // 4) * ch))
        nombre = f"hoja-{h // 8 + 1:02d}.png"; hoja.save(out / nombre); hojas.append(nombre)
    ver = {"reel": str(reel), "version": 1, "como_etiquetar": __doc__.split("Etiquetar subtitulos:")[1].split("La verdad")[0].strip(),
           "subtitulos": [{"id": f"S{i}", "t": round(s["t"] + s["dur_s"] / 2, 2), "texto_medido": s["texto"], "caja": s["caja"], "hoja": hojas[i // 8], "es_subtitulo": None, "texto": None, "caja_ok": None} for i, s in enumerate(elegidos)],
           "controles": [{"id": f"C{i}", "t": t, "hoja": hojas[(len(elegidos) + i) // 8], "hay_subtitulo": None} for i, t in enumerate(sorted(controles))],
           "banda": {"y_centro": d["y_centro"], "alto_caja": d["alto_caja"], "n_subtitulos": d["n_subtitulos"]}}
    json.dump(ver, open(out / "verdad.json", "w"), ensure_ascii=False, indent=1)
    print(f"{len(elegidos)} subtítulos y {len(controles)} controles en {len(hojas)} hojas -> {out}"); return 0


def evaluar(a):
    v = json.load(open(a.verdad)); s = v["subtitulos"]; c = v["controles"]
    pend = [x for x in s if x["es_subtitulo"] is None] + [x for x in c if x["hay_subtitulo"] is None]
    if pend: print(f"AVISO: {len(pend)} elementos sin etiquetar")
    es = [x for x in s if x["es_subtitulo"] is not None]; ok = [x for x in es if x["es_subtitulo"]]
    print(f"subtítulos medidos que son subtítulo: {len(ok)} de {len(es)} ({len(ok) / max(len(es), 1):.0%})")
    cj = [x for x in ok if x["caja_ok"] is not None]; print(f"cajas que cubren el texto: {sum(bool(x['caja_ok']) for x in cj)} de {len(cj)}")
    ct = [x for x in c if x["hay_subtitulo"] is not None]; perdidos = sum(bool(x["hay_subtitulo"]) for x in ct)
    print(f"controles (instantes sin segmento medido): {perdidos} de {len(ct)} tenían subtítulo visible (subtítulos que se perdieron)")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("preparar"); p.add_argument("reel"); p.add_argument("--salida"); p.add_argument("--voz", help="palabras.json (por defecto el del reel)"); p.add_argument("--n", type=int, default=25); p.add_argument("--controles", type=int, default=10); p.set_defaults(f=preparar)
    e = sp.add_parser("evaluar"); e.add_argument("verdad"); e.set_defaults(f=evaluar)
    a = ap.parse_args(); return a.f(a)


if __name__ == "__main__":
    sys.exit(main())
