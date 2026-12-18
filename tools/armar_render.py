#!/usr/bin/env python3
"""Arma el proyecto HyperFrames de un video a partir de lo que el Estudio 'hornea'.
Uso: python3 tools/armar_render.py cv-v2
Lee videos/<slug>/render/bake.json (lo genera el Estudio con ?cortado=1, ver knowledge/biblioteca-estilos.md)
y escribe videos/<slug>/render/index.html + assets. Re-ejecutar tras cambiar estilos."""
import json, os, re, shutil, subprocess, sys

slug = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))  # raíz del repo donde está este script (sirve desde cualquier worktree)
R = f"{ROOT}/videos/{slug}/render"
B = json.load(open(f"{R}/bake.json"))
sel = B["sel"]
TOTAL = B["total"]
os.makedirs(f"{R}/assets/fonts", exist_ok=True)
os.makedirs(f"{R}/assets/sfx", exist_ok=True)
os.makedirs(f"{R}/assets/logos", exist_ok=True)
if os.path.isdir(f"{ROOT}/videos/{slug}/assets/recursos"):  # capturas reales de las tarjetas de recurso (Lista de recursos)
    shutil.rmtree(f"{R}/assets/recursos", ignore_errors=True)
    shutil.copytree(f"{ROOT}/videos/{slug}/assets/recursos", f"{R}/assets/recursos")
if os.path.isdir(f"{ROOT}/videos/{slug}/recortes"):  # recortes de persona para el texto detrás de ti (tools/recorte.py)
    shutil.rmtree(f"{R}/assets/recortes", ignore_errors=True)
    shutil.copytree(f"{ROOT}/videos/{slug}/recortes", f"{R}/assets/recortes")

# ---------- gráficos colocados (pieza Gráfico): vídeo con su propia pista; la voz es la de la toma ----------
GRAF_HTML = []
for k, g in enumerate(B.get("graficos", [])):
    d = f"{ROOT}/videos/{slug}/assets/graficos"
    arch = next((f"{g['grafico']}.{e}" for e in ("webm", "mp4") if os.path.exists(f"{d}/{g['grafico']}.{e}")), None)
    if not arch: sys.exit(f"Falta el render del gráfico {g['grafico']}: corre python3 tools/render_grafico.py {slug}")
    os.makedirs(f"{R}/assets/graficos", exist_ok=True)
    shutil.copy2(f"{d}/{arch}", f"{R}/assets/graficos/{arch}")
    z = {"pantalla": 8, "delante": 5, "detras": 4, "encima": 60}.get(g["modo"], 4)
    dx, dy = (g.get("desplazar") or [0, 0])
    desp = f"transform:translate({dx * 0.3:.1f}px,{dy * 0.3:.1f}px);" if (dx or dy) else ""   # desplazar va en px del video final (1080 de ancho); el render usa 324
    GRAF_HTML.append(f'<video id="g{k}" class="clip" src="assets/graficos/{arch}" data-start="{g["a"]:.3f}" data-duration="{g["b"] - g["a"]:.3f}" data-track-index="11" muted playsinline style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:{z};{desp}"></video>')
    if g["modo"] == "detras":
        c = next(c for c in B["clips"] if c["id"] == g["clip"])
        pe = f"{ROOT}/videos/{slug}/assets/personas/{c['id']}.webm"
        if not os.path.exists(pe): sys.exit(f"Falta el recorte de la persona de {c['id']} para el gráfico «detrás» (fase 4: tools/persona_recorte.py).")
        shutil.copy2(pe, f"{R}/assets/graficos/persona-{c['id']}.webm")
        GRAF_HTML.append(f'<video id="p{k}" class="clip" src="assets/graficos/persona-{c["id"]}.webm" data-start="{c["start"]:.3f}" data-duration="{c["dur"]:.3f}" data-track-index="12" muted playsinline style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:5"></video>')

