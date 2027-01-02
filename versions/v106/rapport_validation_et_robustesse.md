# Rapport de validation et de robustesse

Écrit automatiquement par `sources/rapport.py`. Heure de pointe moyenne. Aucun trafic n'a été multiplié pour ressembler aux comptages.

## 1. Le modèle face aux chiffres disponibles

**Données insuffisantes pour une vraie validation.** Il y a 6 comptages réels, sur trois avenues, tous utilisés pour le réglage. Les 78 autres volumes viennent d'un autre modèle, celui de Systra. Tous datent d'avant la fermeture de l'avenue de la République.

| Points | Nombre | Observé, total/h | Simulé, total/h | Écart médian/h | Écart total | Écart médian | GEH médian | GEH sous 5 |
|---|---|---|---|---|---|---|---|---|
| Comptages réels (réglage) | 6 | 2 723 | 2 720 | 22 | -0,1 % | 3 % | 0,9 | 6 sur 6 |
| Systra, utilisés pour le réglage | 30 | 12 020 | 11 123 | 72 | -7,5 % | 18 % | 3,5 | 18 sur 30 |
| Systra, non utilisés | 48 | 20 110 | 17 589 | 135 | -13 % | 32 % | 7,4 | 19 sur 48 |
| Grands axes | 78 | 33 108 | 30 729 | 93 | -7,2 % | 21 % | 4,8 | 41 sur 78 |
| Autres rues | 6 | 1 745 | 703 | 172 | -60 % | 72 % | 14,2 | 2 sur 6 |

Détail par point : `fiabilite_par_comptage.csv`.

### Test « route cachée »

On retire du réglage tous les chiffres d'un axe entier, puis le modèle les devine. 13 points. **Ce test date de la v83 et n'a pas été refait** : il faut relancer tout le réglage en Python, un tirage seulement a été fait.

| Rue | Nature | Observé/h | Deviné/h | Écart | GEH |
|---|---|---|---|---|---|
| Avenue de la République, vers sud-est | compté | 494 | 317 | -36 % | 8,8 |
| Avenue de la République, vers nord-ouest | compté | 340 | 207 | -39 % | 8,0 |
| Avenue Jean Jaurès, vers sud-ouest | compté | 629 | 651 | +3,5 % | 0,9 |
| Avenue Jean Jaurès, vers nord-est | compté | 718 | 479 | -33 % | 9,8 |
| Avenue de la Division Leclerc, vers sud-est | compté | 272 | 260 | -4,4 % | 0,7 |
| Avenue de la Division Leclerc, vers nord-ouest | compté | 270 | 456 | +69 % | 9,8 |
| Rue Danielle Casanova, vers nord-ouest | étude | 230 | 337 | +47 % | 6,4 |
| Rue Danielle Casanova, vers ouest | étude | 415 | 410 | -1,2 % | 0,3 |
| Rue Danielle Casanova, vers est | étude | 325 | 280 | -14 % | 2,6 |
| Rue de Crèvecœur, vers ouest | étude | 495 | 512 | +3,4 % | 0,8 |
| Rue de Crèvecœur, vers est | étude | 230 | 16 | -93 % | 19,3 |
| Rue de Saint-Denis, vers sud | étude | 555 | 485 | -13 % | 3,1 |
| Rue de Saint-Denis, vers nord | étude | 355 | 476 | +34 % | 5,9 |

Écart médian : 33 %.

### Quels indicateurs utiliser

- **GEH** : il vaut pour des volumes par heure. Il ne doit pas être calculé sur des volumes par jour, sinon il paraît trop mauvais. Les comptages par jour sont ramenés à l'heure avec 7 % de la journée, d'après deux avenues d'Aubervilliers.
- **Écart en pourcentage** : utile sur les grands axes, trompeur dans une rue presque vide.
- **Écart en voitures** : à lire en premier dans les petites rues.

## 2. Part de transit : ce que disent les comptages

La part de transit n'est pas mesurée. Quatre valeurs ont été essayées, puis le transit réglé à nouveau. Moyenne de 5 tirages.

