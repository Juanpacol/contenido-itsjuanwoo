#!/usr/bin/env python3
"""Parte un reel en piezas: detecta los cambios de pantalla y saca clip y cuadros de cada tramo.

  python3 tools/efectos.py detectar referencias/<nombre>.mp4     tramos entre cambios, con hoja de cuadros
  python3 tools/efectos.py clips tools/estudio/efectos/<nombre>.json   un clip por pieza descrita

Todo queda en referencias/<nombre>/ (local, fuera de git). Solo lee el reel.
La detección solo da tiempos: qué es cada pieza se escribe mirando la hoja."""
import json, re, subprocess, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
UMBRAL = 60  # promedio de diferencia entre dos cuadros para contarlo como cambio de pantalla
MINIMO = 0.5  # segundos; cambios más juntos son el mismo tramo


def correr(*a):
    return subprocess.run(a, check=True, capture_output=True, text=True).stdout


def detectar(reel):
    filtro = ("tblend=all_mode=difference,lutyuv=y='if(gt(val,40),255,0)':u=128:v=128,"
              "signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-")
    salida = correr("ffmpeg", "-v", "error", "-i", str(reel), "-vf", filtro, "-f", "null", "-")
    dur = float(correr("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(reel)))
    cortes = [0.0]
    for t, v in re.findall(r"pts_time:([\d.]+)\s*\n.*?YAVG=([\d.]+)", salida):
        if float(v) > UMBRAL and float(t) - cortes[-1] >= MINIMO:  # tblend entrega el par fechado en el cuadro nuevo
            cortes.append(round(float(t), 3))
    return list(zip(cortes, cortes[1:] + [round(dur, 3)]))


def hoja(reel, tramos, destino):
    """Una fila por tramo con 6 cuadros repartidos."""
    filas = []
    for n, (a, b) in enumerate(tramos, 1):
        cuadros = []
        for i in range(6):
            p = destino / f"_{n:02d}_{i}.png"
            correr("ffmpeg", "-v", "error", "-y", "-ss", f"{a + (b - a) * (i + .4) / 6:.3f}", "-i", str(reel),
                   "-frames:v", "1", "-vf", "scale=180:320", str(p))
            cuadros.append(p)
        fila = destino / f"fila_{n:02d}.png"
        correr("ffmpeg", "-v", "error", "-y", *sum([["-i", str(p)] for p in cuadros], []),
               "-filter_complex", "hstack=6", str(fila))
        filas.append(fila)
        for p in cuadros:
            p.unlink()
    for k in range(0, len(filas), 6):
        grupo = filas[k:k + 6]
        out = destino / f"hoja_{k // 6 + 1}.png"
        if len(grupo) == 1:
            out.write_bytes(grupo[0].read_bytes())
        else:
            correr("ffmpeg", "-v", "error", "-y", *sum([["-i", str(p)] for p in grupo], []),
                   "-filter_complex", f"vstack={len(grupo)}", str(out))
    for p in filas:
        p.unlink()


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("detectar", "clips"):
        raise SystemExit(__doc__)
    if sys.argv[1] == "detectar":
        reel = Path(sys.argv[2])
        destino = RAIZ / "referencias" / reel.stem / "efectos"
        destino.mkdir(parents=True, exist_ok=True)
        tramos = detectar(reel)
        hoja(reel, tramos, destino)
        for n, (a, b) in enumerate(tramos, 1):
            print(f"{n:2d}  {a:6.2f} - {b:6.2f}")
        return
    ficha = json.load(open(sys.argv[2], encoding="utf-8"))
    reel = RAIZ / "referencias" / f"{ficha['reel']}.mp4"
    destino = RAIZ / "referencias" / ficha["reel"] / "efectos"
    destino.mkdir(parents=True, exist_ok=True)
    for p in ficha["piezas"]:
        correr("ffmpeg", "-v", "error", "-y", "-ss", str(p["desde"]), "-i", str(reel), "-t", f"{p['hasta'] - p['desde']:.3f}",
               "-vf", "scale=360:-2", "-c:v", "libx264", "-crf", "26", "-c:a", "aac", str(destino / f"{p['id']}.mp4"))
    print(f"{len(ficha['piezas'])} clips en {destino.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