# ---------- assets ----------
for f in os.listdir(f"{ROOT}/videos/{slug}/assets/fonts"):
    if f.endswith((".ttf", ".woff2")):
        shutil.copy2(f"{ROOT}/videos/{slug}/assets/fonts/{f}", f"{R}/assets/fonts/{f}")
for f in os.listdir(f"{ROOT}/videos/{slug}/assets/logos"):
    if f.endswith(".svg"):
        shutil.copy2(f"{ROOT}/videos/{slug}/assets/logos/{f}", f"{R}/assets/logos/{f}")
# la imagen del CV solo existe en videos con un clip de CV en pantalla; sin ella el render no lleva esa capa (antes fallaba en cualquier otro video)
TIENE_CV = os.path.exists(f"{ROOT}/videos/{slug}/assets/cv_color_tapado.png")
if TIENE_CV: shutil.copy2(f"{ROOT}/videos/{slug}/assets/cv_color_tapado.png", f"{R}/assets/cv_color_tapado.png")
CVI = '<img id="cvi" src="assets/cv_color_tapado.png">' if TIENE_CV else ""
for c in B["clips"]:
    src = f"{ROOT}/videos/{slug}/assets/render-clips/{c['id']}.mp4"
    dst = f"{R}/assets/{c['id']}.mp4"
    if not os.path.exists(dst):
        os.link(src, dst)

# ---------- paleta ----------
PAL = {"--bloque": "#E11D2E", "--kw": "#FFE14D", "--acc": "#E11D2E", "--pill": "#E11D2E", "--card": "#1c1c1c", "--cardT": "#fff", "--deep": "#111"}
if sel.get("pal") != "marca":
    p = json.load(open(f"{ROOT}/videos/{slug}/assets/paleta.json"))["roles"]
    PAL = {"--bloque": "#E11D2E", "--kw": p["palabra_clave"], "--acc": p["acento_calido"] if sel["pal"] == "entorno" else p["firma"],
           "--pill": p["acento_profundo"] if sel["pal"] == "entorno" else p["firma"], "--card": p["tarjeta"], "--cardT": p["texto_oscuro"], "--deep": p["acento_profundo"]}

# ---------- keyframes y reglas del Estudio ----------
est = open(f"{ROOT}/tools/estudio/estudio.html").read()
css = re.search(r"<style>(.*?)</style>", est, re.S).group(1)
KEYF = "".join(re.findall(r"@keyframes [a-zA-Z0-9]+\{.*?\}\}", css))  # keyframes simples (pueden tener anidado)
KEYF = "\n".join(m for m in re.findall(r"@keyframes \w+\{(?:[^{}]|\{[^{}]*\})*\}", css))

# ---------- sonidos ----------
_cat = json.load(open(f"{ROOT}/tools/estudio/catalogo.json"))
SFXF = _cat["sonidos"]  # una sola fuente de verdad: el catálogo del Estudio
GAIN = _cat.get("ganancia", {})
sfxmap = {**SFXF, **(sel.get("sfxMap") or {})}


def dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip()
    return float(out)


audio = []
for i, (t, k) in enumerate(B["sfx"]):
    rel = sfxmap[k]
    name = rel.replace("/", "_")
    src = f"{ROOT}/assets/sfx/{rel}"
    if not os.path.exists(f"{R}/assets/sfx/{name}"):
        shutil.copy2(src, f"{R}/assets/sfx/{name}")
    d = min(dur(src), TOTAL - t)
    audio.append(f'<audio id="sfx{i}" src="assets/sfx/{name}" data-start="{max(0, t):.3f}" data-duration="{d:.3f}" data-volume="{GAIN.get(k, 0.8)}" data-track-index="{2 + (i % 3)}"></audio>')

# ---------- sonido de los gráficos, pantallas de color y música (efectos a -30 dBFS de pico; la música bajo la voz) ----------
def _pico(path):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.search(r"max_volume: (-?[0-9.]+) dB", r)
    return float(m.group(1)) if m else -3.0

