"""Met à jour les textes hérités des versions précédentes : fiches de l'onglet Sources et contrôles automatiques (v82).
usage : textes.py donnees_page.json dossier_calcul
Aucun seuil n'est modifié ici. Les valeurs viennent des données, pas de ce fichier.
Si un texte à corriger a changé dans le script de calcul, le programme s'arrête : il faut relire la correction."""
import csv, json, os, re, sys

F, CA = sys.argv[1:3]
d = json.load(open(F, encoding='utf8'))
sim, P = d['sim'], d['sim']['params']
R = {x['id_source']: x for x in sim['sources_registry']}
nf = lambda x: f'{x:,.0f}'.replace(',', ' ')
pc = lambda x: f'{100 * x:.0f} %'
dec = lambda x: f'{x:.1f}'.replace('.', ',').replace(',0', '')


def change(i, champ, avant, apres):
    t = R[i][champ]
    if apres in t and avant not in t:
        return
    assert avant in t, f'{i} / {champ} : texte à corriger introuvable, à relire : « {avant[:70]} »'
    R[i][champ] = t.replace(avant, apres)


# ---------- fiches de sources ----------
part = P['insee_local_split']
R['SRC-03']['usage_modele'] = (
    "Repère sur les navettes domicile-travail et sur la part de la voiture. "
    f"La répartition des trajets locaux ({pc(part[0])} sortants, {pc(part[1])} entrants, {pc(part[2])} internes) vient des trajets tous motifs, fiche SRC-27.")
change('SRC-05', 'usage_modele', "l'onglet Accidents", "l'ajout « Accidents » de la carte")
change('SRC-09', 'usage_modele', 'Pénalité de feu (12 s).', "Emplacement des feux ; l'attente est calculée à part, fiche SRC-F1.")
od = sim['od']
R['SRC-11'].update(
    domaine='Trajets simulés et réglage du trafic de passage',
    source_exacte="Trajets de commune à commune (fiche SRC-27), réglés sur les comptages réels (fiche SRC-18 et comptages de la DRIEAT) et sur les volumes de l'étude Systra.")
change('SRC-11', 'valeurs_injectees', '4 catégories x 200 paires OD (800 relations routées/itération)',
       f"{len(od['transit_pur'])} trajets types de passage, {len(od['echange_sortant'])} sortants, {len(od['echange_entrant'])} entrants et {len(od['interne'])} dans la ville")
change('SRC-13', 'limite_et_verification', "Comparable en un clic sur la carte HTML via le menu déroulant 'Équilibre élastique (Wardrop)' (Symétrique / Transit seul / Sans verrou).",
       "Les trois réglages possibles se comparent dans l'onglet « Réglages et contrôles », partie « Réglage avancé ».")
change('SRC-16', 'limite_et_verification', "Double exécution Python (SciPy) et JavaScript (navigateur) avec affichage automatique de l'écart relatif maximal (%) en direct sur la carte.",
       "Seuils choisis pour cette étude. Le calcul Python et celui de la page sont comparés à la fabrication, plus en direct sur la carte.")
R['SRC-21']['limite_et_verification'] = "Le coefficient qui passe des navettes à tous les motifs est fixé pour retrouver les trajets de la fiche SRC-27. Le contrôle V01 compare ce trafic local à une estimation plus ancienne. Le contrôle V03 porte sur les rues gardées à part du réglage."
change('SRC-Q1', 'source_exacte', 'Liens dans methode_et_sources.md.', 'Guides : https://www.livingstreets.org.uk/media/smynmwyj/lcc021-low-traffic-neighbourhoods-detail-v9.pdf et https://transports.public.lu/dam-assets/planifier/outils/apaisement/fr/a12.pdf')
R.pop('SRC-R1', None)   # temps en transports : retirés de la page en v77
change('SRC-24', 'usage_modele', '(27,6 u.)', f"({dec(P['local_ref_equiv_units'])} unités)")
# noms des contrôles cités dans les fiches : anciens numéros C.., devenus I.. ou V..
NOMS = {'C02': 'I02', 'C05': 'I05', 'C06': 'V01', 'C08': 'I08', 'C11': 'I10', 'C13': 'I12', 'C14': 'I13', 'C15': 'I13'}
for x in R.values():
    for k, t in x.items():
        if k == 'id_source' or not isinstance(t, str):
            continue
        t = re.sub(r'\bC(02|05|06|08|11|13|14|15)\b', lambda m: NOMS[m.group(0)], t)
        t = re.sub(r'\b(\d{1,2}) (\d) %', r'\1,\2 %', t)   # virgules perdues dans les fiches SRC-01 à SRC-03
        x[k] = re.sub(r'(?<=\S)  (?=\S)', ', ', t)
    x['domaine'] = re.sub(r'^v\d+ : ', '', x['domaine'])
    x['domaine'] = x['domaine'][0].upper() + x['domaine'][1:]
