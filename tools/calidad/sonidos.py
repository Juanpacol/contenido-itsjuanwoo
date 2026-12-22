#!/usr/bin/env python3
"""Identifica los golpes de sonido de un reel: rasgos medidos + parecido con nuestra libreria (assets/sfx).

Uso: python3 tools/calidad/sonidos.py referencias/<reel>.mp4 [--analisis referencias/<reel>/analisis.json] [--n 30]

Toma los 'sonido_fuerte' del analisis (o los calcula con hyperframes), recorta 0,35 s desde cada uno,
mide: ataque, brillo (centroide), tendencia del brillo (sube/baja), ruido vs tono, grave/agudo,
y lo compara con los 59 sonidos de assets/sfx/index.json (coseno sobre espectro en bandas).
Limite: en el reel el golpe suena mezclado con voz y musica, asi que el parecido es orientativo.
No oye: mide. El gusto lo decide una persona.
"""
import json, subprocess, sys, pathlib, argparse, tempfile
import numpy as np
from scipy.io import wavfile
from scipy.signal import stft

SR = 22050
VENT = 0.35
RAIZ = pathlib.Path(__file__).resolve().parents[2]

def leer(path, ss=None, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-y"]
    if ss is not None: cmd += ["-ss", str(ss)]
    if dur is not None: cmd += ["-t", str(dur)]
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
    cmd += ["-i", str(path), "-vn", "-ac", "1", "-ar", str(SR), tmp]
    subprocess.run(cmd, check=True)
    sr, x = wavfile.read(tmp)
    pathlib.Path(tmp).unlink()
    x = x.astype(np.float32)
    if x.dtype != np.float32 or np.abs(x).max() > 1.5: x /= 32768.0
    return x

def bandas(x, n=24):
    f, t, Z = stft(x, SR, nperseg=512, noverlap=384)
    P = np.abs(Z) ** 2
    edges = np.geomspace(80, SR / 2 - 100, n + 1)
    B = np.stack([P[(f >= a) & (f < b)].sum(0) for a, b in zip(edges[:-1], edges[1:])])
    return f, t, P, np.log10(B + 1e-10)

def rasgos(x):
    if len(x) < 1024: x = np.pad(x, (0, 1024 - len(x)))
    f, t, P, L = bandas(x)
    env = P.sum(0); pico = int(env.argmax())
    umbral = env.max() * 0.1
    ini = int(np.argmax(env > umbral))
    ataque_ms = round((t[pico] - t[ini]) * 1000)
    cen = (P * f[:, None]).sum(0) / (P.sum(0) + 1e-12)
    act = env > umbral
    cen_a = cen[act]
    if len(cen_a) >= 3:
        pend = np.polyfit(np.arange(len(cen_a)), cen_a, 1)[0] * len(cen_a)
    else: pend = 0
    plano = float(np.exp(np.log(P[:, pico] + 1e-12).mean()) / (P[:, pico].mean() + 1e-12))
    grave = float(P[f < 300].sum() / (P.sum() + 1e-12))
    dur_ms = round(float(act.sum()) * (t[1] - t[0]) * 1000)
    tipo = []
    tipo.append("seco" if ataque_ms <= 25 else "suave")
    tipo.append("grave" if grave > 0.5 else ("agudo" if cen.mean() > 3000 else "medio"))
    tipo.append("ruido" if plano > 0.15 else "tonal")
    if abs(pend) > 800: tipo.append("barrido " + ("sube" if pend > 0 else "baja"))
    return {"ataque_ms": ataque_ms, "duracion_ms": dur_ms, "brillo_hz": round(float(cen.mean())),
            "tendencia_hz": round(float(pend)), "grave": round(grave, 2), "plano": round(plano, 2),
            "tipo": " ".join(tipo)}, L

def huella(L):
    v = L.max(1) - L.min()
    v = v - v.mean()
    return v / (np.linalg.norm(v) + 1e-9)

def libreria():
    idx = json.load(open(RAIZ / "assets/sfx/index.json"))
    out = []
    for e in idx:
        p = RAIZ / "assets/sfx" / e["file"]
        if not p.exists(): continue
        try:
            x = leer(p, dur=VENT)
            _, L = rasgos(x)
            v = L.mean(1); v = v - v.mean()
            out.append((e.get("nombre") or e["file"], e["file"], v / (np.linalg.norm(v) + 1e-9)))
        except Exception:
            pass
    return out

def medir_golpes(v, onsets):
    audio = leer(v)
    lib = libreria()
    res = []
    for t in onsets:
        i = int(max(t - 0.03, 0) * SR)
        seg = audio[i: i + int(VENT * SR)]
        r, L = rasgos(seg)
        # resta del fondo: espectro de los 0,35 s previos (voz/musica) para quedarse con lo que el golpe anade
        j = max(i - int(VENT * SR), 0)
        pre = audio[j: i] if i - j > 2048 else None
        if pre is not None:
            _, Lp = rasgos(pre)
            D = np.maximum(10 ** L.mean(1) - 10 ** Lp.mean(1), 1e-10)
            h = np.log10(D); h = h - h.mean(); h = h / (np.linalg.norm(h) + 1e-9)
        else:
            h = huella(L)
        sc = sorted(((float(h @ hl), n) for n, _, hl in lib), reverse=True)[:3]
        res.append({"t": t, **r, "parecidos": [{"sonido": n, "coseno": round(s, 2)} for s, n in sc]})
    return res

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--analisis"); ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--salida")
    a = ap.parse_args()
    v = pathlib.Path(a.video)
    ana = pathlib.Path(a.analisis) if a.analisis else v.with_suffix("") / "analisis.json"
    if not ana.exists(): sys.exit("falta %s: corre analizar_reel.py primero" % ana)
    ons = json.load(open(ana))["sonido_fuerte"][: a.n]
    res = medir_golpes(v, ons)
    sal = pathlib.Path(a.salida) if a.salida else ana.parent / "sonidos.json"
    sal.write_text(json.dumps(res, ensure_ascii=False, indent=1))
    for r in res:
        print("%6.2fs  %-30s ataque %3dms dur %3dms  ~ %s" % (r["t"], r["tipo"], r["ataque_ms"], r["duracion_ms"],
              ", ".join("%s %.2f" % (p["sonido"], p["coseno"]) for p in r["parecidos"][:2])))

if __name__ == "__main__":
    main()