| Transit, part des voitures | Trajets locaux/h | Comptages réels, volume | GEH sous 5 | Points du réglage, volume | GEH sous 5 | Autres points, volume | GEH sous 5 | Entrées / sorties de la ville par heure |
|---|---|---|---|---|---|---|---|---|
| 21 % (publié) | 6 888 | × 1,00 | 5,8 sur 6 | × 0,94 | 23,2 sur 36 | × 0,87 | 17,4 sur 48 | 6 912 / 6 154 |
| 30 % | 6 888 | × 1,09 | 5,2 sur 6 | × 1,04 | 22,2 sur 36 | × 0,96 | 15,6 sur 48 | 8 089 / 7 235 |
| 50 % | 6 888 | × 1,75 | 0,2 sur 6 | × 1,48 | 10,4 sur 36 | × 1,41 | 6,2 sur 48 | 13 173 / 11 965 |
| 70 % | 6 888 | × 2,97 | 0,4 sur 6 | × 2,43 | 1,6 sur 36 | × 2,45 | 8,6 sur 48 | 24 511 / 23 429 |
| 30 % | 6 125 | × 1,01 | 6,0 sur 6 | × 0,95 | 24,6 sur 36 | × 0,90 | 17,6 sur 48 | 7 268 / 6 451 |
| 50 % | 4 375 | × 1,15 | 4,8 sur 6 | × 1,04 | 19,6 sur 36 | × 1,01 | 15,4 sur 48 | 8 324 / 7 461 |
| 70 % | 2 625 | × 1,33 | 2,2 sur 6 | × 1,12 | 14,2 sur 36 | × 1,12 | 11,0 sur 48 | 9 474 / 8 504 |

- Les trajets locaux ne bougent pas dans les lignes à 6 888 trajets : même nombre, mêmes départs, mêmes arrivées.
- Dans les autres lignes, ils sont réduits pour garder le même total de voitures.
- Avec les trajets locaux tirés du recensement, 50 % de transit donnerait 1,5 fois trop de voitures, et 70 % 2,4 fois. Ces parts ne sont possibles que si les trajets locaux sont bien plus rares que prévu. 30 % reste possible. Les comptages ne suffisent pas pour trancher entre 20 et 30 %.

### Effet des plans selon la part de transit

Transit dans les rues de quartier, puis communes voisines (kilomètres hors autoroutes).

| Hypothèse | 12 sens uniques | 15 filtres | 15 filtres + 20 km/h | 35 filtres | 35 filtres + 20 km/h | Projet République seul |
|---|---|---|---|---|---|---|
| Réglage publié | -20 % ± 6, voisines -0,6 % | -6,9 % ± 8, voisines -0,9 % | -14 % ± 10, voisines -0,7 % | -43 % ± 6, voisines -1,0 % | -47 % ± 4, voisines -0,9 % | -6,8 % ± 6, voisines -1,7 % |
| 30 % de transit, trajets locaux inchangés | -19 % ± 3, voisines -0,4 % | -5,7 % ± 4, voisines -0,6 % | -12 % ± 3, voisines -0,5 % | -32 % ± 6, voisines -0,7 % | -37 % ± 5, voisines -0,6 % | -8,9 % ± 3, voisines -1,1 % |
| 50 % de transit, trajets locaux inchangés | -6,3 % ± 2, voisines 0,0 % | -4,0 % ± 1, voisines 0,0 % | -9,4 % ± 2, voisines 0,0 % | -38 % ± 8, voisines -0,5 % | -41 % ± 8, voisines -0,4 % | -7,4 % ± 4, voisines -0,1 % |
| 70 % de transit, trajets locaux inchangés | +0,1 % ± 1, voisines 0,0 % | -14 % ± 2, voisines +0,7 % | -17 % ± 1, voisines +0,7 % | -40 % ± 3, voisines -1,5 % | -42 % ± 2, voisines -1,4 % | -8,4 % ± 2, voisines -0,7 % |
| 30 % de transit, total des voitures inchangé | -20 % ± 3, voisines -0,4 % | -4,8 % ± 4, voisines -0,7 % | -12 % ± 4, voisines -0,4 % | -30 % ± 3, voisines -0,7 % | -36 % ± 3, voisines -0,6 % | -6,4 % ± 3, voisines -1,3 % |
| 50 % de transit, total des voitures inchangé | -16 % ± 4, voisines -0,3 % | -2,8 % ± 1, voisines -0,4 % | -13 % ± 4, voisines -0,2 % | -16 % ± 9, voisines -0,6 % | -29 % ± 7, voisines -0,4 % | -11 % ± 2, voisines -0,7 % |
| 70 % de transit, total des voitures inchangé | -7,2 % ± 4, voisines -0,1 % | -3,9 % ± 2, voisines -0,1 % | -11 % ± 2, voisines 0,0 % | -12 % ± 8, voisines -0,1 % | -19 % ± 6, voisines +0,1 % | -11 % ± 5, voisines 0,0 % |