def _efecto(k, t, extra, pico_db=-30.0):
    rel = sfxmap[k]; name = rel.replace("/", "_"); src = f"{ROOT}/assets/sfx/{rel}"
    if not os.path.exists(f"{R}/assets/sfx/{name}"): shutil.copy2(src, f"{R}/assets/sfx/{name}")
    if t >= TOTAL: return
    vol = 10 ** ((pico_db - _pico(src)) / 20); d = min(dur(src), TOTAL - t)
    audio.append(f'<audio id="sfx{len(audio)}" src="assets/sfx/{name}" data-start="{max(0, t):.3f}" data-duration="{d:.3f}" data-volume="{min(1.0, vol):.4f}" data-track-index="{2 + (len(audio) % 3)}"></audio>')

tl = sel.get("tlf") or {}
if tl.get("momentos") and sel.get("trans") == "corte-color":   # pantalla de color: whoosh al entrar y otro más corto al salir con el iris
    for m in tl["momentos"]:
        _efecto("whoosh", m, 0); _efecto("whoosh-papel", m + tl.get("dur", 1.2) - 0.3, 0)
for g in B.get("graficos", []):
    gj = f"{ROOT}/tools/plantillas/graficos/{g['grafico']}/grafico.json"
    for seg, k in (json.load(open(gj)).get("sonidos", []) if os.path.exists(gj) else []):
        _efecto(k, g["a"] + seg, 0)
mus = sel.get("musica")
if mus and os.path.exists(f"{ROOT}/assets/musica/{mus['archivo']}"):   # música: nivel fijo bajo la voz (data-volume); la envolvente de volumen MULTIPLICA ese nivel (v=1), no lo reemplaza
    os.makedirs(f"{R}/assets/musica", exist_ok=True); shutil.copy2(f"{ROOT}/assets/musica/{mus['archivo']}", f"{R}/assets/musica/{mus['archivo']}")
    base = 10 ** (mus.get("db", -26.8) / 20); ent, cola = mus.get("entrada", 2.0), mus.get("cola", 4.0)
    auto = json.dumps({"version": 1, "lanes": [{"target": "volume", "points": [{"t": 0, "v": 0}, {"t": ent, "v": 1}, {"t": max(ent, TOTAL - cola), "v": 1}, {"t": TOTAL, "v": 0}]}]}).replace('"', "&quot;")
    audio.append(f'<audio id="musica" src="assets/musica/{mus["archivo"]}" data-start="0" data-duration="{TOTAL:.3f}" data-volume="{base:.4f}" data-automation="{auto}" data-track-index="1"></audio>')


# ---------- segmentos por canal ----------
rec = B["rec"]


def segments(key):
    out, cur, t0 = [], None, 0
    for i, r in enumerate(rec):
        v = json.dumps(r["r"].get(key))
        if v != cur:
            if cur is not None:
                out.append((t0, r["t"], json.loads(cur)))
            cur, t0 = v, r["t"]
    out.append((t0, TOTAL, json.loads(cur)))
    return out


def esc(s):
    return s.replace("&", "&amp;") if False else s


clips_html, n = [], 0
for key, cls in (("cap", "cap"), ("ttl", "ttl"), ("logo", "logo"), ("tarj", "tarj"), ("rec", "recorte"), ("recurso", "recurso"), ("stk", "stk")):
    for a, b, v in segments(key):
        if not v or not v[0].strip() or b - a < 0.02 or "data-ph" in v[0]:  # marcadores de captura pendiente no entran al render
            continue
        n += 1
        html_v = v[0].replace("src=\"recortes/", "src=\"assets/recortes/").replace("url(recortes/", "url(assets/recortes/")  # el Estudio las pide como recortes/…; en el render viven en assets/recortes/
        clips_html.append(f'<div id="s{n}" class="clip {cls}" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="{ {"cap": 5, "ttl": 6, "logo": 7, "tarj": 4, "rec": 8, "recurso": 9, "stk": 10}[key] }" style="{v[1]}">{html_v}</div>')

