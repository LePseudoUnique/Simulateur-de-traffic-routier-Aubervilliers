"""Bus animés (v97) : ajoute les tracés, arrêts et horaires publiés des lignes de la ville. usage : v97.py donnees_page.json     Lancé par construire.sh. Données : bus/horaires_bus.py."""
import json, os, sys
F = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)) + '/'; d = json.load(open(F, encoding='utf8'))
d['busAnimes'] = B = json.load(open(H + 'bus/bus_animes.json', encoding='utf8'))
S = d['sim']['sources_registry']; S[:] = [x for x in S if not x['id_source'].startswith('SRC-V97')]
n = sum(len(p['h']) for p in B['trajets'])
S.append({'id_source': 'SRC-V97A', 'statut': 'OFFICIEL_OBSERVE', 'statut_label': 'Officiel observé', 'domaine': 'Bus en direct : tracés, arrêts et horaires', 'source_exacte': "Île-de-France Mobilités, horaires publiés (GTFS), fichier téléchargé le 31/12/2026 : https://eu.ftp.opendatasoft.com/stif/GTFS/IDFM-gtfs.zip. Contient des informations de « Réseaux urbains et interurbains d'Île-de-France Mobilités », Licence Mobilités : https://transport.data.gouv.fr/datasets/reseau-urbain-et-interurbain-dile-de-france-mobilites. Heures annoncées en direct : https://prim.iledefrance-mobilites.fr", 'valeurs_injectees': f"{len(B['lignes'])} lignes, {len(B['arrets'])} arrêts dans la ville et juste autour, {len(B['traces'])} tracés, {n} courses différentes. Programme : sources/bus/horaires_bus.py.", 'usage_modele': "Carte « Bus en direct ». N'entre pas dans le calcul du trafic.", 'limite_et_verification': "Pas de position GPS : entre deux arrêts, la place du bus est estimée. Vérifié : dans la ville, tous les tracés suivent des rues du simulateur, à moins de 25 m. Méthode : methode_bus_animes.md."})
json.dump(d, open(F, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('v97 :', len(B['lignes']), 'lignes de bus,', n, 'passages')