| Hypothèse | Classement, du plus fort recul du transit au plus faible | Premier net |
|---|---|---|
| Réglage publié | 35 filtres + 20 km/h, 35 filtres, 12 sens uniques, 15 filtres + 20 km/h, 15 filtres | 35 filtres + 20 km/h |
| 30 % de transit, trajets locaux inchangés | 35 filtres + 20 km/h, 35 filtres, 12 sens uniques, 15 filtres + 20 km/h, 15 filtres | 35 filtres + 20 km/h |
| 50 % de transit, trajets locaux inchangés | 35 filtres + 20 km/h, 35 filtres, 15 filtres + 20 km/h, 12 sens uniques, 15 filtres | 35 filtres + 20 km/h |
| 70 % de transit, trajets locaux inchangés | 35 filtres + 20 km/h, 35 filtres, 15 filtres + 20 km/h, 15 filtres, 12 sens uniques | non |
| 30 % de transit, total des voitures inchangé | 35 filtres + 20 km/h, 35 filtres, 12 sens uniques, 15 filtres + 20 km/h, 15 filtres | 35 filtres + 20 km/h |
| 50 % de transit, total des voitures inchangé | 35 filtres + 20 km/h, 35 filtres, 12 sens uniques, 15 filtres + 20 km/h, 15 filtres | 35 filtres + 20 km/h |
| 70 % de transit, total des voitures inchangé | 35 filtres + 20 km/h, 35 filtres, 15 filtres + 20 km/h, 12 sens uniques, 15 filtres | 35 filtres + 20 km/h |

## 3. Trajets qui disparaissent

Trajets par heure. Chaque trajet n'est compté qu'une fois : contourner n'est pas disparaître.

| Plan | Hypothèse | Transit de quartier | Transit : contourne | Transit : disparaît | Locaux : vélo | Locaux : bus | Locaux : renonce ou change de mode |
|---|---|---|---|---|---|---|---|
| 12 sens uniques | aucun | -22 % | 12 | 0 | 0 | 0 | 0 |
| 12 sens uniques | réglage publié | -21 % | 5 | 0 | 134 | 0 | 1 |
| 12 sens uniques | beaucoup | -22 % | -3 | 17 | 132 | 0 | 161 |
| 15 filtres | aucun | -9,4 % | 12 | 0 | 0 | 0 | 0 |
| 15 filtres | réglage publié | -7,4 % | 1 | 0 | 219 | 0 | 4 |
| 15 filtres | beaucoup | -7,8 % | -6 | 11 | 218 | 0 | 101 |
| 15 filtres + 20 km/h | aucun | -16 % | 22 | 0 | 0 | 0 | 0 |
| 15 filtres + 20 km/h | réglage publié | -15 % | 9 | 0 | 218 | 0 | 23 |
| 15 filtres + 20 km/h | beaucoup | -16 % | 3 | 11 | 217 | 0 | 115 |
| 35 filtres | aucun | -46 % | 110 | 0 | 0 | 0 | 0 |
| 35 filtres | réglage publié | -42 % | 78 | 27 | 205 | 0 | 413 |
| 35 filtres | beaucoup | -41 % | 47 | 66 | 203 | 0 | 747 |
| 35 filtres + 20 km/h | aucun | -49 % | 113 | 0 | 0 | 0 | 0 |
| 35 filtres + 20 km/h | réglage publié | -47 % | 78 | 28 | 204 | 0 | 437 |
| 35 filtres + 20 km/h | beaucoup | -48 % | 47 | 67 | 202 | 0 | 766 |
| Projet République seul | aucun | -9,3 % | 15 | 0 | 0 | 0 | 0 |
| Projet République seul | réglage publié | -7,0 % | 2 | 7 | 22 | 173 | 8 |
| Projet République seul | beaucoup | -5,9 % | -10 | 22 | 22 | 171 | 96 |

