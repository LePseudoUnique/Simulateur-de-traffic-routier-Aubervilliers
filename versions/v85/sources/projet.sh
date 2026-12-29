# Calcule seulement les cas du projet République (cas.js : r, r1) dans chaque ville de départ, sur 5 tirages, et les ajoute aux résultats publiés (environ 40 min sur 4 cœurs). Les autres cas ne changent pas.
# À lancer après avoir changé la liste PROJET de cas.js, puis construire.sh. Après un changement de rue, de plan ou de trafic, situations.sh refait tout. usage : bash projet.sh
set -e; cd "$(dirname "$0")"; export PROJET=1
node situations.js donnees_etats.json moteur.js ../tirages quartiers_par_troncon.json carreaux_200m_aubervilliers_93001.csv base/commerces_aubervilliers.json plan2/rend.json plan2/situations.json 50
node tirages_rues.js donnees_etats.json moteur.js ../tirages plan2/rend.json rues_tirages.json
node heures_tirages.js donnees_page.json moteur.js ../tirages quartiers_par_troncon.json ../calcul/profil_journee.csv heures_tirages.json
node climat_tirages.js plans donnees_page.json moteur.js ../tirages climat_tirages.json ../calcul/parametres_co2_accidents.json risque_par_troncon.json ../calcul/profil_journee.csv
