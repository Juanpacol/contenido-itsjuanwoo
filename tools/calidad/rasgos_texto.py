#!/usr/bin/env python3
"""Color del texto en una imagen. Sirve igual para un cuadro de un reel que para un estilo dibujado.

Uso: python3 tools/calidad/rasgos_texto.py <imagen.png> <x> <y> <ancho> <alto>   (caja normalizada 0..1, origen arriba a la izquierda) -> JSON
Método: dentro de la caja, el texto son los píxeles cuya luminosidad se aleja 60 o más de la mediana; su color es la mediana de esos píxeles. Umbral propio, sin medir en reels.
Limitación: con texto oscuro sobre fondo claro la mediana sale algo más clara que el color real. No mide si hay caja de fondo: se probó una heurística en 19 estilos dibujados
(color distinto del anillo y casi uniforme) y no separa una pastilla de una sombra o un brillo (con umbral flojo marca caja en estilos sin ella; con umbral estricto no ve ninguna).
"""
import json, sys
import numpy as np

UMBRAL_LUM = 60.0


def lum(p): return 0.2126 * p[..., 0] + 0.7152 * p[..., 1] + 0.0722 * p[..., 2]


def hexa(c): return "#%02X%02X%02X" % tuple(int(round(v)) for v in c)


def rasgos(img, caja):
    """img: HxWx3 uint8 (RGB). caja: [x, y, ancho, alto] normalizada. Devuelve {color_texto} (None si no se pudo medir)."""
    h, w = img.shape[:2]; x0, y0 = max(0, int(caja[0] * w)), max(0, int(caja[1] * h)); x1, y1 = min(w, int((caja[0] + caja[2]) * w)), min(h, int((caja[1] + caja[3]) * h))
    if x1 - x0 < 4 or y1 - y0 < 4: return {"color_texto": None}
    dentro = img[y0:y1, x0:x1].reshape(-1, 3).astype(np.float32); l = lum(dentro); mt = np.abs(l - float(np.median(l))) >= UMBRAL_LUM
    return {"color_texto": hexa(np.median(dentro[mt], axis=0)) if mt.sum() >= 5 else None}


def main():
    from PIL import Image
    img = np.array(Image.open(sys.argv[1]).convert("RGB")); print(json.dumps(rasgos(img, [float(v) for v in sys.argv[2:6]])))


if __name__ == "__main__":
    main()
