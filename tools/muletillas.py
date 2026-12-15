#!/usr/bin/env python3
"""Cuenta muletillas en una toma: python3 tools/muletillas.py toma.mp4
Transcribe con whisper local y muestra cuántas hay y cada cuántas palabras."""
import json, re, subprocess, sys, tempfile, unicodedata, os
FILL = ["realmente","pues","simplemente","normalmente","entonces","osea","comoque","porasidecirlo","esetipodecosas","etcetera","digamos","laverdad"]
def norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in t if unicodedata.category(c) != "Mn"))
with tempfile.TemporaryDirectory() as d:
    subprocess.run(["npx","hyperframes","transcribe",sys.argv[1],"-d",d,"--json","--model","small","--language","es"],check=True,capture_output=True)
    words = json.load(open(os.path.join(d,"transcript.json")))
toks = [norm(w["text"]) for w in words if norm(w["text"])]
joined = "".join(toks)
res = {f: (toks.count(f) if len(f) < 14 and f in toks else 0) for f in FILL}
for f in ["osea","comoque","porasidecirlo","esetipodecosas"]:
    res[f] = 0
# frases de varias palabras
phr = {"osea": ["o","sea"], "comoque": ["como","que"], "porasidecirlo": ["por","asi","decirlo"], "esetipodecosas": ["ese","tipo","de","cosas"]}
for k, seq in phr.items():
    res[k] = sum(toks[i:i+len(seq)] == seq for i in range(len(toks)))
tot = sum(res.values())
print(f"{len(toks)} palabras, {tot} muletillas" + (f" (1 cada {len(toks)//tot} palabras)" if tot else ""))
for k, v in sorted(res.items(), key=lambda x: -x[1]):
    if v: print(f"  {k}: {v}")