if '(5 76 km²)' in R['SRC-01']['valeurs_injectees']:
    change('SRC-01', 'valeurs_injectees', '15341.1 hab./km² (5 76 km²)', '15 341 hab./km² (5,76 km²)')
# commerces : plus aucun effet sur les ventes depuis la v73. Le poids par chiffre d'affaires n'est donc plus lu.
CH = {k: float(v) for k, v in re.findall(r'(\w+): ([\d.]+)', re.search(r'const CH = \{(.*?)\}', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'page/commerces.js'), encoding='utf8').read()).group(1))}
R.pop('SRC-C2', None)
R['SRC-C3'].update(
    domaine='Commerces : rue plus calme ou plus chargée',
    source_exacte="Trafic simulé par le modèle, avant et après. Les études sur les ventes sont citées dans l'onglet Commerces, mais aucune valeur n'en est tirée.",
    valeurs_injectees=f"Une rue est classée à partir de {pc(CH['mini'])} d'écart, au-dessus de {nf(CH['seuil'])} voitures par heure, si {nf(CH['accord'] * 5)} tirages sur 5 vont dans le même sens.",
    usage_modele="Nombre de commerces dont la rue devient plus calme ou plus chargée. Aucun effet sur les ventes n'est chiffré depuis la version 73.",
    limite_et_verification="Les seuils sont des choix, sans source. L'effet sur les ventes n'est pas connu : les études faites ailleurs se contredisent.")
sim['sources_registry'] = REG = list(R.values())

# ---------- contrôles automatiques ----------
A = sim['audit']
K = {c['id'].split('_')[0]: c for c in A['checks'] if c['id'] not in ('I61_TRAVERSEES', 'I61_BUS')}
champs = ('id_source', 'statut', 'domaine', 'source_exacte', 'valeurs_injectees', 'usage_modele', 'limite_et_verification')
vides = [x.get('id_source', '?') for x in REG if not all(str(x.get(k, '')).strip() for k in champs)]
ids = [x['id_source'] for x in REG]
n = {s: sum(x['statut'] == s for x in REG) for s in ('OFFICIEL_OBSERVE', 'SCRAPE_GEOSPATIAL', 'HYPOTHESE_MODELE')}
K['I11'].update(
    label=f'Chaque source est documentée ({len(REG)} fiches)',
    ok=len(REG) >= 26 and not vides and len(set(ids)) == len(ids),   # même minimum qu'avant (26), plus l'unicité
    detail=f"{len(REG)} fiches complètes dans l'onglet Sources : {n['OFFICIEL_OBSERVE']} de données officielles, {n['SCRAPE_GEOSPATIAL']} d'OpenStreetMap et d'API, {n['HYPOTHESE_MODELE']} d'hypothèses du modèle." if not vides else 'Fiches incomplètes : ' + ', '.join(vides))
# V05 : mêmes jeux d'hypothèses que l'onglet Comparer. Même règle qu'avant : au moins 9 jeux, et 70 % de tenue pour un plan de filtres.
q = sim.get('sensitivity')
# solidité des autres variantes de sens uniques (v82) : plan2/sensibilite_<variante>.json, sortie de sensibilite.js où la colonne 1 est la variante.
# Prise seulement si les autres plans y ont exactement les mêmes résultats : même modèle, mêmes jeux. Sinon la page dit « Solidité non testée ».
for v in d['variantes']['liste'] if q else []:
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'plan2', f"sensibilite_{v['id']}.json")
    if v['id'] == '1' or not os.path.exists(p):
        continue
    z = json.load(open(p, encoding='utf8'))
    pareil = len(z['jeux']) == len(q['jeux']) and all(
        a['nom'] == b['nom'] and a['base'] == b['base'] and all(a['r'][c] == b['r'][c] for c in '2345') for a, b in zip(z['jeux'], q['jeux']))
    if not pareil:
        print(f"solidité de la variante {v['id']} : calcul périmé, non repris. À relancer avec sensibilite.js")
        continue
    q['by_sc'][v['id']] = z['by_sc']['1']
    for a, b in zip(z['jeux'], q['jeux']):
        b['r'][v['id']] = a['r']['1']