« Beaucoup » : au moins 22 % des trajets qui passaient par une rue fermée ou inversée. C'est le double de la médiane publiée (11 %). Ce n'est pas une mesure.

## 4. 48 combinaisons d'hypothèses

Toutes les hypothèses changent ensemble, sur les mêmes 5 tirages. Une fréquence n'est pas une probabilité.

| Plan | Transit, réglage publié | Transit, 8 combinaisons sur 10 | Extrêmes | Durée en ville, publié | 8 sur 10 | Extrêmes |
|---|---|---|---|---|---|---|
| 12 sens uniques | -20 % ± 6,3 | -17 % à -5,6 % | -20 % à -0,4 % | +0,5 % ± 1,1 | -1,4 % à +2,0 % | -2,5 % à +2,8 % |
| 15 filtres | -7,0 % ± 8,0 | -5,8 % à +1,1 % | -7,4 % à +5,5 % | +1,5 % ± 1,2 | +0,8 % à +3,5 % | -0,1 % à +4,8 % |
| 15 filtres + 20 km/h | -14 % ± 10,1 | -14 % à -0,5 % | -19 % à +6,7 % | +4,8 % ± 1,9 | +3,4 % à +7,2 % | +2,2 % à +7,4 % |
| 35 filtres | -43 % ± 5,5 | -46 % à -10 % | -57 % à -5,7 % | +47 % ± 2,5 | +35 % à +66 % | +32 % à +80 % |
| 35 filtres + 20 km/h | -47 % ± 3,5 | -52 % à -12 % | -63 % à -7,0 % | +50 % ± 2,5 | +38 % à +68 % | +35 % à +81 % |
| Projet République seul | -6,8 % ± 5,5 | -14 % à -2,4 % | -22 % à +1,7 % | +2,3 % ± 0,6 | +0,5 % à +4,0 % | -1,1 % à +4,8 % |

### Fréquence de chaque effet

| Plan | Moins de transit de quartier | Au moins 15 % de moins | Moins de voitures dans les petites rues | Durées préservées | Les trois objectifs |
|---|---|---|---|---|---|
| 12 sens uniques | 96 % | 21 % | 85 % | 81 % | 8 % |
| 15 filtres | 73 % | 0 % | 79 % | 40 % | 0 % |
| 15 filtres + 20 km/h | 88 % | 6 % | 100 % | 0 % | 0 % |
| 35 filtres | 100 % | 75 % | 42 % | 0 % | 0 % |
| 35 filtres + 20 km/h | 100 % | 85 % | 65 % | 0 % | 0 % |
| Projet République seul | 94 % | 10 % | 65 % | 29 % | 8 % |

### Quel plan arrive premier

Premier seulement si l'écart dépasse la marge entre tirages et l'imprécision du calcul. « Jamais battu » : aucun autre choix n'est meilleur sur le transit, les petites rues et les durées à la fois.

| Choix | Transit | Petites rues | Durée des trajets locaux | Jamais battu |
|---|---|---|---|---|
| Ne rien changer | 0 % | 0 % | 31 % | 33 % |
| 12 sens uniques | 0 % | 0 % | 27 % | 98 % |
| 15 filtres | 0 % | 0 % | 0 % | 4 % |
| 15 filtres + 20 km/h | 0 % | 56 % | 0 % | 100 % |
| 35 filtres | 0 % | 0 % | 0 % | 56 % |
| 35 filtres + 20 km/h | 63 % | 21 % | 0 % | 81 % |
| Pas départagés | 38 % | 23 % | 42 % |  |

### Hypothèses qui comptent le plus

Entre parenthèses : part des différences entre combinaisons expliquée par cette hypothèse seule. La valeur la plus haute montre les conditions défavorables.

