#!/usr/bin/env python3
"""Compara dos carpetas hechas con instantanea.mjs: HTML de pestañas igual y cuadros con diferencia media baja.
Uso: python3 tools/calidad/comparar_instantaneas.py <antes> <despues> [umbral=2.0]"""
import os, sys
import numpy as np
from PIL import Image
a, b = sys.argv[1], sys.argv[2]; umbral = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
mal = []; n = 0
for f in sorted(os.listdir(a)):
    pa, pb = os.path.join(a, f), os.path.join(b, f)
    if not os.path.exists(pb): mal.append(f"falta {f}"); continue
    if f.endswith(".html") or f.endswith(".txt"):
        n += 1
        if open(pa, encoding="utf-8").read() != open(pb, encoding="utf-8").read(): mal.append(f"HTML distinto: {f}")
    elif f.endswith(".png"):
        n += 1
        x = np.array(Image.open(pa).convert("RGB"), dtype=float); y = np.array(Image.open(pb).convert("RGB"), dtype=float)
        if x.shape != y.shape: mal.append(f"tamaño distinto: {f}"); continue
        d = np.abs(x - y).mean()
        if d > umbral: mal.append(f"cuadro distinto ({d:.1f}): {f}")
for f in os.listdir(b):
    if not os.path.exists(os.path.join(a, f)): mal.append(f"sobra {f}")
print(f"{n} archivos comparados; {len(mal)} diferencias")
for m in mal: print(" -", m)
sys.exit(1 if mal else 0)
