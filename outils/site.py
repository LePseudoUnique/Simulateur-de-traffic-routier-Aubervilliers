#!/usr/bin/env python3
"""Prépare le site public à partir du dépôt, sans rien modifier dans le dépôt.

  python3 outils/site.py <dossier de sortie, neuf>

Le dépôt garde tout. Le site reprend tout, sauf les fichiers de travail des versions
(sous-dossiers comme sources/, calcul/ ou preparation/), qui restent lisibles sur GitHub.
Toutes les pages .html sont gardées, à la même adresse.
Raison : GitHub Pages limite un site publié à 1 Go.
"""
import os, shutil, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMITE = 950_000_000          # marge sous la limite de 1 Go
DOSSIERS_GARDES = {'apercu'}  # sous-dossiers d'une version publiés en entier

def garde(q):
    m = q.split('/')
    if m[0] != 'versions' or len(m) <= 3: return True
    return m[2] in DOSSIERS_GARDES or q.endswith('.html')

if len(sys.argv) != 2: sys.exit(__doc__)
S = os.path.abspath(sys.argv[1])
if os.path.exists(S): sys.exit(S + ' existe déjà : choisir un dossier neuf.')
total = pages = 0
for d, sous, noms in os.walk(R):
    sous[:] = sorted(x for x in sous if x not in ('.git', '.github') and os.path.join(d, x) != S)
    for n in sorted(noms):
        p = os.path.join(d, n); q = os.path.relpath(p, R).replace(os.sep, '/')
        if not garde(q): continue
        c = os.path.join(S, q); os.makedirs(os.path.dirname(c), exist_ok=True); shutil.copyfile(p, c)
        total += os.path.getsize(p); pages += q.endswith('.html')
print(f'{pages} pages, {total / 1e6:.0f} Mo')
if total > LIMITE: sys.exit('Site trop lourd pour GitHub Pages : rien ne doit être publié.')
