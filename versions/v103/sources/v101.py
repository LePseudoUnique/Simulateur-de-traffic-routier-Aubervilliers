"""CO2 absorbé par les arbres possibles (v101). usage : v101.py donnees_page.json     Lancé par construire.sh après v95.py.
Valeurs et sources : calcul/carbone_arbres.json. Rien n'agit sur le trafic."""
import json, os, sys
F = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)) + '/'; d = json.load(open(F, encoding='utf8')); R = json.load(open(H + '../calcul/carbone_arbres.json', encoding='utf8'))
c, e = R['carbone_m2_an']['central'], R['carbone_m2_an']['erreur_type']; assert 0 < 2 * e < c and R['plantation_kg']['bas'] <= R['plantation_kg']['central'] <= R['plantation_kg']['haut']
d['carbone'] = R; S = d['sim']['sources_registry']; S[:] = [x for x in S if not x['id_source'].startswith('SRC-V101')]
S.append({'id_source': 'SRC-V101', 'statut': 'HYPOTHESE_MODELE', 'statut_label': 'Hypothèse / Modèle', 'domaine': 'CO2 absorbé par les arbres possibles',
  'source_exacte': ' '.join(f"{x['texte']} ({x['titre']}, {x['url']})." for x in R['sources'] + [R['sol']] + R['reperes']),
  'valeurs_injectees': 'Voir calcul/carbone_arbres.json : carbone retenu par m² de houppier, CO2 émis par la plantation, durée, part moyenne du houppier.',
  'usage_modele': "Page « CO2 et accidents ». N'entre ni dans le calcul du trafic, ni dans l'effet du plan sur le CO2.",
  'limite_et_verification': "Taux moyen de villes américaines, aucune mesure à Aubervilliers. Sol et entretien non comptés. Le nombre d'arbres est un maximum à vérifier sur place."})
json.dump(d, open(F, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('v101 :', round(c * R['co2_par_carbone'], 3), 'kg de CO2 par m² de houppier et par an')
