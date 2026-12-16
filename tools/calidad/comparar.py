#!/usr/bin/env python3
"""Compara una pieza del Estudio con el cuadro del reel del que salió, y (opcional) ajusta un parámetro hasta que coincidan.
Uso: python3 tools/calidad/comparar.py <caso> [--ajustar parametro:metrica] [--max 5] [--lado]
  caso: nombre en tools/calidad/casos/<caso>.json
  --ajustar gtam:ancho   repite el dibujo cambiando 'gtam' hasta que el ancho del texto coincida (±3 %) o se acaben las vueltas
  --lado                 deja una imagen con el original y nuestra pieza lado a lado
Mide lo mismo en los dos cuadros: caja de la tinta (relativa al cuadro), color de la tinta. Nunca guarda nada en tus selecciones."""
import json, os, socket, subprocess, sys, time
import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(AQUI, "..", "..")
sys.path.insert(0, AQUI)
from fuentes import cuadro, COLOR  # noqa

MASK_NUESTRO = {"rojo": lambda f: (f[..., 0] > 190) & (f[..., 1] < 70) & (f[..., 2] < 90), **COLOR}


def medir(f, mascara, caja=None):
    m = mascara(f).copy()
    if caja:  # solo cuenta la tinta dentro de esta caja (fracciones del cuadro)
        r = np.zeros_like(m); H_, W_ = m.shape; r[int(caja[1] * H_):int(caja[3] * H_), int(caja[0] * W_):int(caja[2] * W_)] = True; m &= r
    h0, w0 = m.shape; mx, my = int(w0 * .025), int(h0 * .025)
    m[:my] = False; m[-my:] = False; m[:, :mx] = False; m[:, -mx:] = False  # ignora bordes (esquinas redondeadas, marcos del video)
    if m.sum() < 30:
        return None
    ys, xs = np.nonzero(m)
    h, w = m.shape
    return {"x0": xs.min() / w, "x1": (xs.max() + 1) / w, "y0": ys.min() / h, "y1": (ys.max() + 1) / h,
            "ancho": (xs.max() + 1 - xs.min()) / w, "alto": (ys.max() + 1 - ys.min()) / h, "alto_w": (ys.max() + 1 - ys.min()) / w,  # alto_w: alto relativo al ANCHO, comparable entre cuadros de distinta forma
            "color": "#%02X%02X%02X" % tuple(int(v) for v in np.median(f[m], 0))}


def servidor():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close()
    proc = subprocess.Popen([sys.executable, "server.py", str(p)], cwd=os.path.join(ROOT, "videos/cv-v2"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        try:
            socket.create_connection(("127.0.0.1", p), 0.2).close(); return proc, p
        except OSError:
            time.sleep(0.1)
    proc.kill(); sys.exit("El servidor del Estudio no arrancó.")


def nuestro(puerto, caso_f, extra, salida):
    cmd = ["node", os.path.join(AQUI, "capturar.mjs"), str(puerto), caso_f, salida] + ([json.dumps(extra)] if extra else [])
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if r.returncode:
        sys.exit(r.stderr.strip() or "No pude dibujar la pieza.")
    return np.array(Image.open(salida).convert("RGB")).astype(int)


def main():
    a = sys.argv[1:]
    nombre = a[0]; caso_f = os.path.join(AQUI, "casos", nombre + ".json"); caso = json.load(open(caso_f))
    ajustar = a[a.index("--ajustar") + 1] if "--ajustar" in a else None
    vueltas = int(a[a.index("--max") + 1]) if "--max" in a else 5
    ref_f = cuadro(os.path.join(ROOT, caso["referencia"]["video"]), caso["referencia"]["t"])
    cj = caso["referencia"]["caja"]; H, W = ref_f.shape[:2]
    ref = medir(ref_f, COLOR[caso["referencia"]["color"]], cj)
    if not ref:
        sys.exit("No encontré la tinta en el cuadro del original.")
    proc, puerto = servidor(); salida = os.path.join("/tmp", f"cal_{nombre}.png")
    try:
        extra = {}; hist = []
        for v in range(vueltas if ajustar else 1):
            img = nuestro(puerto, caso_f, extra, salida)
            nue = medir(img, MASK_NUESTRO[caso["nuestro"]["color"]], caso["nuestro"].get("caja"))
            if not nue:
                sys.exit("No encontré nuestra pieza en el cuadro dibujado.")
            if not ajustar:
                break
            par, met = ajustar.split(":"); actual = {**caso.get("tlf", {}), **extra}.get(par)
            if actual is None:  # valor por defecto del Estudio (TLF0)
                import re
                m = re.search(r"const TLF0=\{(.*?)\};", open(os.path.join(ROOT, "tools/estudio/estudio.html"), encoding="utf-8").read(), re.S)
                mv = re.search(r"\b" + par + r":(-?[0-9.]+)", m.group(1)) if m else None
                if not mv:
                    sys.exit(f"No encontré el parámetro {par} en TLF0.")
                actual = float(mv.group(1))
            err = ref[met] / nue[met]
            hist.append((v + 1, round(actual, 3), round(nue[met], 4), round(ref[met], 4)))
            if abs(err - 1) <= 0.03:
                break
            extra[par] = round(actual * err, 3)
        print(f"Caso: {nombre}  ({caso['descripcion']})")
        print(f"{'métrica':<10}{'original':>12}{'nuestra':>12}{'diferencia':>13}")
        for k in ("ancho", "alto_w", "x0", "y0"):
            d = (nue[k] - ref[k]) / ref[k] * 100 if ref[k] else 0
            print(f"{k:<10}{ref[k]:>12.3f}{nue[k]:>12.3f}{d:>+12.1f}%  {('ok' if abs(d) <= 5 else 'REVISAR') if k in ('ancho', 'alto_w') else ('(posición: se elige en el Estudio)')}")
        print(f"color      {ref['color']:>12}{nue['color']:>12}   {'adaptado a la marca' if caso['nuestro'].get('color_marca') else ''}")
        if ajustar:
            print("vueltas (n, valor probado, métrica nuestra, métrica original):", hist)
            print(f"Valor recomendado para {ajustar.split(':')[0]}: {extra.get(ajustar.split(':')[0], caso.get('tlf', {}).get(ajustar.split(':')[0]))}")
        if "--lado" in a:
            h = 640; r_im = Image.fromarray(ref_f.astype(np.uint8)); n_im = Image.fromarray(img.astype(np.uint8))
            r_im = r_im.resize((int(r_im.width * h / r_im.height), h)); n_im = n_im.resize((int(n_im.width * h / n_im.height), h))
            o = Image.new("RGB", (r_im.width + n_im.width + 20, h), (30, 30, 30)); o.paste(r_im, (0, 0)); o.paste(n_im, (r_im.width + 20, 0))
            dest = os.path.join(ROOT, "referencias", f"comparacion_{nombre}.png"); o.save(dest); print("Imagen lado a lado:", dest)
    finally:
        proc.kill()


main()
