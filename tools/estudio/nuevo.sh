#!/bin/sh
# Prepara el Estudio para un video: ./tools/estudio/nuevo.sh <slug>
# Enlaza (no copia) el estudio, el servidor y las fuentes, así cada estilo nuevo
# que se agregue a tools/estudio/estudio.html queda disponible en todos los videos.
# Requisitos del video: assets/proxy/*.mp4 y estudio-data.json (clips + palabras).
set -e
cd "$(dirname "$0")/../.."
d="videos/$1"; [ -d "$d" ] || { echo "No existe $d"; exit 1; }
ln -sf ../../tools/estudio/estudio.html "$d/estudio.html"
ln -sf ../../tools/estudio/server.py "$d/server.py"
ln -sf ../../tools/estudio/recetas/index.json "$d/recetas.json"
mkdir -p "$d/assets"; for x in fonts logos sfx; do [ -e "$d/assets/$x" ] || ln -s ../../../assets/$x "$d/assets/$x"; done
python3 tools/paleta.py "$d/assets/paleta.json" "$d"/assets/proxy/*.mp4
echo "Listo. Abre: cd $d && python3 server.py 4323  ->  http://127.0.0.1:4323/estudio.html"
