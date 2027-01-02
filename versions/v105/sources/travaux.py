"""Chantiers datés (v105). usage : travaux.py donnees_page.json calcul/travaux.csv     Lancé par construire.sh après etat et sources, avant v94.py.
Une ligne = un tronçon. Les lignes qui ont le même id forment un seul chantier. Mode d'emploi : methode_travaux_dates.md."""
DEPUIS = '2026-10'   # premier mois proposé : les arrêtés de la Ville ont été relus à partir de là
import calendar, csv, datetime, json, re, sys
F = sys.argv[1]; d = json.load(open(F, encoding='utf8')); C = d['cat']
T = {}
for i, c in enumerate(C):
    a, b = c['id'].split('_')[:2]; T.setdefault(frozenset((a, b)), []).append((c['id'], a, c['nom']))
def borne(x, fin):
    assert re.fullmatch(r'\d{4}-\d\d(-\d\d)?', x), f'date attendue (AAAA-MM-JJ ou AAAA-MM) : {x}'
    p = [int(v) for v in x.split('-')]
    return datetime.date(p[0], p[1], p[2] if len(p) > 2 else calendar.monthrange(p[0], p[1])[1] if fin else 1)
O = {}
for r in csv.DictReader(open(sys.argv[2], encoding='utf-8-sig'), delimiter=';'):
    a, b, act, id_ = r['noeud_a'], r['noeud_b'], r['action'], r['id']
    assert re.fullmatch(r'[a-z0-9-]+', id_) and id_[0] != 'n' and not id_.startswith('l15-'), f'id refusé : {id_}'
    t = [x for x in T.get(frozenset((a, b)), []) if x[2] == r['rue']]; assert len(t) == 1, f"tronçon introuvable : {r['rue']} {a} {b}"
    assert act in ('ferme', 'sens_a_b', 'sens_b_a'), 'action inconnue : ' + act
    assert borne(r['du'], 0) <= borne(r['au'], 1), 'fin avant le début : ' + id_
    h = [float(v) for v in r['heures'].replace(',', '.').split('-')] if r['heures'] else None; assert not h or len(h) == 2 and 0 <= h[0] < h[1] <= 24, 'heures : 8-17.5'
    assert r['source'].startswith('https://'), 'source manquante : ' + id_
    s = 'ferme' if act == 'ferme' else 'ab' if (act == 'sens_a_b') == (t[0][1] == a) else 'ba'
    x = dict(id=id_, rue=r['rue'], a=s, du=r['du'], au=r['au'], h=h, quoi=r['chantier'], source=r['source'], note=r['remarque'])
    y = O.setdefault(id_, dict(x, seg=[])); assert all(y[k] == x[k] for k in ('rue', 'du', 'au', 'h', 'source')), 'lignes différentes pour ' + id_
    y['seg'].append([t[0][0], s])
d['travauxDepuis'] = DEPUIS; d['travaux'] = list(O.values()); S = d['sim']['sources_registry']; S[:] = [x for x in S if not x['id_source'].startswith('SRC-V105')]
S.append({'id_source': 'SRC-V105', 'statut': 'OFFICIEL_OBSERVE', 'statut_label': 'Officiel observé', 'domaine': 'Dates des travaux dans les rues',
  'source_exacte': "Ville d'Aubervilliers, page « Tout savoir sur les travaux près de chez vous » (https://www.aubervilliers.fr/Tout-savoir-sur-les-travaux-pres-de-chez-vous) et arrêtés municipaux de juillet à décembre 2026 (https://www.aubervilliers.fr/Arretes-2026-4eme-trimestre-octobre-decembre), lus le 1er janvier 2027. " + ' '.join(f"{x['rue']} : {x['source']}." for x in O.values()),
  'valeurs_injectees': 'Rue, tronçon, sens ou fermeture, dates et horaires de chaque chantier : calcul/travaux.csv.',
  'usage_modele': "Ville « à un mois précis » seulement. N'entre dans aucun résultat publié sur plusieurs tirages.",
  'limite_et_verification': "Les dates sont des prévisions : un chantier peut finir plus tôt ou plus tard. Elles se changent dans la page. Les travaux courts ou sans effet sur la circulation ne sont pas repris."})
json.dump(d, open(F, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('travaux datés :', ', '.join(O))
