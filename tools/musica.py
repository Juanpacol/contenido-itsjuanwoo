#!/usr/bin/env python3
"""Pone música de fondo bajo la voz de un video ya renderizado, sin tocar la imagen.
Mide la sonoridad de la voz y de la música (LUFS) y deja la música N dB por debajo de la voz,
con entrada y salida suaves. La música se recorta a la duración del video.
Uso: python3 tools/musica.py <video.mp4> <musica.mp3> <salida.mp4> [--db 20] [--entrada 1.5] [--salida 2.5]"""
import argparse, json, re, subprocess

p = argparse.ArgumentParser()
p.add_argument("video"); p.add_argument("musica"); p.add_argument("out")
p.add_argument("--db", type=float, default=20, help="cuántos dB por debajo de la voz va la música")
p.add_argument("--entrada", type=float, default=1.5, help="segundos de fade in")
p.add_argument("--salida", type=float, default=2.5, help="segundos de fade out al final")
a = p.parse_args()


def lufs(f, dur=None):
    cmd = ["ffmpeg", "-hide_banner", "-nostats"] + (["-t", str(dur)] if dur else []) + ["-i", f, "-map", "0:a", "-af", "loudnorm=print_format=json", "-f", "null", "-"]
    err = subprocess.run(cmd, capture_output=True, text=True).stderr
    return float(json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", err).group(0))["input_i"])


dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.video], capture_output=True, text=True).stdout)
voz, mus = lufs(a.video), lufs(a.musica, dur)
gan = (voz - a.db) - mus
print(f"Voz {voz:.1f} LUFS, música {mus:.1f} LUFS -> música a {voz - a.db:.1f} LUFS (ganancia {gan:+.1f} dB)")
fx = f"[1:a]atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,volume={gan:.2f}dB,afade=t=in:d={a.entrada},afade=t=out:st={dur - a.salida:.3f}:d={a.salida}[m];" \
     f"[0:a][m]amix=inputs=2:duration=first:normalize=0[a]"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.video, "-i", a.musica, "-filter_complex", fx, "-map", "0:v", "-map", "[a]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out], check=True)
print(f"Listo: {a.out} ({dur:.1f} s); mezcla final {lufs(a.out):.1f} LUFS")
