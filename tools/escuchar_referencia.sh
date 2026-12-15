#!/bin/sh
# Analiza el sonido de un video de referencia (grabación de pantalla con audio).
# Uso: ./tools/escuchar_referencia.sh referencias/creador.mp4
# Deja en referencias/<nombre>/:
#   voz.wav y efectos.wav (separados con Demucs), timeline.json (eventos de sonido
#   con su segundo, tipo y fuerza, más los cortes de imagen) y sheet.png (cuadros,
#   espectrograma y eventos en una sola imagen).
set -e
cd "$(dirname "$0")/.."
v="$1"; [ -f "$v" ] || { echo "No existe $v"; exit 1; }
n=$(basename "$v"); n="${n%.*}"; o="referencias/$n"; mkdir -p "$o"
E=.venv-earshot/bin
ffmpeg -v error -y -i "$v" -vn -ac 2 -ar 44100 "$o/audio.wav"
$E/python -m demucs --two-stems vocals -n htdemucs -o "$o/sep" "$o/audio.wav" >/dev/null 2>&1
mv "$o/sep/htdemucs/audio/vocals.wav" "$o/voz.wav"; mv "$o/sep/htdemucs/audio/no_vocals.wav" "$o/efectos.wav"; rm -rf "$o/sep"
$E/earshot timeline "$o/efectos.wav" --video "$v" --detail high --json > "$o/timeline.json"
$E/earshot sheet "$o/efectos.wav" --video "$v" --detail high -o "$o/sheet.png" >/dev/null
echo "Listo: $o (timeline.json, sheet.png, voz.wav, efectos.wav)"
