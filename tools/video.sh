#!/bin/sh
# Un solo comando para sacar un video del Estudio a MP4.
# Uso: ./tools/video.sh <slug> [--sin-render] [--forzar] [-o nombre.mp4]
#   1. Cortes: solo si cortes.json o los datos cambiaron (y realinea subtítulos con WhisperX si está).
#   2. Sincroniza clips cortados, proxies del Estudio y clips del render.
#   3. Hornea el Estudio sin abrir ventana (Chrome sin interfaz) con la selección guardada.
#   4. Arma render/index.html, valida y corre `hyperframes check`.
#   5. Renderiza (salvo --sin-render) y saca la versión ligera para el celular.
# La selección que se hornea es videos/<slug>/estudio-seleccion.json (la que guarda el Estudio).
set -e
cd "$(dirname "$0")/.."
slug="$1"; [ -n "$slug" ] || { echo "Uso: ./tools/video.sh <slug> [--sin-render] [--forzar] [-o nombre.mp4]"; exit 2; }
shift
SIN_RENDER=0; OUT=""
while [ $# -gt 0 ]; do
  case "$1" in
    --sin-render) SIN_RENDER=1 ;;
    --forzar) FORZAR=1 ;;
    -o) shift; OUT="$1" ;;
    *) echo "Opción desconocida: $1"; exit 2 ;;
  esac
  shift
done
B="videos/$slug"
[ -d "$B" ] || { echo "No existe $B"; exit 1; }

# Medición de tiempos por etapa (tools/tiempos.py): nunca hace fallar el video. Resumen acumulado: python3 tools/tiempos.py <slug> resumen
python3 tools/tiempos.py "$slug" inicio "$SIN_RENDER"
marca() { python3 tools/tiempos.py "$slug" etapa "$*"; }
SRV=""
trap 'rc=$?; [ -n "$SRV" ] && kill $SRV 2>/dev/null; python3 tools/tiempos.py "$slug" fin $rc' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

echo "== 1/5 Cortes"
marca cortes
D="$B/estudio-data-cortado.json"
if [ -f "$B/cortes.json" ] && { [ ! -f "$D" ] || [ "$B/cortes.json" -nt "$D" ] || [ "$B/estudio-data.json" -nt "$D" ]; }; then
  [ -f "$D" ] && cp "$D" "$D.antes" && echo "Copia de las palabras anteriores en $D.antes"
  CAMB=$(python3 tools/aplicar_cortes.py "$slug" | tee /dev/stderr | sed -n 's/^CAMBIADOS://p')
  if [ -n "$CAMB" ]; then
    echo "Clips recortados de nuevo: $CAMB (los demás conservan sus subtítulos)"
    if [ -x .venv-whisperx/bin/python ]; then .venv-whisperx/bin/python tools/realinear.py "$slug" $CAMB 2>/dev/null | tail -1
    else echo "Aviso: no está .venv-whisperx; los subtítulos no se realinearon con el audio."; fi
    echo "Ojo: revisa los subtítulos de esos clips en el Estudio antes de publicar."
  fi
else
  echo "Sin cambios en cortes.json."
fi

echo "== 2/5 Sincronizar clips"
marca sincronizar
python3 tools/sincronizar.py "$slug"

python3 tools/render_grafico.py "$slug" || exit 1
echo "== 3/5 Hornear"
marca hornear
PORT=$(python3 -c "import socket;s=socket.socket();s.bind(('127.0.0.1',0));print(s.getsockname()[1]);s.close()")
python3 "$B/server.py" "$PORT" >/dev/null 2>&1 &
SRV=$!
i=0; until curl -s -o /dev/null "http://127.0.0.1:$PORT/estudio.html"; do i=$((i+1)); [ $i -gt 50 ] && { echo "El servidor no arrancó."; exit 1; }; sleep 0.1; done
node tools/hornear.mjs "$slug" "$PORT"
kill $SRV 2>/dev/null; wait $SRV 2>/dev/null || true; SRV=""

echo "== 4/5 Armar y validar"
marca armar y validar
python3 tools/armar_render.py "$slug" | tail -1
python3 tools/validar.py "$slug"
CHK=$(cd "$B/render" && npx --yes hyperframes check 2>&1 | grep -E "[0-9]+ error\(s\)" | tail -1)
echo "hyperframes check: $CHK"
case "$CHK" in *" 0 error(s)"*|"0 error(s)"*) ;; *) echo "hyperframes check encontró errores. Corre: cd $B/render && npx hyperframes check"; exit 1 ;; esac

[ "$SIN_RENDER" = 1 ] && { echo "Listo sin render (--sin-render)."; exit 0; }
if ! python3 tools/calidad/reglas.py "$slug" >/tmp/reglas_$slug.txt 2>&1; then
  grep -B1 -A4 "AVISO" /tmp/reglas_$slug.txt | grep -A5 "⛔" | head -12
  [ "$FORZAR" = 1 ] && echo "Sigo por --forzar." || { echo "No se renderiza: regla de peso alto sin cumplir (python3 tools/calidad/reglas.py $slug). Resuélvela o usa --forzar."; exit 1; }
fi

echo "== 5/5 Render"
marca render
mkdir -p "$B/render/renders"
if [ -z "$OUT" ]; then
  n=1; while ls "$B/render/renders/${slug}_borrador$n".mp4 >/dev/null 2>&1; do n=$((n+1)); done
  OUT="${slug}_borrador$n.mp4"
fi
LOG="$B/render/renders/${OUT%.mp4}.log"
(cd "$B/render" && npx --yes hyperframes render -o "renders/$OUT") > "$LOG" 2>&1 || { echo "El render falló. Detalle en $LOG"; tail -5 "$LOG"; exit 1; }
[ -f "$B/render/renders/$OUT" ] || { echo "El render no dejó archivo. Detalle en $LOG"; exit 1; }
ffmpeg -y -loglevel error -i "$B/render/renders/$OUT" -vf scale=540:-2 -c:v libx264 -crf 28 -preset fast -c:a aac -b:a 96k "$B/render/renders/${OUT%.mp4}_ligero.mp4"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$B/render/renders/$OUT")
echo "Listo: $B/render/renders/$OUT (${DUR} s) y ${OUT%.mp4}_ligero.mp4"
