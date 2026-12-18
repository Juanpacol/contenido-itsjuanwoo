#!/usr/bin/env python3
"""Ordena las ramas del repo: cuáles se pueden borrar, cuáles tienen trabajo sin unir y cuáles están en uso por una carpeta de trabajo (worktree).
SOLO LEE por defecto. Uso: python3 tools/ramas.py [--borrar] [--remoto]
  --borrar   borra las ramas LOCALES ya unidas a main (y quita su worktree si no tiene cambios sin guardar). Nunca toca main, la rama actual ni ramas con trabajo sin unir.
  --remoto   con --borrar, borra también la rama en origin (acción hacia afuera: pide tu OK antes).
Regla completa: knowledge/orquestacion.md («Ramas»)."""
import subprocess, sys

def g(*a, ok=False):
    r = subprocess.run(["git", *a], capture_output=True, text=True)
    if r.returncode and not ok: sys.exit(r.stderr.strip() or "error de git")
    return r.stdout.strip()

def main():
    borrar, remoto = "--borrar" in sys.argv, "--remoto" in sys.argv
    actual = g("branch", "--show-current"); principal = "main"
    unidas = set(g("branch", "--merged", principal, "--format=%(refname:short)").split())
    wt = {}
    cur = None
    for l in g("worktree", "list", "--porcelain").splitlines():
        if l.startswith("worktree "): cur = l[9:]
        elif l.startswith("branch refs/heads/"): wt[l[18:]] = cur
    remotas = set(g("branch", "-r", "--format=%(refname:short)").replace("origin/", "").split())
    ramas = g("branch", "--format=%(refname:short)").split()
    borrables, con_trabajo, en_uso = [], [], []
    sucias = {b for b, d in wt.items() if subprocess.run(["git", "-C", d, "status", "--porcelain"], capture_output=True, text=True).stdout.strip()}
    for b in ramas:
        if b in (principal, actual): continue
        if b in sucias: en_uso.append(b)   # carpeta con cambios sin guardar: puede haber alguien trabajando (p. ej. un worker de Antigravity)
        elif b in unidas: borrables.append(b)
        else:
            n = g("rev-list", "--count", f"{principal}..{b}")
            con_trabajo.append((b, n, b in wt, b in remotas))
    print(f"Rama actual: {actual}. Ramas en total: {len(ramas)}.\n")
    print(f"Ya unidas a {principal} (se pueden borrar): {len(borrables)}")
    for b in borrables: print(f"  · {b}" + (f"   [worktree: {wt[b]}]" if b in wt else "") + ("   [en origin]" if b in remotas else ""))
    print(f"\nCon trabajo sin unir (decide: unir o descartar): {len(con_trabajo)}")
    for b, n, w, r in con_trabajo: print(f"  · {b}: {n} commit(s) sin unir" + ("   [worktree]" if w else "") + ("   [en origin]" if r else "   [solo local]"))
    if en_uso:
        print(f"\nEn uso ahora (cambios sin guardar en su carpeta; no se tocan): {len(en_uso)}")
        for b in en_uso: print(f"  · {b}   [worktree: {wt[b]}]")
    if not borrar:
        print("\nSolo lectura. Para borrar las unidas: python3 tools/ramas.py --borrar [--remoto]"); return
    for b in borrables:
        if b in wt:
            r = subprocess.run(["git", "worktree", "remove", wt[b]], capture_output=True, text=True)
            if r.returncode: print(f"  no se quitó el worktree de {b}: {r.stderr.strip()}"); continue
        g("branch", "-d", b); print(f"  borrada {b}")
        if remoto and b in remotas: g("push", "origin", "--delete", b, ok=True); print(f"    borrada en origin")

if __name__ == "__main__":
    main()
