"""Écoles, collèges et lycées (v108). usage : ecoles.py donnees_page.json     Lancé par construire.sh après v101.py.
Lit calcul/ecoles.csv (une ligne par établissement, modifiable à la main). Rien n'agit sur le trafic. Refaire le tableau : ecoles_annuaire.py."""
import csv, json, os, sys
F = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)) + '/'; d = json.load(open(F, encoding='utf8')); L = []; dates = []
URL = 'https://data.education.gouv.fr/explore/dataset/fr-en-annuaire-education/'
for r in csv.DictReader(open(H + '../calcul/ecoles.csv', encoding='utf-8-sig')):
    if r['actif'].strip() != '1': continue
    la, lo = float(r['lat']), float(r['lon']); assert 48.89 < la < 48.94 and 2.35 < lo < 2.42, f"position hors d'Aubervilliers : {r['nom']}"
    # « sur » : position au numéro, et écart de 60 m au plus avec la Base Adresse Nationale (au-delà, la colonne controle donne l'adresse trouvée)
    L.append({'nom': r['nom'], 'niv': r['niveau'], 'sect': r['secteur'], 'adr': r['adresse'], 'la': la, 'lo': lo, 'entree': r['rue_entree'].strip(), 'sur': int(r['precision'] == 'numéro' and ' : ' not in r['controle'])}); dates.append(r['date_source'])
assert L and len({x['nom'] for x in L}) == len(L), 'calcul/ecoles.csv : vide ou nom en double'
d['ecoles'] = {'source': URL, 'date': max(dates), 'liste': L}; S = d['sim']['sources_registry']; S[:] = [x for x in S if x['id_source'] != 'SRC-V108']
S.append({'id_source': 'SRC-V108', 'statut': 'OFFICIEL_OBSERVE', 'statut_label': 'Officiel observé', 'domaine': 'Écoles, collèges et lycées',
  'source_exacte': f"Ministère de l'Éducation nationale, Annuaire de l'éducation, lignes mises à jour le {'/'.join(reversed(max(dates).split('-')))}, Licence Ouverte 2.0 : {URL}",
  'valeurs_injectees': f"{len(L)} établissements ouverts : nom, niveau, adresse, position. Aucun téléphone, aucun courriel.",
  'usage_modele': "Calque « Écoles », fiche par école et page « Écoles » des détails. N'entre pas dans le calcul du trafic.",
  'limite_et_verification': f"L'adresse n'est pas toujours l'entrée des élèves. Position à vérifier pour {sum(not x['sur'] for x in L)} établissements. Crèches absentes. Tableau : calcul/ecoles.csv."})
json.dump(d, open(F, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('écoles :', len(L))
