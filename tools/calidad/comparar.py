#!/usr/bin/env python3
"""Compara una pieza del Estudio con el cuadro del reel del que salió, y (opcional) ajusta un parámetro hasta que coincidan.
Uso: python3 tools/calidad/comparar.py <caso> [--ajustar parametro:metrica] [--max 5] [--lado]
  caso: nombre en tools/calidad/casos/<caso>.json
  --ajustar gtam:ancho   repite el dibujo cambiando 'gtam' hasta que el ancho del texto coincida (±3 %) o se acaben las vueltas
  --lado                 deja una imagen con el original y nuestra pieza lado a lado
  --superponer           deja una imagen con las dos siluetas una sobre otra (rojo: solo el original, azul: solo la nuestra, blanco: coinciden)
                         y una mezcla al 50 % de los recortes; imprime el solape (IoU) de las siluetas
Mide lo mismo en los dos cuadros: caja de la tinta (relativa al cuadro), color de la tinta. Nunca guarda nada en tus selecciones."""
import json, os, socket, subprocess, sys, time
import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(AQUI, "..", "..")
sys.path.insert(0, AQUI)
from fuentes import cuadro, COLOR  # noqa

MASK_NUESTRO = {"rojo": lambda f: (f[..., 0] > 190) & (f[..., 1] < 70) & (f[..., 2] < 90), **COLOR}


def tinta(f, mascara, caja=None):
    """Máscara booleana de la tinta del cuadro (dentro de la caja, sin los bordes del video)."""
    m = mascara(f).copy()
    if caja:  # solo cuenta la tinta dentro de esta caja (fracciones del cuadro)
        r = np.zeros_like(m); H_, W_ = m.shape; r[int(caja[1] * H_):int(caja[3] * H_), int(caja[0] * W_):int(caja[2] * W_)] = True; m &= r
    h0, w0 = m.shape; mx, my = int(w0 * .025), int(h0 * .025)
    m[:my] = False; m[-my:] = False; m[:, :mx] = False; m[:, -mx:] = False  # ignora bordes (esquinas redondeadas, marcos del video)
    return m


def medir(f, mascara, caja=None):
    m = tinta(f, mascara, caja)
    if m.sum() < 30:
        return None
    ys, xs = np.nonzero(m)
    h, w = m.shape
    return {"x0": xs.min() / w, "x1": (xs.max() + 1) / w, "y0": ys.min() / h, "y1": (ys.max() + 1) / h,
            "ancho": (xs.max() + 1 - xs.min()) / w, "alto": (ys.max() + 1 - ys.min()) / h, "alto_w": (ys.max() + 1 - ys.min()) / w,  # alto_w: alto relativo al ANCHO, comparable entre cuadros de distinta forma
            "color": "#%02X%02X%02X" % tuple(int(v) for v in np.median(f[m], 0))}


