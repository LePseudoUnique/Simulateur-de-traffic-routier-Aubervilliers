# Vérification avec la carte du Département (prête, sans numéro de version)

Appliquer sur une copie de la dernière version : `python3 patch_comptages.py <dossier> <numéro>`, ajouter l'entrée dans `sources/versions.json` et le numéro attendu dans `sources/donnees.py`, puis `bash sources/construire.sh <sortie.html>`.

- `verification_departement.csv` : un chiffre par portion de rue, une ligne par sens du modèle. À compléter ou corriger à la main.
- `verification.js` : compare au modèle, sans toucher au réglage. `verif_page.js` : bloc dans « Comptages ».
- Essai sur la v103 : 7 portions sur 18 bien reproduites, page construite sans erreur, aperçu vérifié sur ordinateur et téléphone. Suite complète de tests pas encore lancée.
- Rang prévu : après v104 (bandeau), v105 (travaux), v106 (coûts), v107 (écoles), v108 (bruit), ou plus tôt si elles ne sont pas prêtes.