if q:
    b = q['by_sc']
    pl = d['plan']['filtres']
    nom = {'1': next(v for v in d['variantes']['liste'] if v['id'] == '1')['court'], '1b': '12 rues et boucle Karman', '1c': '13 sens uniques',
           '2': f'{len(pl)} filtres', '3': f'{len(pl)} filtres et 20 km/h',
           '4': f"{sum(1 for f in pl if f['e'])} filtres", '5': f"{sum(1 for f in pl if f['e'])} filtres et 20 km/h"}
    K['V05'].update(
        ok=q['n_configs'] >= 9 and max(b[c]['glob_pct'] for c in ('2', '3')) >= 70,
        detail=f"Sur {q['n_configs']} jeux d'hypothèses, les trois objectifs sont atteints ensemble dans : "
        + ', '.join(f"{dec(b[c]['glob_pct'])} % des cas ({nom[c]})" for c in b) + '. Seuil : 70 %. Détail dans l\'onglet Comparer.')
POURQUOI = {
    'V01': "Deux estimations ne concordent pas. Le modèle part des trajets quotidiens tirés de l'Insee et de l'enquête régionale (fiche SRC-27). La fenêtre de 3 600 à 6 200 vient d'un calcul plus ancien : les navettes domicile-travail, multipliées par un coefficient de 1,2 à 1,65 dont la source n'est pas connue. On ne sait pas laquelle est la plus juste. Le modèle compte peut-être trop de trafic local, et donc pas assez de transit. Le seuil n'a pas été élargi.",
    'V03': "Dans les rues que le modèle n'a pas vues pendant son réglage, il se trompe encore trop. C'est une vraie limite : le chiffre d'une rue précise est un ordre de grandeur.",
    'V04': "Aucun comptage réel n'est disponible aux entrées de la ville. Le contrôle échoue par manque de données. Des comptages de la Ville ou du Département permettraient de le refaire.",
    'V05': "Les plans de filtres réduisent le transit, mais allongent trop les trajets en voiture des habitants au regard de l'objectif fixé. Cet allongement est en partie recherché, mais l'objectif n'a pas été assoupli : l'échec reste affiché.",
    'V06': "Au moins un point utilisé pour le réglage reste très loin du modèle. Les points concernés sont dans l'onglet Comptages, avec leur note.",
}
for k, t in POURQUOI.items():
    K[k].pop('pourquoi', None)
    if not K[k]['ok']:
        K[k]['pourquoi'] = t
f = lambda fam: [c for c in A['checks'] if c['family'] == fam]
A.update(n_ok=sum(c['ok'] for c in A['checks']), n_total=len(A['checks']),
         n_int_ok=sum(c['ok'] for c in f('INTEGRITE')), n_int_tot=len(f('INTEGRITE')),
         n_emp_ok=sum(c['ok'] for c in f('VALIDATION')), n_emp_tot=len(f('VALIDATION')))
json.dump(d, open(F, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))

# mêmes textes dans les fichiers du dossier calcul
with open(os.path.join(CA, 'registre_sources_transparence.csv'), 'w', encoding='utf-8-sig', newline='') as g:
    w = csv.DictWriter(g, ('id_source', 'statut', 'statut_label', *champs[2:]), delimiter=';', extrasaction='ignore', lineterminator='\n')
    w.writeheader()
    w.writerows(REG)
with open(os.path.join(CA, 'audit_qualite_donnees.txt'), 'w', encoding='utf8') as g:
    g.write(f"Contrôles automatiques, version {d['versions'][0]['v']}. Fichier écrit par sources/textes.py, comme l'onglet « Réglages et contrôles ».\n")
    for fam, t, a, b in (('INTEGRITE', 'Le calcul est-il cohérent ?', 'n_int_ok', 'n_int_tot'), ('VALIDATION', 'Le modèle colle-t-il au terrain ?', 'n_emp_ok', 'n_emp_tot')):
        g.write(f'\n{t} {A[a]} sur {A[b]}\n')
        for c in f(fam):
            g.write(f"[{'Réussi' if c['ok'] else 'Échoué'}] {c['id']} : {c['label']}\n    {c['detail']}\n" + (f"    {c['pourquoi']}\n" if c.get('pourquoi') else ''))
print(f"textes : {len(REG)} sources, contrôles {A['n_int_ok']}/{A['n_int_tot']} et {A['n_emp_ok']}/{A['n_emp_tot']}")
