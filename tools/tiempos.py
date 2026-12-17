#!/usr/bin/env python3
"""Mide cuánto tarda cada etapa de ./tools/video.sh y lo guarda en videos/<slug>/render/tiempos.json.

Lo llama video.sh solo (no hay que usarlo a mano):
  tiempos.py <slug> inicio <sin_render 0|1>   empieza una medición
  tiempos.py <slug> etapa <nombre>            marca el comienzo de una etapa
  tiempos.py <slug> fin <código_de_salida>    cierra, guarda y escribe una línea de resumen
Y a mano, para leer lo acumulado:
  tiempos.py <slug> resumen
Nunca hace fallar el video: cualquier error aquí se ignora. TIEMPOS_RAIZ cambia la carpeta raíz (pruebas).
"""
import json, os, sys, time, statistics, datetime

RAIZ = os.environ.get("TIEMPOS_RAIZ") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_CORRIDAS = 50

def rutas(slug):
    r = os.path.join(RAIZ, "videos", slug, "render")
    return os.path.join(r, ".tiempos-en-curso.json"), os.path.join(r, "tiempos.json"), os.path.join(RAIZ, "videos", slug, "estudio-data-cortado.json")

def leer(p, defecto):
    try: return json.load(open(p))
    except Exception: return defecto

def main():
    slug, cmd, args = sys.argv[1], sys.argv[2], sys.argv[3:]
    curso, historial, datos = rutas(slug)
    os.makedirs(os.path.dirname(curso), exist_ok=True)
    ahora = time.time()
    if cmd == "inicio":
        json.dump({"inicio": ahora, "sin_render": args[:1] == ["1"], "marcas": []}, open(curso, "w"))
    elif cmd == "etapa":
        est = leer(curso, None)
        if est is not None:
            est["marcas"].append([" ".join(args), ahora]); json.dump(est, open(curso, "w"))
    elif cmd == "fin":
        est = leer(curso, None)
        if est is None: return
        marcas = est["marcas"]; etapas = {}
        for i, (n, t) in enumerate(marcas):
            fin = marcas[i + 1][1] if i + 1 < len(marcas) else ahora
            etapas[n] = round(fin - t, 2)
        total = round(ahora - est["inicio"], 2)
        codigo = int(args[0]) if args else 0
        dur = leer(datos, {}).get("total")
        reg = {"fecha": datetime.datetime.now().isoformat(timespec="seconds"), "estado": "ok" if codigo == 0 else f"falló (código {codigo})",
               "sin_render": est["sin_render"], "total_s": total, "etapas_s": etapas, "video_s": round(dur, 1) if dur else None,
               "veces_la_duracion": round(total / dur, 2) if dur else None}
        h = leer(historial, [])[-(MAX_CORRIDAS - 1):] + [reg]
        json.dump(h, open(historial, "w"), ensure_ascii=False, indent=1)
        try: os.remove(curso)
        except OSError: pass
        partes = " · ".join(f"{n} {s:.1f} s" for n, s in etapas.items())
        extra = f" ({reg['veces_la_duracion']} × la duración del video)" if reg["veces_la_duracion"] else ""
        print(f"Tiempos: {partes} · total {total:.1f} s{extra} → guardado en {os.path.relpath(historial, RAIZ)}")
    elif cmd == "resumen":
        h = leer(historial, [])
        if not h: print("Todavía no hay mediciones: se guardan solas cada vez que corres ./tools/video.sh."); return
        ok = [r for r in h if r["estado"] == "ok"]
        print(f"{len(h)} corridas guardadas ({len(ok)} terminaron bien). Última: {h[-1]['fecha']} — {h[-1]['total_s']} s")
        nombres = []
        for r in ok:
            for n in r["etapas_s"]:
                if n not in nombres: nombres.append(n)
        for n in nombres:
            v = [r["etapas_s"][n] for r in ok if n in r["etapas_s"]]
            print(f"  {n:<28} mediana {statistics.median(v):7.1f} s   mínimo {min(v):7.1f}   máximo {max(v):7.1f}   ({len(v)} corridas)")
        for etiqueta, sr in (("con render", False), ("sin render", True)):
            v = [r["total_s"] for r in ok if r["sin_render"] == sr]
            if v: print(f"  total {etiqueta:<22} mediana {statistics.median(v):7.1f} s   ({len(v)} corridas)")

try: main()
except Exception as e: print("tiempos (se ignora):", e, file=sys.stderr)
sys.exit(0)