| Plan | Transit de quartier | Durée en ville |
|---|---|---|
| 12 sens uniques | nombre de voitures (37 %) : bas -7,5 %, moyen -15 %, haut -10 %<br>transit guidé par GPS (15 %) : moyen -12 %, bas -8,0 %, haut -13 %<br>report vers le vélo (6 %) : central -9,5 %, optimiste -10 %, prudent -13 % | trajets qui disparaissent (70 %) : aucun +1,7 %, beaucoup -0,8 %, publié +0,9 % |
| 15 filtres | nombre de voitures (27 %) : bas -0,1 %, moyen -3,7 %, haut -2,0 %<br>transit guidé par GPS (27 %) : moyen -1,9 %, bas -0,2 %, haut -3,8 %<br>métro 15 (5 %) : non ouvert -2,7 %, ouvert -1,3 % | trajets qui disparaissent (67 %) : aucun +3,3 %, beaucoup +1,1 %, publié +1,7 % |
| 15 filtres + 20 km/h | nombre de voitures (60 %) : bas -1,4 %, moyen -11 %, haut -12 %<br>report vers le vélo (7 %) : central -5,3 %, optimiste -9,1 %, prudent -9,8 %<br>métro 15 (6 %) : non ouvert -9,7 %, ouvert -6,4 % | trajets qui disparaissent (60 %) : aucun +6,8 %, beaucoup +4,3 %, publié +4,7 %<br>report vers le vélo (19 %) : central +5,9 %, optimiste +4,4 %, prudent +5,5 %<br>nombre de voitures (12 %) : bas +6,0 %, moyen +5,1 %, haut +4,7 % |
| 35 filtres | nombre de voitures (37 %) : bas -15 %, moyen -32 %, haut -34 %<br>part de transit (16 %) : 30 % -26 %, 21 % -35 %, 50 % -20 %<br>effet des bouchons (7 %) : moyen -33 %, bas -22 %, haut -25 % | nombre de voitures (49 %) : bas +38 %, moyen +45 %, haut +60 %<br>trajets qui disparaissent (22 %) : aucun +54 %, beaucoup +40 %, publié +50 %<br>métro 15 (11 %) : non ouvert +52 %, ouvert +44 % |
| 35 filtres + 20 km/h | nombre de voitures (55 %) : bas -16 %, moyen -38 %, haut -41 %<br>trafic régional (6 %) : publié -36 %, v72 -28 %<br>part de transit (5 %) : 30 % -31 %, 21 % -38 %, 50 % -27 % | nombre de voitures (45 %) : bas +43 %, moyen +48 %, haut +62 %<br>trajets qui disparaissent (25 %) : aucun +58 %, beaucoup +43 %, publié +52 %<br>métro 15 (11 %) : non ouvert +55 %, ouvert +47 % |
| Projet République seul | nombre de voitures (25 %) : bas -6,2 %, moyen -6,2 %, haut -12 %<br>trafic régional (9 %) : publié -9,7 %, v72 -6,4 %<br>transit guidé par GPS (5 %) : moyen -10 %, bas -6,4 %, haut -7,7 % | trajets qui disparaissent (61 %) : aucun +3,7 %, beaucoup +1,0 %, publié +2,0 %<br>nombre de voitures (24 %) : bas +3,0 %, moyen +2,5 %, haut +1,2 % |

### Une hypothèse à la fois

Transit de quartier, puis durée en ville.

