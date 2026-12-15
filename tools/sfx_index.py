#!/usr/bin/env python3
"""Escribe assets/sfx/index.json con todos los sonidos (para la pestaña Sonido del Estudio).
Correr después de agregar sonidos: python3 tools/sfx_index.py"""
import json, os
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sfx")
out = []
for dp, _, fs in sorted(os.walk(root)):
    for f in sorted(fs):
        if f.endswith(".wav"):
            rel = os.path.relpath(os.path.join(dp, f), root)
            grupo = os.path.dirname(rel) or "propios"
            out.append({"file": rel, "grupo": grupo.replace("/", " · "), "nombre": f[:-4]})
json.dump(out, open(os.path.join(root, "index.json"), "w"), ensure_ascii=False, indent=1)
print(len(out), "sonidos")
