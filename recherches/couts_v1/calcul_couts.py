"""Fourchettes de coût par aménagement et par plan. Lit prix_sources.csv. Les quantités sont des hypothèses, à modifier ici."""
import csv, json, os
D = os.path.dirname(os.path.abspath(__file__))
P = {r['id']: (float(r['bas_eur']), float(r['haut_eur'])) for r in csv.DictReader(open(D + '/prix_sources.csv', encoding='utf-8'), delimiter=';')}
b = lambda k: P[k][0]; h = lambda k: P[k][1]
U = {
  # 4 à 8 panneaux, 2 à 6 vélos peints (avec flèche en haut de fourchette)
  'sens_unique': (4*b('panneau_pose_mat') + 2*b('picto_velo'), 8*h('panneau_pose_mat') + 6*(h('picto_velo') + h('fleche_velo'))),
  # 3 potelets et 4 panneaux, ou 5 jardinières et 6 panneaux
  'filtre_fixe': (3*b('potelet_fixe') + 4*b('panneau_pose_mat'), 5*h('jardiniere') + 6*h('panneau_pose_mat')),
  # 1 ou 2 bornes, 4 à 6 panneaux
  'filtre_escamotable': (b('borne_escamotable') + 4*b('panneau_pose_mat'), 2*h('borne_escamotable') + 6*h('panneau_pose_mat')),
  # 1 borne, travaux de sol, 4 à 6 panneaux. Sans raccordement ni lecteur : c'est un minimum
  'filtre_bus': (b('borne_auto_achat') + b('borne_auto_genie_civil') + 4*b('panneau_pose_mat'), h('borne_auto_achat') + h('borne_auto_genie_civil') + 6*h('panneau_pose_mat')),
  'arbre': (b('arbre_rue_paris'), h('arbre_rue')),
}
# quantités basses et hautes : 12 rues = 12 (par rue) à 24 (par tronçon)
PLANS = {
  '12 rues': {'sens_unique': (12, 24)},
  '13 rues': {'sens_unique': (13, 26)},
  '15 filtres': {'filtre_fixe': (13, 13), 'filtre_bus': (2, 2), 'sens_unique': (1, 1)},
  '35 filtres': {'filtre_fixe': (31, 31), 'filtre_bus': (4, 4), 'sens_unique': (3, 3)},
  '19 arbres (en option, plan à 12 rues)': {'arbre': (19, 19)},
}
R = {'unitaires': {k: [round(x) for x in v] for k, v in U.items()},
     'plans': {n: [round(sum(U[k][i]*q[i] for k, q in p.items())) for i in (0, 1)] for n, p in PLANS.items()}}
json.dump(R, open(D + '/resultats.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(R, ensure_ascii=False, indent=1))