| Hypothèse | 12 sens uniques | 15 filtres | 15 filtres + 20 km/h | 35 filtres | 35 filtres + 20 km/h | Projet République seul |
|---|---|---|---|---|---|---|
| Réglage publié | -20 %, +0,5 % | -6,9 %, +1,5 % | -14 %, +4,8 % | -43 %, +48 % | -47 %, +50 % | -6,8 %, +2,3 % |
| Aucun trajet ne disparaît ni ne change de mode | -22 %, +1,5 % | -9,0 %, +3,2 % | -16 %, +6,6 % | -47 %, +56 % | -49 %, +59 % | -8,8 %, +3,8 % |
| 22 % des trajets passant par une rue fermée ou inversée disparaissent | -21 %, -1,0 % | -7,3 %, +0,8 % | -15 %, +4,0 % | -42 %, +40 % | -48 %, +43 % | -5,7 %, +1,2 % |
| Les conducteurs renoncent deux fois moins | -20 %, +0,5 % | -7,1 %, +1,5 % | -14 %, +4,8 % | -44 %, +50 % | -47 %, +53 % | -6,7 %, +2,3 % |
| Les conducteurs renoncent une fois et demie plus | -21 %, +0,5 % | -7,0 %, +1,5 % | -14 %, +4,7 % | -42 %, +46 % | -48 %, +49 % | -6,7 %, +2,3 % |
| Report vers le vélo prudent | -21 %, +0,9 % | -7,8 %, +2,1 % | -15 %, +5,4 % | -44 %, +48 % | -48 %, +51 % | -6,8 %, +2,4 % |
| Report vers le vélo optimiste | -20 %, +0,1 % | -6,4 %, +0,9 % | -14 %, +3,3 % | -42 %, +47 % | -46 %, +48 % | -6,5 %, +2,2 % |
| 30 % de transit, trajets locaux inchangés | -19 %, +0,7 % | -5,7 %, +1,5 % | -12 %, +4,6 % | -32 %, +49 % | -37 %, +51 % | -8,9 %, +2,2 % |
| 50 % de transit, trajets locaux inchangés | -6,3 %, +1,1 % | -4,0 %, +1,4 % | -9,4 %, +3,7 % | -38 %, +61 % | -41 %, +63 % | -7,4 %, +1,9 % |
| 70 % de transit, trajets locaux inchangés | +0,1 %, +1,1 % | -14 %, +4,9 % | -17 %, +4,5 % | -40 %, +85 % | -42 %, +86 % | -8,4 %, +2,4 % |
| 30 % de transit, total des voitures inchangé | -20 %, +0,6 % | -4,8 %, +1,6 % | -12 %, +4,7 % | -30 %, +47 % | -36 %, +50 % | -6,4 %, +2,5 % |
| 50 % de transit, total des voitures inchangé | -16 %, +1,1 % | -2,8 %, +1,5 % | -13 %, +4,7 % | -16 %, +47 % | -29 %, +49 % | -11 %, +2,6 % |
| 70 % de transit, total des voitures inchangé | -7,2 %, +2,3 % | -3,9 %, +1,3 % | -11 %, +5,5 % | -12 %, +47 % | -19 %, +49 % | -11 %, +2,1 % |
| 15 % de voitures en moins partout | -6,0 %, +0,5 % | +0,8 %, +2,1 % | +2,6 %, +5,8 % | -14 %, +37 % | -16 %, +41 % | -7,4 %, +2,6 % |
| 15 % de voitures en plus partout | -9,1 %, +1,3 % | -0,4 %, +1,5 % | -8,4 %, +4,4 % | -44 %, +68 % | -50 %, +71 % | -12 %, +1,5 % |
| Rues et feux : 20 % de capacité en moins | -18 %, +0,9 % | -6,8 %, +1,6 % | -12 %, +5,0 % | -47 %, +51 % | -50 %, +55 % | -9,5 %, +1,8 % |
| Rues et feux : 20 % de capacité en plus | -21 %, 0,0 % | -6,8 %, +1,4 % | -16 %, +4,4 % | -38 %, +45 % | -46 %, +48 % | -0,2 %, +2,8 % |
| Bouchons 30 % moins pénalisants dans les rues | -20 %, +0,6 % | -6,3 %, +1,4 % | -15 %, +4,8 % | -40 %, +47 % | -45 %, +49 % | -5,4 %, +2,5 % |
| Bouchons 30 % plus pénalisants dans les rues | -19 %, +0,5 % | -5,3 %, +1,5 % | -14 %, +4,6 % | -44 %, +48 % | -48 %, +51 % | -8,5 %, +2,0 % |
| Aucun transit guidé par GPS | -18 %, +0,6 % | -6,3 %, +1,5 % | -14 %, +4,7 % | -46 %, +48 % | -54 %, +50 % | -2,7 %, +2,3 % |
| Tout le transit guidé par GPS | -21 %, +0,5 % | -8,5 %, +1,5 % | -14 %, +4,7 % | -39 %, +48 % | -42 %, +50 % | -9,9 %, +2,1 % |
| Autre estimation du trafic régional (v72) | -20 %, +0,2 % | -4,5 %, +1,5 % | -12 %, +4,7 % | -48 %, +45 % | -50 %, +48 % | -4,3 %, +2,1 % |
| Métro 15 ouvert, avant et après le plan | -17 %, +0,4 % | -3,2 %, +1,5 % | -12 %, +4,9 % | -36 %, +46 % | -41 %, +49 % | -4,0 %, +2,9 % |
| Matin : 30 % d'entrées en plus, 30 % de sorties en moins | -19 %, +0,5 % | -8,6 %, +1,3 % | -15 %, +4,6 % | -43 %, +47 % | -47 %, +50 % | -6,4 %, +2,3 % |
| Soir : 30 % de sorties en plus, 30 % d'entrées en moins | -21 %, +0,5 % | -4,2 %, +1,3 % | -12 %, +4,7 % | -40 %, +49 % | -46 %, +52 % | -8,6 %, +2,3 % |

