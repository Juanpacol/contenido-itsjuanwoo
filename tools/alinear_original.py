#!/usr/bin/env python3
"""Ajusta los tiempos de cada palabra de estudio-data.json con el AUDIO de la toma original (WhisperX, alineación forzada).
Los tiempos de Whisper son aproximados (a veces una palabra aparece medio segundo antes de decirse); si se corta con ellos se pierden subtítulos o se corta mal.
Conserva el texto (incluidas tus correcciones); solo cambia los tiempos. Respaldo en estudio-data.json.antes-align.
Uso: .venv-whisperx/bin/python tools/alinear_original.py <slug> [--raiz <carpeta del repo con videos/>]"""
import json, subprocess, sys, tempfile, os, shutil
import whisperx
a = sys.argv[1:]; slug = a[0]; raiz = a[a.index("--raiz") + 1] if "--raiz" in a else "."
base = f"{raiz}/videos/{slug}"; F = f"{base}/estudio-data.json"; D = json.load(open(F))
shutil.copy(F, F + ".antes-align")
model, meta = whisperx.load_align_model(language_code="es", device="cpu")
new = []; info = []
for c in D["clips"]:
    ws = sorted([w for w in D["words"] if c["start"] <= w[0] < c["start"] + c["dur"]], key=lambda w: w[0])
    src = next((p for p in (f"{base}/assets/clips/{c['id']}{e}" for e in (".mov", ".mp4", ".MOV")) if os.path.exists(p)), None)
    if not ws or not src: new += ws; continue
    wav = tempfile.mktemp(suffix=".wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
    audio = whisperx.load_audio(wav); os.remove(wav)
    r = whisperx.align([{"text": " ".join(w[2] for w in ws), "start": 0.0, "end": c["dur"]}], model, meta, audio, "cpu", return_char_alignments=False)
    aw = r["segments"][0]["words"]
    n = [len(w[2].split()) or 1 for w in ws]   # una palabra del Estudio puede ser varias (p. ej. «Y cuando»)
    if len(aw) != sum(n): print(c["id"], "palabras distintas", len(aw), sum(n), "-> sin cambios"); new += ws; continue
    out = []; k = 0
    for w, m in zip(ws, n):
        g = aw[k:k + m]; k += m
        if all("start" in x for x in g): out.append([round(c["start"] + g[0]["start"], 3), round(c["start"] + g[-1]["end"], 3), w[2]])
        else: out.append(w)
    info.append((c["id"], round(max(abs(o[0] - w[0]) for o, w in zip(out, ws)), 2))); new += out
D["words"] = sorted(new, key=lambda w: w[0]); json.dump(D, open(F, "w"), ensure_ascii=False)
print("corrección máxima por clip (s):", info)
