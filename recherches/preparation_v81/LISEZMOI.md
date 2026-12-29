# Préparation de la v81 : CO2 et accidents potentiellement évités

Écrit et testé sur la v79. **Aucun résultat n'est gardé ici** : tout sera recalculé avec la v80.

1. Copier la v80 dans un nouveau dossier v81 (ne jamais modifier la v80).
2. Copier `nouveaux/` par-dessus, puis `patch -p1 < modifications.patch`.
   Puis `python3 corriger_retrait.py <v81>/sources/moteur.js <v81>/calcul/<script de calcul>.py` : supprime le retrait d'office d'environ 1 % des trajets. À écrire dans `versions.json` (champ correction) et le LISEZMOI, avec l'avant et l'après de la v80 à la v81 : rue des Cités fermée, sans aménagement.
3. Mettre à jour `versions.json`, le numéro attendu dans `donnees.py` et le LISEZMOI.
4. Lancer les étapes de « Refaire le calcul » dans `nouveaux/methode_co2_accidents.md`.

Paquet Python nécessaire : `shapely`.

À écrire dans les limites du LISEZMOI de la v81, sauf si la v80 l'a corrigé : la rue du Landy, entre la rue du Port et la rue Heurtault, est à sens unique vers l'est dans le réseau. D'après un autre fil du projet, OpenStreetMap l'a remise à double sens le 25 décembre 2026 (https://www.openstreetmap.org/way/23652155, à vérifier). La correction viendra avec le recalage.
