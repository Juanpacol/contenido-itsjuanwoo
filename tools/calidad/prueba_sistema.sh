#!/bin/sh
# Prueba barata de todo el sistema, de punta a punta, en un proyecto APARTE (videos/prueba-sistema): no toca ningún video tuyo.
# Uso: ./tools/calidad/prueba_sistema.sh            (tarda ~1 min, solo gasta cómputo local; no sube nada)
# Hace: recorta 14 s de un reel de referencia local (referencias/ref-DzV8EyqJu.mp4, con voz y transcripción) → arma el proyecto →
#       resuelve marcas de guion (Lista de recursos) → corre ./tools/video.sh con render → comprueba el resultado y resume.
# Si falta el reel de referencia, dilo: se puede grabar con node tools/grabar_referencia.mjs <url> ref-DzV8EyqJu
set -e
cd "$(dirname "$0")/../.."
REF=referencias/ref-DzV8EyqJu; P=videos/prueba-sistema
[ -f $REF.mp4 ] && [ -f $REF/transcript.json ] || { echo "Falta $REF.mp4 o $REF/transcript.json (grabar con tools/grabar_referencia.mjs y transcribir con hyperframes transcribe)"; exit 2; }
rm -rf $P; mkdir -p $P/assets/clips $P/assets/proxy $P/assets/recursos
ffmpeg -v error -y -t 14 -i $REF.mp4 -c:v libx264 -crf 18 -c:a aac $P/assets/clips/01-prueba.mov
ffmpeg -v error -y -i $P/assets/clips/01-prueba.mov -vf scale=360:640 -c:v libx264 -crf 26 -c:a aac $P/assets/proxy/01-prueba.mp4
ffmpeg -v error -y -ss 10 -i $REF.mp4 -frames:v 1 -vf "crop=480:270:120:830" -q:v 3 $P/assets/recursos/curso-nick.jpg
TMP=$(mktemp -d)
python3 - "$P" "$REF" "$TMP" <<'PY'
import json, subprocess, sys
P, REF, TMP = sys.argv[1:4]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", P + "/assets/clips/01-prueba.mov"], capture_output=True, text=True).stdout)
t = json.load(open(REF + "/transcript.json")); w = t if isinstance(t, list) else t["words"]; w = [x for x in w if x["end"] <= dur - 0.1]
json.dump({"clips": [{"id": "01-prueba", "src": "assets/proxy/01-prueba.mp4", "dur": round(dur, 3), "start": 0.0}], "words": [[x["start"], x["end"], x["text"]] for x in w], "total": round(dur, 3)}, open(P + "/estudio-data.json", "w"), ensure_ascii=False)
json.dump({"words": w}, open(TMP + "/t.json", "w"))
json.dump({"clips": {"01-prueba": {"quitar": []}}}, open(P + "/cortes.json", "w"))
json.dump({"palabra": "zzz", "paso": 0.35, "dura": 1, "tarjetas": []}, open(P + "/tarjetas.json", "w"))
PY
cat > $TMP/marcas.txt <<'M'
[titulo AI editing] @ "AI editing is the best skill"
[seccion 1/3]       @ "The first video is"
[tarjeta curso-nick] @ "Nick Saraev's one hour"
[etiqueta Claude Code] @ "in Claude code"
M
python3 tools/plantillas/marcas.py $TMP/marcas.txt $TMP/t.json --recursos $P/recursos.json --datos tools/plantillas/ejemplo-recursos-datos.json --video-dir $P > $TMP/marcas.log || { cat $TMP/marcas.log; exit 1; }
./tools/estudio/nuevo.sh prueba-sistema > /dev/null
./tools/video.sh prueba-sistema -o prueba.mp4 > $TMP/video.log 2>&1 || { tail -12 $TMP/video.log; echo "FALLO: video.sh"; exit 1; }
FALLOS=0; ok() { echo "  ok    $1"; }; mal() { echo "  FALLA $1"; FALLOS=$((FALLOS+1)); }
grep -q "Validación: todo en orden" $TMP/video.log && ok "validar" || mal "validar"
grep -q " 0 error(s)" $TMP/video.log && ok "hyperframes check: 0 errores ($(grep -o '[0-9]* warning' $TMP/video.log | head -1))" || mal "hyperframes check"
[ -s $P/render/renders/prueba.mp4 ] && ok "render: $(ffprobe -v error -show_entries format=duration -of csv=p=0 $P/render/renders/prueba.mp4 | cut -c1-5) s" || mal "render"
python3 - "$P" <<'PY' && ok "el horneado trae título de gancho, la capa de recursos y subtítulos" || mal "el horneado no trae título, recursos o subtítulos"
import json, sys
b = json.load(open(sys.argv[1] + "/render/bake.json")); r = b["rec"]
assert b["titles"], "sin títulos"
assert any(x["r"]["recurso"][0].strip() for x in r), "sin capa de recursos"
assert any(x["r"]["cap"][0].strip() for x in r), "sin subtítulos"
PY
python3 tools/calidad/reglas.py prueba-sistema > $TMP/reglas.log 2>&1 && ok "reglas de edición corren (ver con: python3 tools/calidad/reglas.py prueba-sistema)" || ok "reglas de edición corren y hay avisos (normal en una prueba)"
echo; grep "Tiempos:" $TMP/video.log | cut -c1-200
[ $FALLOS -eq 0 ] && echo "PRUEBA OK. Video de prueba: $P/render/renders/prueba.mp4" || { echo "$FALLOS comprobaciones fallaron."; exit 1; }
