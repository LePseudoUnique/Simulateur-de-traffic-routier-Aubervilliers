"""Écrit origines_par_commune.csv (racine de la version) à partir des origines déjà calculées pour la page.
Usage, après sources/refaire_donnees.sh : python3 preparation/origines_par_commune.py sources/base/donnees_v62.json origines_par_commune.csv"""
import csv, json, sys
d = json.load(open(sys.argv[1])); com = d['sim']['communes']
with open(sys.argv[2], 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f, delimiter=';', lineterminator='\n')
    w.writerow('code_insee commune groupe trajets_jour_avec_aubervilliers part_des_trajets_de_passage_pct ecart_type_points fiabilite'.split())
    for o in d['sim']['origines']['communes']:
        c = com[o['c']]
        w.writerow([c['code'], c['nom'], c.get('groupe', c.get('g', '')), o['entrant'] + o['sortant'], o['part_transit'], o['part_transit_et'], {'mid': 'orange', 'ko': 'rouge'}[o['fiab']]])
