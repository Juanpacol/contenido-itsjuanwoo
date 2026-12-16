#!/usr/bin/env python3
"""Realinea las palabras de estudio-data-cortado.json con el AUDIO de cada clip cortado (WhisperX).
Uso: .venv-whisperx/bin/python tools/realinear.py cv-v2 [clip ...]  (sin clips: todos)
Conserva el texto; solo corrige los tiempos. Si WhisperX no ubica alguna palabra, deja el clip como estaba."""
import json, subprocess, sys, tempfile, os
import whisperx
slug = sys.argv[1]; SOLO = set(sys.argv[2:]); base = f"videos/{slug}"
F = f"{base}/estudio-data-cortado.json"; D = json.load(open(F))
dev = "cpu"; model, meta = whisperx.load_align_model(language_code="es", device=dev)
new = []; fixed = []
for c in D["clips"]:
    ws = sorted([w for w in D["words"] if c["start"] <= w[0] < c["start"] + c["dur"]], key=lambda w: w[0])
    if SOLO and c["id"] not in SOLO: new += ws; continue  # solo los clips que se volvieron a cortar
    if not ws or "negro" in c["id"] or c["id"].startswith("04") and not ws: new += ws; continue
    wav = tempfile.mktemp(suffix=".wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{base}/assets/clips-cortados/{c['id']}.mp4", "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
    audio = whisperx.load_audio(wav); os.remove(wav)
    text = " ".join(w[2] for w in ws)
    r = whisperx.align([{"text": text, "start": 0.0, "end": c["dur"]}], model, meta, audio, dev, return_char_alignments=False)
    aw = r["segments"][0]["words"]
    if len(aw) != len(ws): print(c["id"], "palabras distintas", len(aw), len(ws), "-> sin cambios"); new += ws; continue
    out = []
    for w, a in zip(ws, aw):
        if "start" in a: out.append([round(c["start"] + a["start"], 3), round(c["start"] + a["end"], 3), w[2]])
        else: out.append(w)
    drift = max(abs(o[0] - w[0]) for o, w in zip(out, ws)); fixed.append((c["id"], round(drift, 2)))
    new += out
D["words"] = sorted(new, key=lambda w: w[0]); json.dump(D, open(F, "w"), ensure_ascii=False)
print("corrección máxima por clip (s):", fixed)
