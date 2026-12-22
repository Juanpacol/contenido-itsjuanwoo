#!/usr/bin/env python3
"""Cierra el ciclo de los subtítulos: dibuja en el Estudio de prueba la receta propuesta desde un reel y compara lo dibujado con lo medido en el reel.

Uso: python3 tools/calidad/verificar_subtitulos.py <receta-borrador.json> <medidas.json>
Mide lo dibujado con el mismo lector de texto que los reels (calibrar_subtitulos.mjs --receta). Compara alto (±30 %: el alto de la caja varía ±25 % según las letras, con o sin ascendentes y descendentes), centro vertical (±0.04), palabras por subtítulo
(mismo entero) y color del texto (distancia de color menor que 120 de 441). Solo macOS con swift y Chrome; no hornea ni renderiza.
No compara tipografía, sombra, caja ni animación: lo «parecido» aquí es solo geometría y color.
"""
import json, math, pathlib, subprocess, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent.parent


def rgb(h): return [int(h[i:i + 2], 16) for i in (1, 3, 5)] if h else None


def comparar(receta, sb, dib):
    ps = receta["parametros"]["sub"]; r = {}
    r["alto"] = (dib["alto_px"] / ps["alto_px"] - 1, abs(dib["alto_px"] / ps["alto_px"] - 1) <= 0.30)
    r["centro"] = (dib["centro"] - ps["centro"], abs(dib["centro"] - ps["centro"]) <= 0.04)
    r["palabras"] = (dib["palabras"] - ps["palabras"], dib["palabras"] == ps["palabras"])
    a, b = rgb(sb.get("color_texto")), rgb(dib.get("color_texto"))
    r["color"] = (round(math.dist(a, b)) if a and b else None, bool(a and b and math.dist(a, b) < 120))
    return r


def main():
    rec = json.load(open(sys.argv[1])); sb = json.load(open(sys.argv[2]))["capas"]["subtitulos"]["datos"]
    if not (rec.get("parametros") or {}).get("sub") or not rec["piezas"].get("sub"): print("la receta no trae sub ni parametros.sub"); return 1
    p = subprocess.run(["node", str(RAIZ / "tools/calidad/calibrar_subtitulos.mjs"), "--receta", sys.argv[1]], capture_output=True, text=True, cwd=RAIZ)
    l = [x for x in p.stdout.splitlines() if x.startswith("RESULTADO ")]
    if not l: print("no se pudo dibujar:", (p.stderr or p.stdout)[-200:]); return 1
    dib = json.loads(l[0][10:])
    if "alto_px" not in dib: print(f"{rec['id']}: estilo {rec['piezas']['sub']} -> NO MEDIBLE (el lector de texto no reconoce ese estilo dibujado)"); return 0
    r = comparar(rec, sb, dib); bien = all(v[1] for v in r.values())
    print(f"{rec['id']}: estilo {rec['piezas']['sub']} | alto {dib['alto_px']} px (reel {rec['parametros']['sub']['alto_px']}: {r['alto'][0]:+.0%}) {'✓' if r['alto'][1] else '✗'} | centro {dib['centro']} (reel {rec['parametros']['sub']['centro']}) {'✓' if r['centro'][1] else '✗'} | "
          f"palabras {dib['palabras']} (reel {rec['parametros']['sub']['palabras']}) {'✓' if r['palabras'][1] else '✗'} | color {dib.get('color_texto')} (reel {sb.get('color_texto')}, distancia {r['color'][0]}) {'✓' if r['color'][1] else '✗'} -> {'PARECIDO' if bien else 'NO PARECIDO'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
