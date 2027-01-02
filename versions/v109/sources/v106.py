"""Coût des aménagements (v106). usage : v106.py donnees_page.json     Lancé par construire.sh après v101.py.
Prix et sources : calcul/couts_prix.csv. Quantités et textes : calcul/couts_regles.json. Rien n'agit sur le trafic."""
import csv, json, os, sys
F = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)) + '/../calcul/'; d = json.load(open(F, encoding='utf8')); R = json.load(open(H + 'couts_regles.json', encoding='utf8'))
L = list(csv.DictReader(open(H + 'couts_prix.csv', encoding='utf-8-sig'), delimiter=';')); assert len({x['id'] for x in L}) == len(L), 'couts_prix.csv : identifiant en double'
P = {x['id']: {'n': x['element'], 'p': [float(x['bas_eur']), float(x['haut_eur'])], 'u': x['unite'], 't': x['taxes'], 'd': x['date'], 'q': x['nature'], 's': x['source'], 'url': x['url']} for x in L}
for k, x in P.items(): assert 0 < x['p'][0] <= x['p'][1] and x['url'].startswith('https://'), 'couts_prix.csv : ' + k
for k, e in R['elements'].items(): assert set(e['bas']) | set(e['haut']) <= set(P), 'couts_regles.json : prix inconnu dans ' + k
assert {*R['arbre'].values(), *R['reperes'].values()} <= set(P)
d['couts'] = {**R, 'prix': P}; S = d['sim']['sources_registry']; S[:] = [x for x in S if not x['id_source'].startswith('SRC-V106')]
S.append({'id_source': 'SRC-V106', 'statut': 'HYPOTHESE_MODELE', 'statut_label': 'Hypothèse / Modèle', 'domaine': 'Coût des aménagements',
  'source_exacte': ' '.join(f"{x['s']} ({x['url']})." for x in {x['s']: x for x in P.values()}.values()),
  'valeurs_injectees': 'Prix : calcul/couts_prix.csv. Nombre de panneaux, de potelets et de dessins au sol : calcul/couts_regles.json.',
  'usage_modele': "Page « Coût » seulement. N'entre ni dans le calcul du trafic, ni dans le choix des plans.",
  'limite_et_verification': "Les prix sont publics, mais aucun n'est celui payé à Aubervilliers. Les quantités par rue sont des hypothèses. Études, travaux de chaussée, entretien et imprévus non compris."})
json.dump(d, open(F, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('v106 :', len(P), 'prix,', len(R['elements']), 'aménagements')
