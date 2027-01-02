"""Fiche de source de la vérification avec la carte du Département (v109). usage : v109.py donnees_page.json     Lancé par construire.sh après v106.py.
Ces chiffres ne servent pas au réglage et ne changent pas le trafic : la comparaison est faite par verification.js."""
import json, sys
F = sys.argv[1]; d = json.load(open(F, encoding='utf8')); S = d['sim']['sources_registry']; S[:] = [x for x in S if not x['id_source'].startswith('SRC-V109')]
S.append({'id_source': 'SRC-V109', 'statut': 'OFFICIEL_OBSERVE', 'statut_label': 'Officiel observé', 'domaine': 'Comptages du Département, pour vérifier seulement',
  'source_exacte': 'Département de la Seine-Saint-Denis, Comptage de véhicules sur routes départementales, carte 2024 (https://seinesaintdenis.fr/ecologie-et-amenagement/carte-des-trafics-moyens-journaliers/ ; https://seinesaintdenis.fr/vp/wp-content/uploads/2024/11/tmja2024.pdf), lue à l’écran le 1er janvier 2027.',
  'valeurs_injectees': 'Véhicules par jour de 18 portions de rue, années 2021 à 2023. Fichier calcul/verification_departement.csv.',
  'usage_modele': "Page « Comptages » seulement. N'entre ni dans le réglage, ni dans le calcul du trafic.",
  'limite_et_verification': "Moyenne de tous les jours de l'année, deux sens réunis, d'avant le chantier. Le nom de chaque rue est déduit de la place de l'étiquette sur la carte."})
json.dump(d, open(F, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('v109 : fiche de source ajoutée')
