"""Place à végétaliser (v95). usage : v95.py donnees_page.json     Lancé par construire.sh après v94.py.
Largeurs : calcul/largeurs_rues.csv, puis vegetal/geometrie.py. Règles : calcul/regles_plantation.json."""
import json, os, sys
F = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)) + '/'; d = json.load(open(F, encoding='utf8')); lit = lambda p: json.load(open(H + p, encoding='utf8'))
G, R = lit('vegetal/geometrie.json'), lit('../calcul/regles_plantation.json'); ix = {c['id']: i for i, c in enumerate(d['cat'])}
perdus = [k for k in G['troncons'] if k not in ix]
if perdus: print('v95 : tronçons absents du réseau, à relire dans largeurs_rues.csv :', perdus)
d['vegetal'] = {'regles': R, 'pas': G['pas'], 'troncons': {str(ix[k]): t for k, t in G['troncons'].items() if k in ix}}
S = d['sim']['sources_registry']; S[:] = [x for x in S if not x['id_source'].startswith('SRC-V95')]
def fiche(i, statut, domaine, source, valeurs, usage, limite):
    S.append({'id_source': i, 'statut': statut, 'statut_label': 'Hypothèse / Modèle' if statut == 'HYPOTHESE_MODELE' else 'Officiel observé', 'domaine': domaine, 'source_exacte': source, 'valeurs_injectees': valeurs, 'usage_modele': usage, 'limite_et_verification': limite})
nb = sum(1 for t in d['vegetal']['troncons'].values() if t['m'])
fiche('SRC-V95A', 'HYPOTHESE_MODELE', 'Végétaliser : largeur des rues', "IGN, BD ORTHO à 20 cm, prise de vue du 27 août 2024, Licence Ouverte (Etalab) : https://geoservices.ign.fr/bdortho. Lecture à l'œil pour ce projet.", f"{nb} tronçons lus : largeur entre bordures ou voitures garées, files de stationnement, bande cyclable. Fichier calcul/largeurs_rues.csv.", "Onglet « Végétaliser ». N'entre pas dans le calcul du trafic.", "À 0,5 m près, 1 m quand la photo est peu lisible. La largeur de l'IGN (BD TOPO) n'est pas utilisée : elle vaut 4 m presque partout. Les rues du Fort d'Aubervilliers étaient en travaux. À mesurer sur place avant toute décision.")
fiche('SRC-V95B', 'HYPOTHESE_MODELE', 'Végétaliser : règles de plantation', ' '.join(f"{x['texte']} ({x['titre']}, {x['url']})." for x in R['arbres_sources'] + R['voie_gardee']['sources']), 'Voir calcul/regles_plantation.json : largeur gardée pour rouler, largeur de bande, distance aux façades, écart entre arbres, houppier.', "Onglet « Végétaliser ». N'entre pas dans le calcul du trafic.", "Réseaux enterrés, entrées de garage, éclairage et livraisons ne sont pas connus : le nombre d'arbres est un maximum d'emplacements à étudier.")
fiche('SRC-V95C', 'OFFICIEL_OBSERVE', 'Végétaliser : façades, limites de propriété, arbres existants', "Bâtiments : IGN, BD TOPO, https://geoservices.ign.fr/bdtopo. Limites : cadastre Etalab, https://cadastre.data.gouv.fr. Arbres : Plaine Commune, fichier du 27 mai 2026 sur data.gouv.fr (Licence Ouverte), et OpenStreetMap (ODbL).", 'Distances relevées tous les 2,5 m le long des tronçons mesurés. Programme : sources/vegetal/geometrie.py.', "Onglet « Végétaliser ». N'entre pas dans le calcul du trafic.", "Balcons et auvents ne sont pas connus. Des arbres peuvent manquer dans les deux fichiers.")
json.dump(d, open(F, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('v95 :', sum(1 for t in d['vegetal']['troncons'].values() if t['m']), 'tronçons mesurés')
