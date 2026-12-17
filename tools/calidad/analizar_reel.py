#!/usr/bin/env python3
"""Analiza un reel de referencia con `hyperframes measure` (gratis, local) y escribe una ficha por tramo.

Uso: python3 tools/calidad/analizar_reel.py referencias/<reel>.mp4 [--salida referencias/<reel>/analisis.json]

Por cada tramo entre cortes mide: duracion, cajas de texto (ink), color medio (grid 3x3),
y marca destellos/holds. NO decide que efecto es: eso lo mira una persona con las hojas de escenas.
Las referencias son locales y estan en .gitignore.
"""
import json, subprocess, sys, pathlib, argparse

def hf(*args):
    p = subprocess.run(["npx", "hyperframes", "measure", *map(str, args)], capture_output=True, text=True)
    t = p.stdout
    try:
        return json.loads(t[t.find("{"):])
    except Exception:
        return {"ok": False, "error": (p.stderr or t)[-200:]}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--salida")
    a = ap.parse_args()
    v = pathlib.Path(a.video)
    out = pathlib.Path(a.salida) if a.salida else v.with_suffix("") / "analisis.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    ev = hf("events", v, "--map", "-o", out.parent / "eventos")
    if not ev.get("ok"):
        sys.exit("events fallo: %s" % ev.get("error"))
    holds = [h["t"] for h in ev.get("holds", [])]
    tramos = []
    for i, s in enumerate(ev["shots"]):
        dur = round(s["end"] - s["start"], 3)
        at = round(s["start"] + min(0.25, dur / 2), 3)  # un poco despues del corte: ya asentado
        ink = hf("ink", v, "--at", at).get("ink", {})
        col = hf("look", v, "--at", at, "--grid", "3x3")
        tramos.append({
            "n": i, "inicio": s["start"], "fin": s["end"], "dur": dur, "medido_en": at,
            "texto": {"caja": ink.get("bounds"), "lineas": ink.get("lines"), "cobertura": ink.get("share")},
            "color_celdas": col.get("colors"),
            "hold": any(s["start"] <= h <= s["end"] for h in holds),
        })
    res = {
        "video": str(v), "duracion": ev["duration"], "fps": ev["fps"], "conteo": ev["counts"],
        "sonido_fuerte": ev["sound"].get("strong_onsets"), "tramos": tramos,
        "nota": "medido por hyperframes measure; el tipo de efecto lo decide una persona",
    }
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1))
    cortos = sorted(tramos, key=lambda t: t["dur"])[:5]
    print("ok", out, "| tramos", len(tramos), "| cortes", ev["counts"]["cut"], "| mas cortos", [(t["n"], t["dur"]) for t in cortos])

main()