# ---------- estado del CV (instantáneo + tween de la hoja) ----------


def css_to_dict(s):
    d = {}
    for part in s.split(";"):
        if ":" in part:
            k, val = part.split(":", 1)
            d[k.strip()] = val.strip()
    return d


def camel(k):
    return re.sub(r"-([a-z])", lambda m: m.group(1).upper(), k)


tw = []  # líneas de GSAP
prev = {}
for r in rec:
    t = r["t"]
    cvw, cvi, dim = [css_to_dict(x) for x in r["r"]["cvw"][:3]]
    face = css_to_dict(r["r"]["v"])
    shown = cvw.get("display") == "block"
    # cvw
    sig = json.dumps([cvw, face, shown])
    if prev.get("cv") != sig:
        prev["cv"] = sig
        props = {"display": cvw.get("display", "none"), "clipPath": cvw.get("clip-path", "none"), "background": cvw.get("background", "none"),
                 "backdropFilter": cvw.get("backdrop-filter", "none")}
        tw.append(f'tl.set("#cvw",{json.dumps(props)},{t:.3f});')
        ty = re.search(r"translateY\((-?[\d.]+)px\)", face.get("transform", ""))
        tw.append(f'tl.set("#face",{{y:{ty.group(1) if ty else 0}}},{t:.3f});')
        tw.append(f'tl.set("#face",{{filter:{json.dumps(face.get("filter", "none"))}}},{t:.3f});')
    # empuje lento (scale en #inner) y viñeta leve, tal como los calcula el Estudio
    isc = re.search(r"scale\(([\d.]+)\)", r["r"]["inner"])
    isv = isc.group(1) if isc else "1"
    if prev.get("isc") != isv:
        prev["isc"] = isv
        tw.append(f'tl.set("#inner",{{scale:{isv}}},{t:.3f});')
    vg = str(r["r"].get("vig", "0") or "0")
    if prev.get("vg") != vg:
        prev["vg"] = vg
        tw.append(f'tl.set("#vig",{{opacity:{vg}}},{t:.3f});')
    # cvi: base + tween de transform
    base = {k: v for k, v in cvi.items() if k not in ("transform", "transform-origin")}
    bsig = json.dumps(base)
    if prev.get("cvib") != bsig:
        prev["cvib"] = bsig
        tw.append(f'tl.set("#cvi",{{cssText:{json.dumps(";".join(f"{k}:{v}" for k, v in base.items()))}}},{t:.3f});')
    tf, org = cvi.get("transform", "none"), cvi.get("transform-origin", "50% 50%")
    if prev.get("cvit") != (tf, org) and shown:
        prev["cvit"] = (tf, org)
        y = re.search(r"translateY\((-?[\d.]+)px\)", tf)
        s = re.search(r"scale\(([\d.]+)\)", tf)
        tw.append(f'tl.set("#cvi",{{transformOrigin:{json.dumps(org)}}},{t:.3f});')
        tw.append(f'tl.to("#cvi",{{y:{y.group(1) if y else 0},scale:{s.group(1) if s else 1},duration:0.5,ease:"power3.out",overwrite:"auto"}},{t:.3f});')
    # dim: el Estudio lo apaga al salir de la ventana; el muestreo no pasa por esa rama
    dop = float(dim.get("opacity", "0")) if shown else 0.0
    dsig = json.dumps([dop, dim.get("background"), dim.get("clip-path")])
    if prev.get("dim") != dsig:
        prev["dim"] = dsig
        dprops = {"clipPath": dim.get("clip-path", "none"), "background": dim.get("background", "none")}
        tw.append(f'tl.set("#dim",{json.dumps(dprops)},{t:.3f});')
        tw.append(f'tl.to("#dim",{{opacity:{dop},duration:0.4,ease:"power1.out",overwrite:"auto"}},{t:.3f});')