## 5. Hasard des tirages

Moyenne et marge à 95 % environ, en ajoutant des tirages.

| Transit de quartier | 3 tirages | 5 tirages | 8 tirages | 12 tirages | 17 tirages |
|---|---|---|---|---|---|
| 12 sens uniques | -20 % ± 10,6 | -20 % ± 6,0 | -22 % ± 4,2 | -22 % ± 3,1 | -23 % ± 2,9 |
| 15 filtres | -4,8 % ± 10,7 | -6,9 % ± 7,6 | -7,1 % ± 4,6 | -6,6 % ± 3,5 | -6,1 % ± 2,6 |
| 15 filtres + 20 km/h | -14 % ± 16,0 | -14 % ± 9,6 | -16 % ± 6,0 | -15 % ± 4,0 | -16 % ± 3,3 |
| 35 filtres | -39 % ± 4,0 | -43 % ± 5,3 | -48 % ± 7,1 | -48 % ± 6,5 | -49 % ± 4,8 |
| 35 filtres + 20 km/h | -45 % ± 3,9 | -47 % ± 3,3 | -53 % ± 6,5 | -53 % ± 6,0 | -55 % ± 4,7 |
| Projet République seul | -8,3 % ± 8,7 | -6,8 % ± 5,2 | -11 % ± 5,6 | -11 % ± 5,1 | -12 % ± 3,8 |

| Durée en ville | 3 tirages | 5 tirages | 8 tirages | 12 tirages | 17 tirages |
|---|---|---|---|---|---|
| 12 sens uniques | +1,2 % ± 0,7 | +0,5 % ± 1,0 | +0,4 % ± 0,6 | +0,6 % ± 0,5 | +0,5 % ± 0,4 |
| 15 filtres | +1,0 % ± 1,0 | +1,5 % ± 1,2 | +1,3 % ± 0,7 | +1,4 % ± 0,5 | +1,5 % ± 0,4 |
| 15 filtres + 20 km/h | +3,8 % ± 1,0 | +4,8 % ± 1,8 | +4,4 % ± 1,1 | +4,5 % ± 0,8 | +4,4 % ± 0,6 |
| 35 filtres | +48 % ± 2,8 | +48 % ± 2,4 | +47 % ± 2,1 | +48 % ± 1,9 | +48 % ± 1,9 |
| 35 filtres + 20 km/h | +51 % ± 3,1 | +50 % ± 2,4 | +50 % ± 2,0 | +51 % ± 2,0 | +51 % ± 1,8 |
| Projet République seul | +2,2 % ± 0,9 | +2,3 % ± 0,6 | +2,7 % ± 0,8 | +3,2 % ± 0,8 | +3,2 % ± 0,6 |

| Écart type sur le transit, en points | Un tirage | Moyenne de 5 tirages | Hypothèses |
|---|---|---|---|
| 12 sens uniques | 4,9 | 2,2 | 4,2 |
| 15 filtres | 4,8 | 2,1 | 1,6 |
| 15 filtres + 20 km/h | 5,3 | 2,4 | 5,5 |
| 35 filtres | 7,5 | 3,4 | 13,5 |
| 35 filtres + 20 km/h | 7,2 | 3,2 | 14,7 |
| Projet République seul | 5,7 | 2,5 | 4,2 |

## 6. Stabilité du calcul

Le guide TAG M3.1 demande un écart relatif sous 0,1 %. « Stable » demande en plus que, sur les dix dernières étapes, le transit de quartier bouge de moins de 1 % et la durée en ville de moins de 0,2 %.

