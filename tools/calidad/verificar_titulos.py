#!/usr/bin/env python3
"""Cierra el ciclo del título del gancho: dibuja en el Estudio de prueba la receta propuesta desde un reel y compara con lo medido en el reel.

Uso: python3 tools/calidad/verificar_titulos.py <receta-borrador.json>
Compara alto de línea (±30 %), centro vertical de todo el bloque (±0.06) y cómo entra el texto (mismo tipo: de_golpe, por_lineas, progresiva). No compara el número de líneas
(depende del texto del usuario), ni la fuente, el color o el efecto: «parecido» es solo tamaño, altura y tipo de entrada. Solo macOS con swift y Chrome; no hornea ni renderiza.
"""
import json, pathlib, subprocess, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent.parent


def main():
    rec = json.load(open(sys.argv[1])); pt = (rec.get("parametros") or {}).get("title")
    if not pt or not rec["piezas"].get("title"): print("la receta no trae title ni parametros.title"); return 1
    p = subprocess.run(["node", str(RAIZ / "tools/calidad/calibrar_subtitulos.mjs"), "--titulos", "--receta", sys.argv[1]], capture_output=True, text=True, cwd=RAIZ)
    l = [x for x in p.stdout.splitlines() if x.startswith("RESULTADO ")]
    if not l: print("no se pudo dibujar:", (p.stderr or p.stdout)[-200:]); return 1
    d = json.loads(l[0][10:])
    if "alto_linea_px" not in d: print(f"{rec['id']}: título {rec['piezas']['title']} -> NO MEDIBLE (el lector de texto no reconoce ese estilo dibujado)"); return 0
    a = d["alto_linea_px"] / pt["alto_px"] - 1; ok = (abs(a) <= 0.30, abs(d["centro"] - pt["centro"]) <= 0.06, d["entrada"] == pt["entrada"])
    print(f"{rec['id']}: título {rec['piezas']['title']} | alto de línea {d['alto_linea_px']} px (reel {pt['alto_px']}: {a:+.0%}) {'✓' if ok[0] else '✗'} | centro {d['centro']} (reel {pt['centro']}) {'✓' if ok[1] else '✗'} | "
          f"entrada {d['entrada']} (reel {pt['entrada']}) {'✓' if ok[2] else '✗'} | líneas {d['lineas']} (reel {pt.get('lineas')}, no se compara) -> {'PARECIDO' if all(ok) else 'NO PARECIDO'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
