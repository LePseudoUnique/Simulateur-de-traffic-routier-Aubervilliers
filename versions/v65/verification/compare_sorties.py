"""Compare les fichiers de deux calculs complets. usage : compare_sorties.py dossier_ref dossier_neuf
La carte contient des identifiants que folium tire au hasard à chaque calcul : ils sont renumérotés avant comparaison."""
import sys, os, re
def neutre(t):
    k = {}
    return re.sub(r"[0-9a-f]{32}", lambda m: k.setdefault(m[0], "id%d" % len(k)), t)
a, b = sys.argv[1:3]
for f in sorted(os.listdir(a)):
    p, q = os.path.join(a, f), os.path.join(b, f)
    if os.path.isdir(p) or f.startswith(("run.", "etude_")): continue
    if not os.path.exists(q): print("ABSENT", f); continue
    x, y = open(p, "rb").read(), open(q, "rb").read()
    if x == y: print("identique", f); continue
    if f.endswith(".html"):
        x, y = neutre(x.decode()), neutre(y.decode())
        if x == y: print("identique hors identifiants aléatoires", f); continue
        X, Y = x.splitlines(), y.splitlines(); n = [(u, v) for u, v in zip(X, Y) if u != v]
        print("DIFFERENT", f, len(X), len(Y), len(n))
        for u, v in n[:3]:
            k = next(j for j, (c, d) in enumerate(zip(u, v)) if c != d); print("   ", u[max(0, k-150):k+80], "\n   >", v[max(0, k-150):k+80])
    else: print("DIFFERENT", f)
