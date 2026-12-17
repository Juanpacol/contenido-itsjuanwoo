#!/usr/bin/env python3
"""Mide el audio de los clips de un video (sonoridad, pico, recorte, ruido de fondo) y PROPONE qué ajustar. NO CAMBIA NINGÚN AUDIO.
Tu regla no negociable #5 dice «mantener el audio original»: por eso esto solo mide y propone; aplicar algo es decisión tuya.

Uso: python3 tools/audio_medir.py <slug> [--json] [--copia-prueba] [--plataforma instagram]
     python3 tools/audio_medir.py --archivo a.wav b.mp4 ...        (mide archivos sueltos)
  --plataforma     usa el objetivo de sonoridad de esa plataforma (reglas-edicion.json → audio.plataformas). Son cifras de la comunidad, NO una especificación oficial de la plataforma.
  --copia-prueba   escribe una COPIA procesada en videos/<slug>/audio-pulido/<clip>.wav para que la escuches. No reemplaza nada ni entra al render.
Mide con ffmpeg: sonoridad integrada (LUFS), pico real (dBTP), rango de sonoridad, nivel de ruido de fondo (percentil 10 de ventanas de 0,1 s),
nivel de voz (percentil 90) y la relación entre ambos. Umbrales iniciales (no medidos en tus videos) en tools/estudio/reglas-edicion.json → «audio».
La cadena propuesta (filtro pasa-altos + ganancia + limitador) es solo texto salvo con --copia-prueba."""
import glob, json, math, os, re, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG0 = {"pico_max_dbtp": -1.0, "lufs_min": -20.0, "lufs_max": -12.0, "lufs_objetivo": -16.0, "ruido_max_dbfs": -50.0, "relacion_min_db": 25.0, "limitador_dbfs": -3.0}

def ff(args):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-nostdin", *args], capture_output=True, text=True); return p.stdout + p.stderr

def num(rx, txt):
    m = re.findall(rx, txt); return float(m[-1]) if m else None   # la ÚLTIMA coincidencia: ebur128 imprime una línea por ventana y el resumen va al final

