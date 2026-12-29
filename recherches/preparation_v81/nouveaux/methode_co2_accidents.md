# CO2 et accidents potentiellement évités (v81)

Deux estimations ajoutées aux résultats. Elles ne changent rien au calcul du trafic. Tous les paramètres et leurs sources sont dans `calcul/parametres_co2_accidents.json`.

## Ce qui est annoncé en première page

Un gain n'apparaît en première page que si les deux conditions sont remplies :

1. il est **net** : même règle que les autres chiffres (4 tirages sur 5 dans le même sens, au moins 1 %, écart au moins égal à la marge) ;
2. il reste une baisse **sans les trajets supposés passer au vélo**, qui sont une hypothèse du modèle.

Sinon, le détail donne le chiffre et dit pourquoi il n'est pas annoncé. Une hausse nette est signalée dans les contreparties.

Pour le CO2, le pourcentage est calculé par rapport aux émissions des voitures dans la ville.

## CO2

Pour chaque rue : voitures x longueur x émission par km à la vitesse moyenne de la rue, attente aux carrefours comprise. Le total porte sur **tout le réseau calculé, y compris hors de la ville** : un détour compte.

| Élément | Source |
|---|---|
| Consommation selon la vitesse, essence, gazole, électrique | Ministère des Transports, « Valeurs recommandées pour le calcul socio-économique », 3 mai 2019, page 5 (courbes COPERT) |
| Parc qui roule en 2024 | SDES, repris par le CCFA |
| Hybrides : un tiers de moins que l'essence, moitié moins si rechargeable | SDES, Datalab essentiel n° 312, 2023 |
| Baisse des consommations de 2015 à 2024 | Consommations moyennes du SDES. La valeur de 2015 est interpolée : hypothèse |
| CO2e par litre et par kWh, production comprise | ADEME, Base Carbone, éléments 13988, 25775 et 43642 |

Trois calculs par plan : l'effet total ; sans les trajets supposés passer au vélo ; sans aucun trajet supposé supprimé ou reporté. La part du vélo est la différence entre les deux premiers.

**Limites.** Toutes les voitures sont comptées comme des voitures particulières. Démarrages à froid non comptés. Sous 10 km/h, la consommation est celle de 10 km/h, limite basse des courbes du Cerema. L'incertitude de l'ADEME sur les facteurs par litre (10 %) n'est pas dans la marge.

## Accidents

1. Les accidents corporels de 2018 à 2025 (ONISR) sont placés sur la rue la plus proche, à 40 m au plus.
2. Le nombre attendu dans chaque rue combine ses accidents passés et ceux des rues du même type (méthode bayésienne empirique). Une rue sans accident connu n'a donc pas un risque nul.
3. Le risque suit le trafic avec un exposant : risque = constante x trafic^b.

| Exposant b | Origine |
|---|---|
| 0,80 (haut) | Høye et Hesjevoll 2020, routes à deux voies, accidents corporels : 0,795 (0,741 à 0,850) |
| 0,50 (central) | Elvik et Bjørnskau 2017, trafic motorisé dans les accidents de piétons et de cyclistes : 0,50 (0,38 à 0,62) |
| 0,25 (bas) | Données d'Aubervilliers à type de rue égal : environ 0,26 |

**Le lien se retrouve dans les données de la ville** : toutes rues confondues, l'exposant y vaut environ 0,5. C'est ce qui permet de donner une estimation.

La marge additionne l'écart entre tirages, l'écart entre exposants et le petit nombre d'accidents par rue. Un effet n'est net que s'il va dans le même sens pour les trois exposants.

**Limites.** Seul l'effet du trafic est compté : ni la baisse de la vitesse, ni les trajets à vélo en plus, ni les travaux sur la rue. Les accidents sont ceux constatés par la police. Le trafic de référence est celui du modèle, situation d'avant chantier. À Londres, les quartiers à trafic limité ont eu 35 % de blessés en moins (29 à 40 %) sans hausse nette autour (https://researchonline.lshtm.ac.uk/id/eprint/4676732) : ce résultat comprend d'autres effets que le trafic et ne se transpose pas directement.

## Rue modifiée par l'utilisateur

Un seul tirage, à l'heure affichée. La marge est la médiane de celles des plans publiés.

Jusqu'à la v80, le modèle retirait d'office 1,2 % des trajets en voiture par rue modifiée (3,5 % au plus), sans source et quelle que soit la rue. **Ce retrait est supprimé dans la v81.** Le modèle peut encore retirer des trajets quand la durée augmente. Le calcul est donc refait sans aucun trajet supprimé ou reporté, et un gain n'est annoncé que s'il reste une baisse dans ce second calcul.

## Refaire le calcul

Après tout changement du trafic, d'un plan ou du profil de la journée, dans `sources/` :

1. `node climat_tirages.js ref donnees_page.json moteur.js ../tirages trafic_avant_chantier.json`
2. `python3 risque.py donnees_page.json quartiers_par_troncon.json ../calcul/accidents_aubervilliers.csv trafic_avant_chantier.json ../calcul/parametres_co2_accidents.json risque_par_troncon.json`
3. `node climat_tirages.js plans donnees_page.json moteur.js ../tirages climat_tirages.json ../calcul/parametres_co2_accidents.json risque_par_troncon.json ../calcul/profil_journee.csv` (environ 1 h 30)
4. `bash construire.sh sortie.html`

Si les résultats ne correspondent plus aux plans, `construire.sh` le signale et la page calcule en direct. Contrôle : `node tests/climat.js page.html`.
