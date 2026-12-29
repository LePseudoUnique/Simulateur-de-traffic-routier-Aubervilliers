#!/usr/bin/env python3
"""Recrée un dossier complet, avec les gros fichiers rangés ailleurs dans le dépôt (fichiers_identiques.csv).
usage : python3 outils/reconstituer.py versions/v92 <nouveau dossier>"""
import csv, hashlib, os, shutil, sys
if len(sys.argv) != 3: sys.exit(__doc__)
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src, dest = os.path.join(R, sys.argv[1]), sys.argv[2]
if os.path.exists(dest): sys.exit('Ce dossier existe déjà : ' + dest)
shutil.copytree(src, dest)
t = os.path.join(dest, 'fichiers_identiques.csv'); n = 0
if os.path.exists(t):
    for l in csv.DictReader(open(t, encoding='utf8'), delimiter=';'):
        b = open(os.path.join(R, l['identique_a']), 'rb').read()
        if hashlib.sha1(b).hexdigest() != l['sha1']: sys.exit('Fichier modifié depuis : ' + l['identique_a'])
        c = os.path.join(dest, l['fichier']); os.makedirs(os.path.dirname(c), exist_ok=True); open(c, 'wb').write(b); n += 1
    os.remove(t)
print(dest, ':', n, 'fichiers remis en place')
