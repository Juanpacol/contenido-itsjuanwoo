#!/usr/bin/env python3
"""Fichas de idea de un reel: una por cada cosa que hace, con un clip corto del momento.

  python3 tools/fichas.py <borrador.json> [--reel referencias/<nombre>.mp4]

El borrador dice, por categoría, qué pieza es, en qué segundos se ve y si se parece a una del catálogo.
Escribe referencias/<nombre>/ideas.json y referencias/<nombre>/ideas/<categoría>.mp4 (local, fuera de git).
Solo lee el reel. Las decisiones (guardar, descartar) se toman en el Estudio y no se guardan aquí."""
import argparse, json, subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
NOMBRES = {"sub": "Subtítulos", "title": "Títulos", "trans": "Transición", "face": "Efecto sobre la persona", "cv": "Pantalla",
           "cta": "Cierre", "tarj": "Tarjetas", "stk": "Stickers", "sfx": "Sonido"}
SEGUNDOS = 3.0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("borrador"); ap.add_argument("--reel"); a = ap.parse_args()
    b = json.load(open(a.borrador))
    nombre = b["reel"]; reel = Path(a.reel or RAIZ / "referencias" / f"{nombre}.mp4")
    if not reel.exists():
        raise SystemExit(f"No está el reel: {reel}")
    destino = RAIZ / "referencias" / nombre; (destino / "ideas").mkdir(parents=True, exist_ok=True)
    ideas = []
    for cat, x in b["categorias"].items():
        momentos = x.get("evidencia") or []
        if x.get("pieza") == "apagada" or not momentos:  # sin un momento que mostrar no hay ficha
            continue
        t = momentos[len(momentos) // 2]; inicio = max(0, t - SEGUNDOS / 2)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{inicio:.2f}", "-i", str(reel), "-t", str(SEGUNDOS),
                        "-vf", "scale=360:-2", "-c:v", "libx264", "-crf", "28", "-c:a", "aac", "-movflags", "+faststart",
                        str(destino / "ideas" / f"{cat}.mp4")], check=True)
        ideas.append({"id": f"{nombre}:{cat}", "categoria": NOMBRES.get(cat, cat), "segundo": round(t, 1), "momentos": momentos,
                      "describe": x.get("describe", ""), "pieza": x.get("pieza"), "parecido": x.get("parecido"),
                      "generalizable": x.get("generalizable"), "clip": f"{cat}.mp4"})
    json.dump({"reel": nombre, "ideas": ideas}, open(destino / "ideas.json", "w"), ensure_ascii=False, indent=1)
    print(f"{len(ideas)} fichas en referencias/{nombre}/ideas.json")


if __name__ == "__main__":
    main()
