"""Influence de chaque source (v94). usage : v94.py donnees_page.json     Lancé par construire.sh après v93.py. Résultats : influence.sh."""
import json, os, sys
F = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)) + '/'; d = json.load(open(F, encoding='utf8')); q = H + 'influence/bilan.json'
R = {x['id_source']: x for x in d['sim']['sources_registry']}
R['SRC-24']['usage_modele'] = "N'agit plus sur le calcul depuis la v62 : la direction des trajets vient de la fiche SRC-27. Vérifié en v94 : sans cette source, les trajets sont identiques."
if os.path.exists(q):
    d['influence'] = I = json.load(open(q, encoding='utf8')); ids = {x['id_source'] for x in d['sim']['sources_registry']}
    assert ids == set(I['roles']), f"calcul/influence_roles.csv à compléter, puis node influence_bilan.js : {ids ^ set(I['roles'])}"
else:
    d.pop('influence', None)
json.dump(d, open(F, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('v94 : influence des sources', 'présente' if 'influence' in d else 'ABSENTE, lancer influence.sh')