def medir(archivo):
    """Devuelve las medidas de un archivo (None si no tiene audio)."""
    t = ff(["-i", archivo, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
    lufs = num(r"I:\s+(-?[\d.]+) LUFS", t); lra = num(r"LRA:\s+(-?[\d.]+) LU", t); tp = num(r"Peak:\s+(-?[\d.]+) dBFS", t)
    if lufs is None: return None
    if tp is None or lufs <= -69.9: return {"silencio": True, "lufs": lufs, "lra": lra, "pico_real_dbtp": None, "pico_dbfs": None, "factor_plano": None, "ruido_dbfs": None, "voz_dbfs": None, "relacion_db": None, "hay_pausas": False}  # silencio total
    a = ff(["-i", archivo, "-vn", "-af", "astats=metadata=0", "-f", "null", "-"])
    pico = num(r"Overall[\s\S]*?Peak level dB:\s+(-?[\d.]+)", a); plano = num(r"Overall[\s\S]*?Flat factor:\s+(-?[\d.]+)", a)
    v = ff(["-i", archivo, "-vn", "-af", "astats=metadata=1:reset=1:length=0.1,ametadata=print:key=lavfi.astats.Overall.RMS_level:file=-", "-f", "null", "-"])
    niv = sorted(x for x in (float(m) for m in re.findall(r"RMS_level=(-?[\d.]+)", v)) if x > -90)
    pct = lambda q: niv[min(len(niv) - 1, int(q * len(niv)))] if niv else None
    ruido, voz = pct(0.10), pct(0.90)
    if ruido is not None and voz - ruido < 6: ruido = None   # sin pausas (señal continua) no hay fondo que medir: no se inventa una cifra
    return {"lufs": lufs, "lra": lra, "pico_real_dbtp": tp, "pico_dbfs": pico, "factor_plano": plano, "ruido_dbfs": ruido, "voz_dbfs": voz,
            "relacion_db": round(voz - ruido, 1) if ruido is not None and voz is not None else None, "hay_pausas": ruido is not None}

def veredicto(m, c):
    if m.get("silencio"): return ["silencio total: este clip no tiene señal de audio (¿es a propósito?)"]
    av = []
    if m["pico_real_dbtp"] is not None and m["pico_real_dbtp"] > c["pico_max_dbtp"]: av.append(f"pico muy alto ({m['pico_real_dbtp']:.1f} dBTP; máximo {c['pico_max_dbtp']}): riesgo de recorte")
    if m["factor_plano"] and m["factor_plano"] > 5: av.append(f"posible recorte (factor plano {m['factor_plano']:.0f})")
    if m["lufs"] < c["lufs_min"]: av.append(f"muy bajo ({m['lufs']:.1f} LUFS; mínimo {c['lufs_min']})")
    if m["lufs"] > c["lufs_max"]: av.append(f"muy fuerte ({m['lufs']:.1f} LUFS; máximo {c['lufs_max']})")
    if m["ruido_dbfs"] is not None and m["ruido_dbfs"] > c["ruido_max_dbfs"]: av.append(f"ruido de fondo alto ({m['ruido_dbfs']:.1f} dBFS; máximo {c['ruido_max_dbfs']})")
    if m["relacion_db"] is not None and m["relacion_db"] < c["relacion_min_db"]: av.append(f"voz poco por encima del ruido ({m['relacion_db']:.0f} dB; mínimo {c['relacion_min_db']:.0f})")
    return av

def propuesta(m, c):
    if m.get("silencio"): return {"ganancia_db": 0.0, "sube_mas_que_el_pico": False, "cadena": "(sin cambios: no hay señal)"}
    """Ganancia para llegar a la sonoridad objetivo sin pasar del pico permitido, y la cadena de filtros correspondiente (texto)."""
    g = c["lufs_objetivo"] - m["lufs"]
    tope = (c["pico_max_dbtp"] - m["pico_real_dbtp"]) if m["pico_real_dbtp"] is not None else g
    cadena = f"highpass=f=80,volume={g:.1f}dB,alimiter=limit={10 ** (c['limitador_dbfs'] / 20):.3f}"
    return {"ganancia_db": round(g, 1), "sube_mas_que_el_pico": g > tope, "cadena": cadena}

def clips_de(slug):
    V = os.path.join(RAIZ, "videos", slug)
    f = sorted(glob.glob(f"{V}/assets/clips-cortados/*.mp4")) or sorted(glob.glob(f"{V}/assets/clips/*.mov")) or sorted(glob.glob(f"{V}/assets/clips/*.mp4"))
    return f

def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"): sys.exit(__doc__)
    c = {**CFG0, **json.load(open(os.path.join(RAIZ, "tools/estudio/reglas-edicion.json"))).get("audio", {})}
    pl = a[a.index("--plataforma") + 1] if "--plataforma" in a and a.index("--plataforma") + 1 < len(a) else None
    if "--plataforma" in a:
        P = c.get("plataformas", {})
        if pl not in P: sys.exit(f"Plataforma desconocida: {pl}. Disponibles: {', '.join(P) or 'ninguna'} (reglas-edicion.json → audio.plataformas).")
        c["lufs_objetivo"] = P[pl]
    if a[0] == "--archivo": archivos, slug = [x for i, x in enumerate(a[1:], 1) if not x.startswith("--") and a[i - 1] != "--plataforma"], None
    else: slug = a[0]; archivos = clips_de(slug)
    if not archivos: sys.exit("No encontré clips con audio.")
    res = []
    for f in archivos:
        m = medir(f)
        if m is None: res.append({"archivo": os.path.basename(f), "sin_audio": True}); continue
        r = {"archivo": os.path.basename(f), **m, "avisos": veredicto(m, c), "propuesta": propuesta(m, c)}
        if "--copia-prueba" in a and slug:
            os.makedirs(f"{RAIZ}/videos/{slug}/audio-pulido", exist_ok=True); out = f"{RAIZ}/videos/{slug}/audio-pulido/{os.path.splitext(os.path.basename(f))[0]}.wav"
            ff(["-y", "-i", f, "-vn", "-af", r["propuesta"]["cadena"], out]); r["copia_prueba"] = out
        res.append(r)
    if "--json" in a: print(json.dumps(res, ensure_ascii=False, indent=1)); return
    print(f"Audio — {slug or 'archivos'} (solo mide y propone: no se cambió ningún audio)\n")
    for r in res:
        if r.get("sin_audio"): print(f"  {r['archivo']}: sin audio"); continue
        if r.get("silencio"):
            print(f"  {r['archivo']}\n    silencio total (sin señal de audio)\n    AVISO: {r['avisos'][0]}"); continue
        fondo = f"ruido de fondo {r['ruido_dbfs']:.0f} dBFS · voz {r['voz_dbfs']:.0f} dBFS · relación {r['relacion_db']:.0f} dB" if r["hay_pausas"] else "sin pausas para medir el ruido de fondo"
        print(f"  {r['archivo']}\n    sonoridad {r['lufs']:.1f} LUFS · pico real {r['pico_real_dbtp']:.1f} dBTP · {fondo}")
        for x in r["avisos"]: print("    AVISO:", x)
        if not r["avisos"]: print("    ok: dentro de los umbrales iniciales")
        p = r["propuesta"]; print(f"    propuesta: {p['ganancia_db']:+.1f} dB para llegar a {c['lufs_objetivo']} LUFS" + (f" ({pl}, cifra no oficial)" if pl else "") + ("  (¡sube más de lo que permite el pico!)" if p["sube_mas_que_el_pico"] else "") + f"\n    cadena (solo texto): {p['cadena']}")
        if r.get("copia_prueba"): print(f"    copia para escuchar: {r['copia_prueba']}")
    print("\nNada se aplica solo. Umbrales iniciales, no medidos en tus videos: tools/estudio/reglas-edicion.json → «audio».")

if __name__ == "__main__":
    main()
