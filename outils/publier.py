#!/usr/bin/env python3
"""Ajoute un dossier du projet à ce dépôt, sans jamais toucher à ce qui y est déjà.

  python3 outils/publier.py version   "<dossier de la version>" v93 --cles <fichier de clés>
  python3 outils/publier.py recherche "<dossier de recherche>" [nom] --cles <fichier de clés>

- « version » copie dans versions/v93/, puis met la page simulateur_v93.html dans index.html (sauf --sans-index).
- « recherche » copie dans recherches/<nom>/.
- Une version ou une recherche déjà présente n'est jamais réécrite : le programme s'arrête.
- Les fichiers de outils/exclusions.txt ne sont pas copiés.
- --cles : fichier local, hors du dépôt, avec une clé par ligne. Si l'une d'elles est trouvée, rien n'est copié. Répétable.
- Un fichier de plus de 50 Ko déjà présent ailleurs n'est pas recopié : il est noté dans fichiers_identiques.csv.
  outils/reconstituer.py remet tout en place. Raison : GitHub Pages refuse un site de plus de 1 Go.
"""
import argparse, csv, fnmatch, hashlib, os, re, shutil, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEUIL = 50_000
EMPREINTES = os.path.join(R, 'outils', 'empreintes.csv')
MOTIFS = re.compile(rb'AIza[\w-]{30}|gh[pousr]_\w{30}|-----BEGIN [A-Z ]*PRIVATE KEY|(?i:api_?key|apikey|token|password)["\']?\s*[:=]\s*["\'][A-Za-z0-9_\-]{24,}["\']')

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument('genre', choices=['version', 'recherche']); a.add_argument('source'); a.add_argument('nom', nargs='?')
a.add_argument('--cles', action='append', default=[]); a.add_argument('--sans-index', action='store_true')
o = a.parse_args()
src = os.path.abspath(o.source); base = os.path.basename(src)
nom = o.nom or base
if not re.fullmatch(r'[\w.-]+', nom): sys.exit('Nom sans espace ni accent spécial attendu : ' + nom)
rel = f"{'versions' if o.genre == 'version' else 'recherches'}/{nom}"
dest = os.path.join(R, rel)
if os.path.exists(dest): sys.exit(rel + ' existe déjà : rien n\'est modifié. Choisir un autre nom.')
if not o.cles: print('Attention : sans --cles, seules les formes de clés connues sont cherchées.')
cles = [c for f in o.cles for c in open(f, encoding='utf-8-sig').read().split() if len(c) >= 16]
exclus = [l.split('#')[0].strip() for l in open(os.path.join(R, 'outils', 'exclusions.txt'), encoding='utf8')]
exclus = [e for e in exclus if e]
deja = {}
if os.path.exists(EMPREINTES):
    deja = {l['sha1']: l['chemin'] for l in csv.DictReader(open(EMPREINTES, encoding='utf8'), delimiter=';')}

copies, renvois, laisses, alertes = [], [], [], []
for d, sous, noms in os.walk(src):
    sous.sort()
    for n in sorted(noms):
        p = os.path.join(d, n); q = os.path.relpath(p, src).replace(os.sep, '/')
        if any(fnmatch.fnmatch(f'{nom}/{q}', e) for e in exclus): laisses.append(q); continue
        b = open(p, 'rb').read()
        if len(b) > 95_000_000: alertes.append((q, 'plus de 95 Mo, refusé par GitHub'))
        if any(c.encode() in b for c in cles) or MOTIFS.search(b): alertes.append((q, 'clé possible'))
        h = hashlib.sha1(b).hexdigest()
        if len(b) > SEUIL and h in deja and not (n.startswith('simulateur_v') and n.endswith('.html')): renvois.append((q, deja[h], h))
        else:
            copies.append((p, q, h, len(b)))
            if len(b) > SEUIL: deja.setdefault(h, f'{rel}/{q}')
if alertes: sys.exit('Rien n\'est copié.\n' + '\n'.join(f'  {q} : {m}' for q, m in alertes))
for p, q, h, s in copies:
    c = os.path.join(dest, q); os.makedirs(os.path.dirname(c), exist_ok=True); shutil.copyfile(p, c)
if renvois:
    with open(os.path.join(dest, 'fichiers_identiques.csv'), 'w', encoding='utf8', newline='') as f:
        w = csv.writer(f, delimiter=';', lineterminator='\n'); w.writerow(['fichier', 'identique_a', 'sha1']); w.writerows(renvois)
with open(EMPREINTES, 'w', encoding='utf8', newline='') as f:
    w = csv.writer(f, delimiter=';', lineterminator='\n'); w.writerow(['sha1', 'chemin']); w.writerows(deja.items())
page = os.path.join(dest, f'simulateur_{nom}.html')
if o.genre == 'version' and not o.sans_index:
    if os.path.exists(page): shutil.copyfile(page, os.path.join(R, 'index.html'))
    else: print(f'index.html inchangé : simulateur_{nom}.html absent.')
print(f'{rel} : {len(copies)} fichiers copiés, {len(renvois)} renvois, {len(laisses)} laissés de côté', laisses or '')
