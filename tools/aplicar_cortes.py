#!/usr/bin/env python3
"""Aplica videos/<slug>/cortes.json: genera clips recortados en assets/clips-cortados/
y estudio-data-cortado.json con las palabras y tiempos recalculados.
Solo recorta de nuevo los clips cuyos cortes cambiaron: los demás conservan su video y sus palabras
(incluidas las correcciones a mano de subtítulos), solo corridas al nuevo inicio del clip.
Uso: python3 tools/aplicar_cortes.py cv-v2 [--firmar]
  --firmar: no corta nada; marca el estudio-data-cortado.json actual como hecho con el cortes.json actual."""
import hashlib, json, subprocess, sys, os
slug = sys.argv[1]; base = f"videos/{slug}"
E = json.load(open(f"{base}/cortes.json")); D = json.load(open(f"{base}/estudio-data.json"))
F = f"{base}/estudio-data-cortado.json"
firma = lambda c: hashlib.sha256(json.dumps([c["dur"], E["clips"].get(c["id"], {})], sort_keys=True).encode()).hexdigest()[:12]
if "--firmar" in sys.argv:
    P = json.load(open(F)); fs = {c["id"]: firma(c) for c in D["clips"]}
    for c in P["clips"]: c["firma"] = fs[c["id"]]
    json.dump(P, open(F, "w"), ensure_ascii=False); print(f"Firmado {F}"); sys.exit()
PREV = {c["id"]: c for c in json.load(open(F))["clips"]} if os.path.exists(F) else {}
PREVW = json.load(open(F))["words"] if os.path.exists(F) else []
cambiados = []
FPS = 30; snap = lambda t: round(t * FPS) / FPS
os.makedirs(f"{base}/assets/clips-cortados", exist_ok=True)
newclips, words, acc = [], [], 0.0
for c in D["clips"]:
    p = PREV.get(c["id"])
    if p and p.get("firma") == firma(c) and os.path.exists(f"{base}/assets/clips-cortados/{c['id']}.mp4"):
        words += [[round(w[0] - p["start"] + acc, 3), round(w[1] - p["start"] + acc, 3), w[2]] for w in PREVW if p["start"] <= w[0] < round(p["start"] + p["dur"], 3)]
        newclips.append({**p, "start": round(acc, 3)}); acc += p["dur"]
        continue
    cambiados.append(c["id"])
    neg = float(E["clips"].get(c["id"], {}).get("solo_negro", 0))  # clip que se reemplaza por N s de negro con silencio (cierre sin grabación)
    if neg:
        out = f"{base}/assets/clips-cortados/{c['id']}.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=black:s=1080x1920:r=30:d={neg}", "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=stereo", "-t", str(neg),
                        "-c:v", "libx264", "-crf", "17", "-g", "30", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
        newclips.append({**c, "src": f"assets/proxy-cortado/{c['id']}.mp4", "start": round(acc, 3), "dur": round(neg, 3), "firma": firma(c)}); acc += neg
        continue
    rm = sorted((snap(a), snap(b)) for a, b in E["clips"].get(c["id"], {}).get("quitar", []))
    rmw = sorted((snap(a), snap(b)) for a, b in E["clips"].get(c["id"], {}).get("quitar_datos", E["clips"].get(c["id"], {}).get("quitar", [])))
    dur = c["dur"]; keep = []; t = 0.0
    for a, b in rm:
        if a > t: keep.append((t, a))
        t = max(t, b)
    if t < dur: keep.append((t, dur))
    kd = sum(b - a for a, b in keep)
    pad = float(E["clips"].get(c["id"], {}).get("congelar_final", 0))  # segundos de último cuadro congelado (tarjeta de cierre)
    fv = ";".join(f"[0:v]trim={a:.4f}:{b:.4f},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={max(0,b-a-0.008):.4f}:d=0.008[a{i}]" for i, (a, b) in enumerate(keep))
    cat = "".join(f"[v{i}][a{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=1:a=1[v0][a0]"
    pad_n = float(E["clips"].get(c["id"], {}).get("negro_final", 0))  # segundos de negro con silencio al final (cierre tipo pikacodes)
    if pad_n: cat += f";[v0]tpad=stop_mode=add:stop_duration={pad_n}:color=black[v];[a0]apad=pad_dur={pad_n}[a]"; pad = pad_n
    elif pad: cat += f";[v0]tpad=stop_mode=clone:stop_duration={pad}[v];[a0]apad=pad_dur={pad}[a]"
    else: cat += ";[v0]null[v];[a0]anull[a]"
    kd += pad
    out = f"{base}/assets/clips-cortados/{c['id']}.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{base}/assets/clips/{c['id']}.mov", "-filter_complex", fv + ";" + cat, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-g", "30", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    def mapt(t):
        off = 0.0
        for a, b in rmw:
            if t >= b: off += b - a
            elif t > a: return None
        return t - off
    for w in D["words"]:
        if c["start"] <= w[0] < c["start"] + dur:
            r0, r1 = w[0] - c["start"], w[1] - c["start"]
            if mapt((r0 + r1) / 2) is None: continue
            m0 = mapt(r0)
            if m0 is None: m0 = mapt((r0 + r1) / 2)
            m1 = mapt(min(r1, dur) - 1e-3); m1 = m0 if m1 is None else m1
            words.append([round(acc + m0, 3), round(acc + m1, 3), w[2]])
    newclips.append({**c, "src": f"assets/proxy-cortado/{c['id']}.mp4", "start": round(acc, 3), "dur": round(kd, 3), "firma": firma(c)}); acc += kd
json.dump({**D, "clips": newclips, "words": words, "total": round(acc, 3)}, open(F, "w"), ensure_ascii=False)
print(f"antes {D['total']:.1f}s -> después {acc:.1f}s ({D['total']-acc:.1f}s menos); {len(D['words'])} -> {len(words)} palabras")
print("CAMBIADOS:" + " ".join(cambiados))