| Calculs | Nombre | Écart sous 0,1 % | Stables | Écart le plus grand |
|---|---|---|---|---|
| Réglage publié, 17 tirages | 102 | 100 % | 73 % | 0,058 % |
| … dont 12 sens uniques | 17 | 100 % | 94 % | 0,028 % |
| … dont 15 filtres | 17 | 100 % | 94 % | 0,031 % |
| … dont 15 filtres + 20 km/h | 17 | 100 % | 88 % | 0,032 % |
| … dont 35 filtres | 17 | 100 % | 24 % | 0,058 % |
| … dont 35 filtres + 20 km/h | 17 | 100 % | 47 % | 0,044 % |
| … dont Projet République seul | 17 | 100 % | 88 % | 0,028 % |
| 50 ou 70 % de transit | 120 | 14 % | 4 % | 3,690 % |
| 15 % de voitures en plus | 30 | 0 % | 0 % | 0,538 % |
| Autres hypothèses, une à la fois | 570 | 98 % | 68 % | 0,167 % |
| Combinaisons | 1440 | 68 % | 53 % | 0,589 % |

**Ce que cela change** : avec le réglage publié, entre 50 et 200 étapes, le transit de quartier bouge de 2,1 points au plus pour un tirage (12 sens uniques 0,7, 15 filtres 1,1, 15 filtres + 20 km/h 2,1, 35 filtres 1,1, 35 filtres + 20 km/h 0,9, Projet République seul 1,0), la durée en ville de 0,2 point. Deux plans plus proches que cela ne sont pas départagés. Avec 15 % de voitures en plus, le calcul est moins précis : 3,9 points et 2,5 points au plus, pour un tirage.

## 7. Effets pour les habitants, réglage publié

| Plan | Entrer | Sortir | Dans la ville | Distance en ville | Trajets allongés de plus de 2 min | Petites rues | Communes voisines |
|---|---|---|---|---|---|---|---|
| 12 sens uniques | -0,2 % ± 0,7 | -0,3 % ± 0,2 | +0,5 % ± 1,1 | +1,3 % ± 0,6 | 2 % | -6,2 % ± 2,0 | -0,6 % ± 0,1 |
| 15 filtres | +0,4 % ± 0,3 | +0,2 % ± 0,5 | +1,5 % ± 1,2 | +2,3 % ± 1,1 | 3 % | -1,9 % ± 1,1 | -0,9 % ± 0,2 |
| 15 filtres + 20 km/h | +0,8 % ± 0,6 | +0,7 % ± 0,3 | +4,8 % ± 1,9 | +3,2 % ± 1,1 | 3 % | -9,3 % ± 1,3 | -0,7 % ± 0,4 |
| 35 filtres | +8,4 % ± 1,9 | +7,8 % ± 1,5 | +47 % ± 2,5 | +28 % ± 1,9 | 37 % | +1,1 % ± 4,3 | -1,0 % ± 0,3 |
| 35 filtres + 20 km/h | +8,9 % ± 2,0 | +8,0 % ± 1,4 | +50 % ± 2,5 | +30 % ± 1,8 | 39 % | -6,2 % ± 4,0 | -0,9 % ± 0,3 |
| Projet République seul | -0,1 % ± 0,4 | -0,3 % ± 0,3 | +2,3 % ± 0,6 | +1,9 % ± 1,1 | 4 % | -1,5 % ± 1,2 | -1,6 % ± 0,3 |

Durée de tous les trajets qui partent du quartier ou y arrivent :

| Plan | Quartiers les plus pénalisés | Quartiers les moins pénalisés |
|---|---|---|
| 12 sens uniques | Condorcet +2,1 %, Péri +1,8 %, Lenine +1,4 % | Valles -0,6 %, Centre Ville -0,3 %, Zone Industrielle -0,3 % |
| 15 filtres | Péri +11 %, Montfort +5,0 %, Robespierre +1,4 % | Sadi Carnot -0,6 %, Gendarmerie -0,5 %, Lenine -0,5 % |
| 15 filtres + 20 km/h | Péri +13 %, Montfort +6,3 %, Maladrerie +2,7 % | Sadi Carnot -0,2 %, Gendarmerie -0,1 %, Pariferic -0,1 % |
| 35 filtres | Gendarmerie +81 %, Maladrerie +30 %, Condorcet +29 % | Zone Industrielle -0,3 %, Landy 0,0 %, Pressense +2,0 % |
| 35 filtres + 20 km/h | Gendarmerie +83 %, Maladrerie +34 %, Condorcet +30 % | Zone Industrielle +0,2 %, Landy +0,5 %, Magasins Généraux +2,5 % |
| Projet République seul | Quatre Chemins +4,4 %, Condorcet +2,5 %, Fusains +1,9 % | Mairie -0,7 %, Firmin Gemier -0,3 %, Landy -0,3 % |
