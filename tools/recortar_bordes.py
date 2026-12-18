#!/usr/bin/env python3
"""Quita el silencio del inicio y del final de cada toma, medido en el AUDIO (no en los tiempos de Whisper, que son aproximados).
Sin esto, cada unión entre tomas suma el silencio del final de una más el del inicio de la siguiente y el corte limpio se nota como un bache.

Uso: python3 tools/recortar_bordes.py <slug> [--aplicar] [--raiz <carpeta del repo con videos/>]
  sin --aplicar   solo muestra qué quitaría
  --aplicar       agrega esos tramos a videos/<slug>/cortes.json (respalda el anterior en cortes.json.antes); no toca el audio ni la voz
Umbrales: silencio por debajo de -35 dB; se deja un respiro de 0.06 s antes de la primera palabra y 0.12 s después de la última (la voz se apaga sola).
Solo recorta silencio: nunca entra en una frase (no-negociables.md #4)."""
import json, os, re, shutil, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
DB, MIN_SIL, INI_RESPIRO, FIN_RESPIRO, MIN_QUITAR = "-35dB", 0.08, 0.06, 0.12, 0.10

def bordes(ruta, dur):
    """(fin del silencio inicial, inicio del silencio final) en segundos; None si no hay silencio en ese borde."""
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", ruta, "-af", f"silencedetect=noise={DB}:d={MIN_SIL}", "-f", "null", "-"], capture_output=True, text=True).stderr
    ini = [float(x) for x in re.findall(r"silence_start: (-?[0-9.]+)", r)]
    fin = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", r)]
    a = fin[0] if ini and ini[0] <= 0.05 and fin else None
    b = ini[-1] if ini and (len(fin) < len(ini) or (fin and fin[-1] >= dur - 0.05)) else None
    return a, b

def main():
    a = sys.argv[1:]
    if not a or a[0].startswith("-"): sys.exit(__doc__)
    raiz = a[a.index("--raiz") + 1] if "--raiz" in a else RAIZ
    V = os.path.join(raiz, "videos", a[0])
    datos = json.load(open(os.path.join(V, "estudio-data.json")))
    f_c = os.path.join(V, "cortes.json")
    cortes = json.load(open(f_c)) if os.path.exists(f_c) else {"clips": {}}
    cortes.setdefault("clips", {}); nuevos = {}; total = 0
    for c in datos["clips"]:
        ruta = next((p for p in (os.path.join(V, "assets/clips", c["id"] + e) for e in (".mov", ".mp4", ".MOV")) if os.path.exists(p)), None)
        if not ruta: print(f"  {c['id']}: sin archivo original, se salta"); continue
        sil_i, sil_f = bordes(ruta, c["dur"]); tramos = []
        if sil_i is not None and sil_i - INI_RESPIRO >= MIN_QUITAR: tramos.append([0.0, round(sil_i - INI_RESPIRO, 3)])
        if sil_f is not None and c["dur"] - (sil_f + FIN_RESPIRO) >= MIN_QUITAR: tramos.append([round(sil_f + FIN_RESPIRO, 3), round(c["dur"], 3)])
        for t in tramos: total += t[1] - t[0]; print(f"  {c['id']:<18} quitar {t[0]:6.2f} → {t[1]:6.2f} s  ({t[1] - t[0]:.2f} s)  {'inicio' if t[0] == 0 else 'final'}")
        if tramos: nuevos[c["id"]] = tramos
    print(f"\n{sum(len(v) for v in nuevos.values())} tramos, {total:.1f} s de silencio en los bordes.")
    if "--aplicar" in a:
        if os.path.exists(f_c): os.replace(f_c, f_c + ".antes")
        for cid, tr in nuevos.items():
            q = cortes["clips"].setdefault(cid, {}).setdefault("quitar", [])
            q.extend(t for t in tr if not any(abs(t[0] - x[0]) < 0.05 and abs(t[1] - x[1]) < 0.05 for x in q)); q.sort()
        json.dump(cortes, open(f_c, "w"), ensure_ascii=False, indent=1); print(f"Agregado a {f_c} (copia anterior en cortes.json.antes)")
        # Los tiempos de Whisper a veces ponen una palabra ANTES de que se diga. Si caen dentro del tramo quitado, el corte las borraría de los subtítulos
        # aunque la voz se conserve: se acomodan justo al inicio de la voz (el realineado con WhisperX los afina después).
        movidas = 0
        for c in datos["clips"]:
            ini = next((t for t in nuevos.get(c["id"], []) if t[0] == 0), None)
            if not ini: continue
            lim = c["start"] + ini[1]; k = 0
            for w in sorted((w for w in datos["words"] if c["start"] <= w[0] < lim), key=lambda w: w[0]):
                dur = max(0.05, w[1] - w[0]); w[0] = round(lim + 0.02 + 0.015 * k, 3); w[1] = round(w[0] + 0.015, 3); k += 1; movidas += 1
        for c in datos["clips"]:   # lo mismo en el final: una palabra que Whisper ubicó después del fin de la voz se acomoda justo antes del corte
            fin = next((t for t in nuevos.get(c["id"], []) if t[0] > 0), None)
            if not fin: continue
            lim = c["start"] + fin[0]; k = 0
            for w in sorted((w for w in datos["words"] if w[1] > lim - 0.02 and w[0] < c["start"] + c["dur"]), key=lambda w: -w[0]):
                dur = max(0.05, w[1] - w[0]); w[1] = round(lim - 0.04 - 0.015 * k, 3); w[0] = round(w[1] - 0.015, 3); k += 1; movidas += 1
        if movidas:
            fd = os.path.join(V, "estudio-data.json"); shutil.copy(fd, fd + ".antes-bordes"); json.dump(datos, open(fd, "w"), ensure_ascii=False)
            print(f"{movidas} palabras que Whisper ubicó antes de que se dijeran se movieron al inicio de la voz (copia en estudio-data.json.antes-bordes)")

if __name__ == "__main__":
    main()
