"""Réaliser un plan en plusieurs phases (v110). usage : phases.py donnees_page.json phases_mesures.json     Lancé par construire.sh.
Mesures faites par phases_calcul.js. Si les 12 rues du plan ont changé, la construction s'arrête : relancer phases_calcul.js."""
import json, sys
d = json.load(open(sys.argv[1], encoding='utf8')); m = json.load(open(sys.argv[2], encoding='utf8'))
su = d['dose']['su']; assert json.loads(m['plan']) == [[r['n'], r['l']] for r in su], 'phases_mesures.json : les rues du plan ont changé, relancer phases_calcul.js'
noms = sorted(r['n'] for r in su)
for p in ('vois', 'tot'):
    for n in ('2', '3', '4'):
        o = m['ordres'][p][n]; assert len(o) == int(n) and sorted(x for l in o for x in l) == noms, (p, n)
        for k in range(1, len(o) + 1): assert '|'.join(sorted(x for l in o[:k] for x in l)) in m['etats'], (p, n, k)
d['phases'] = {k: m[k] for k in ('n', 'ordres', 'etats')}
json.dump(d, open(sys.argv[1], 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('phases :', len(m['etats']), 'états mesurés')
