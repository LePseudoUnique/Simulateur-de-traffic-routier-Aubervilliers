# Refait les chiffres de l'onglet « Si on changeait » après un changement de données : ordre des 12 rues, repères des niveaux, curseurs « Affiner ». usage : refaire_niveaux.sh
# Environ 20 min sur 4 cœurs. Ensuite, relire niveaux.csv (limites et repères) puis lancer construire.sh.
set -e; cd "$(dirname "$0")"
node ordre_su.js donnees_page.json moteur.js ../tirages ordre_su.json
python3 dose.py donnees_page.json ordre_su.json
node mesure_niveaux.js donnees_page.json moteur.js niveaux_mesures.json
rm -f grille.json.brut
node grille.js donnees_page.json moteur.js ../tirages grille.json sans_su