init_tw = [re.sub(r"^tl\.set\((.*),0\.000\);$", r"gsap.set(\1);", x) for x in tw if re.search(r",0\.000\);$", x) and x.startswith("tl.set(")]
tw = [x for x in tw if not (re.search(r",0\.000\);$", x) and x.startswith("tl.set("))]

# ---------- documento ----------
vid = "".join(
    f'<video id="v{i}" class="clip" src="assets/{c["id"]}.mp4" data-start="{c["start"]:.3f}" data-duration="{c["dur"]:.3f}" data-track-index="0" data-has-audio="true" playsinline style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover"></video>\n    '
    for i, c in enumerate(B["clips"]))
palcss = ";".join(f"{k}:{v}" for k, v in PAL.items())

html = f"""<!doctype html>
<html lang="es" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
@font-face{{font-family:"Inter";src:url(assets/fonts/Inter-Variable.ttf);font-weight:100 900}}
@font-face{{font-family:"Instrument Serif";src:url(assets/fonts/InstrumentSerif-Italic.ttf);font-style:italic}}
@font-face{{font-family:"Instrument Serif";src:url(assets/fonts/InstrumentSerif-Regular.ttf);font-style:normal}}
@font-face{{font-family:"Archivo Black";src:url(assets/fonts/ArchivoBlack-Regular.ttf)}}
@font-face{{font-family:"Yellowtail";src:url(assets/fonts/Yellowtail-Regular.ttf)}}
@font-face{{font-family:"Caveat";src:url(assets/fonts/Caveat-Regular.woff2)}}
@font-face{{font-family:"Montserrat";src:url(assets/fonts/Montserrat-Black.ttf);font-weight:900}}
@font-face{{font-family:"JetBrains Mono";src:url(assets/fonts/JetBrainsMono-Variable.ttf);font-weight:100 900}}
{KEYF}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#000}}
#root{{position:absolute;inset:0;font-family:Inter,system-ui,sans-serif}}
#st{{position:absolute;left:0;top:0;width:324px;height:576px;transform:scale(3.333333);transform-origin:0 0;overflow:hidden;{palcss}}}
#inner{{position:absolute;inset:0}}
#face{{position:absolute;inset:0}}
#cvw{{position:absolute;inset:0;background:#0a0a0a;display:none;overflow:hidden}}
#cvi{{position:absolute;left:0;width:324px;top:78px}}
.ov{{position:absolute;inset:0}}
.cap{{position:absolute;left:0;right:0;text-align:center;padding:0 12px;z-index:6}}
.cap .g{{display:inline-block;font-size:27px;line-height:1.1;color:#fff}}
.ttl{{position:absolute;left:0;right:0;text-align:center;padding:0 14px;z-index:6}}
.logo{{position:absolute}}
.tarj{{position:absolute;inset:0;z-index:5}}
.recorte{{position:absolute;inset:0;z-index:7}}
.recurso{{position:absolute;inset:0;z-index:5}}
.stk{{position:absolute;inset:0;z-index:7;pointer-events:none}}
.recorte img{{width:100%;height:100%;object-fit:cover;display:block}}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.3f}" data-width="1080" data-height="1920">
  <div id="st">
    <div id="inner">
      <div id="face">
    {vid}</div>
      <div id="cvw">{CVI}</div>
    </div>
    <div id="dim" class="ov" style="opacity:0;z-index:3"></div>
    <div id="vig" class="ov" style="opacity:0;z-index:3;background:radial-gradient(ellipse at center,transparent 48%,rgba(0,0,0,.8) 100%)"></div>
    {chr(10).join("    " + h for h in clips_html)}
    {chr(10).join("    " + h for h in GRAF_HTML)}
  </div>
  {chr(10).join("  " + a for a in audio)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(init_tw + tw)}
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body>
</html>
"""
open(f"{R}/index.html", "w").write(html)
print(f"index.html: {len(clips_html)} clips de texto, {len(audio)} sonidos, {len(tw)} instrucciones del CV")