def superponer(ref_f, ref_m, nue_f, nue_m, destino):
    """Alinea nuestra silueta con la del original (misma esquina superior izquierda de la caja y mismo ANCHO) y dibuja:
    izquierda = siluetas (rojo: solo el original, azul: solo la nuestra, blanco: coinciden), derecha = mezcla al 50 % de los recortes.
    Devuelve el solape IoU (coinciden / cualquiera de las dos). Depende de ese alineado: no es una medida absoluta de parecido."""
    from PIL import ImageDraw
    def caja_de(m):
        ys, xs = np.nonzero(m); return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    rx0, ry0, rx1, ry1 = caja_de(ref_m); nx0, ny0, nx1, ny1 = caja_de(nue_m)
    wr, hr = rx1 - rx0, ry1 - ry0
    esc = wr / (nx1 - nx0); wn, hn = wr, max(1, int(round((ny1 - ny0) * esc)))  # nuestra, escalada al ancho del original
    n_m = np.array(Image.fromarray((nue_m[ny0:ny1, nx0:nx1] * 255).astype(np.uint8)).resize((wn, hn), Image.NEAREST)) > 127
    n_rgb = np.array(Image.fromarray(nue_f[ny0:ny1, nx0:nx1].astype(np.uint8)).resize((wn, hn), Image.LANCZOS)).astype(float)
    H = max(hr, hn)
    R = np.zeros((H, wr), bool); N = np.zeros((H, wr), bool); R[:hr] = ref_m[ry0:ry1, rx0:rx1]; N[:hn] = n_m
    Rrgb = np.full((H, wr, 3), 40.0); Nrgb = np.full((H, wr, 3), 40.0); Rrgb[:hr] = ref_f[ry0:ry1, rx0:rx1]; Nrgb[:hn] = n_rgb
    iou = (R & N).sum() / max((R | N).sum(), 1)
    sil = np.full((H, wr, 3), 25, np.uint8); sil[R & ~N] = (255, 70, 70); sil[N & ~R] = (70, 140, 255); sil[R & N] = (255, 255, 255)
    mez = (0.5 * Rrgb + 0.5 * Nrgb).astype(np.uint8)
    A, B = Image.fromarray(sil), Image.fromarray(mez)
    z = min(3, max(1, 900 // (wr * 2 + 30)))
    A, B = A.resize((wr * z, H * z), Image.NEAREST), B.resize((wr * z, H * z), Image.NEAREST)
    o = Image.new("RGB", (A.width + B.width + 30, B.height + 44), (30, 30, 30)); o.paste(A, (0, 44)); o.paste(B, (A.width + 30, 44))
    d = ImageDraw.Draw(o)
    d.text((4, 4), "siluetas: rojo = solo el original · azul = solo la nuestra · blanco = coinciden", fill=(220, 220, 220))
    d.text((A.width + 34, 4), "mezcla 50 %% (original + nuestra) · solape %.0f %%" % (iou * 100), fill=(220, 220, 220))
    o.save(destino)
    return iou


def proyecto_neutro(fuentes=False):
    """Proyecto temporal con un video sintético, para piezas que alteran el video de atrás y no deben dibujarse sobre el tuyo. Devuelve su carpeta."""
    d = os.path.join(ROOT, "videos", f"zz-neutro-{os.getpid()}"); os.makedirs(d)
    for n, o in (("server.py", "../../tools/estudio/server.py"), ("estudio.html", "../../tools/estudio/estudio.html")): os.symlink(o, os.path.join(d, n))
    if fuentes: os.makedirs(os.path.join(d, "assets")); os.symlink("../../../assets/fonts", os.path.join(d, "assets", "fonts"))  # "fuentes": true → las letras reales, no las del sistema
    clip = os.path.join(d, "neutro.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=duration=30:size=540x960:rate=30", "-f", "lavfi", "-i", "sine=frequency=300:duration=30", "-c:v", "libx264", "-c:a", "aac", "-shortest", clip], check=True)
    subprocess.run([sys.executable, os.path.join(ROOT, "tools/ingestar_toma.py"), d, clip, "--nombre", "neutro", "--sin-transcribir"], capture_output=True, check=True)
    import shutil; shutil.copy(os.path.join(d, "estudio-data.json"), os.path.join(d, "estudio-data-cortado.json")); os.remove(clip)
    return d


def servidor(proyecto=None):
    # proyecto: carpeta donde corre el servidor (por defecto tu video cv-v2; COMPARAR_PROYECTO la cambia)
    p0 = proyecto or os.path.join(ROOT, os.environ.get("COMPARAR_PROYECTO", "videos/cv-v2"))
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close()
    proc = subprocess.Popen([sys.executable, "server.py", str(p)], cwd=p0, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        try:
            socket.create_connection(("127.0.0.1", p), 0.2).close(); return proc, p
        except OSError:
            time.sleep(0.1)
    proc.kill(); sys.exit("El servidor del Estudio no arrancó.")


def nuestro(puerto, caso_f, extra, salida):
    cmd = ["node", os.path.join(AQUI, "capturar.mjs"), str(puerto), caso_f, salida] + ([json.dumps(extra)] if extra else [])
    for intento in range(3):  # la página del Estudio a veces carga lenta y la captura falla: se reintenta
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if not r.returncode:
            break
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
    neutro = proyecto_neutro(caso.get("fuentes")) if caso.get("neutro") else None   # "neutro": true → el caso se dibuja sobre un video sintético propio, nunca sobre el tuyo
    proc, puerto = servidor(neutro); salida = os.path.join("/tmp", f"cal_{nombre}.png")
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
        if "--superponer" in a:
            rm = tinta(ref_f, COLOR[caso["referencia"]["color"]], cj); nm = tinta(img, MASK_NUESTRO[caso["nuestro"]["color"]], caso["nuestro"].get("caja"))
            dest = os.path.join(ROOT, "referencias", f"superposicion_{nombre}.png")
            iou = superponer(ref_f, rm, img, nm, dest)
            print(f"Solape de siluetas (IoU): {iou * 100:.0f} %  (alineadas por la esquina de la caja y el ancho; la tipografía distinta lo baja aunque el tamaño coincida)")
            print("Imagen superpuesta:", dest)
        if "--lado" in a:
            h = 640; r_im = Image.fromarray(ref_f.astype(np.uint8)); n_im = Image.fromarray(img.astype(np.uint8))
            r_im = r_im.resize((int(r_im.width * h / r_im.height), h)); n_im = n_im.resize((int(n_im.width * h / n_im.height), h))
            o = Image.new("RGB", (r_im.width + n_im.width + 20, h), (30, 30, 30)); o.paste(r_im, (0, 0)); o.paste(n_im, (r_im.width + 20, 0))
            dest = os.path.join(ROOT, "referencias", f"comparacion_{nombre}.png"); o.save(dest); print("Imagen lado a lado:", dest)
    finally:
        proc.kill()
        if neutro:
            import shutil; time.sleep(0.3); shutil.rmtree(neutro, ignore_errors=True)


main()
