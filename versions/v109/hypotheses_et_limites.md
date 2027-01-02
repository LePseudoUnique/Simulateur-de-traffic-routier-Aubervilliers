# Hypothèses et limites, version 94

Chaque ligne dit d'où vient la valeur. **Mesuré** : comptage ou recensement. **Étude** : résultat d'un autre modèle ou d'une enquête. **Choix** : hypothèse de l'outil. Le détail complet est dans `calcul/registre_sources_transparence.csv` et dans la page « Sources ».

## Demande

| Élément | Valeur | Nature | Testé dans « Solidité » |
|---|---|---|---|
| Trajets locaux | 98 400 par jour, 6 888 à l'heure de pointe | Étude : recensement et enquête régionale | Oui, avec la part de transit et ±15 % de voitures |
| Transit | Environ 21 % des voitures de la ville | Résultat du réglage | Oui, 30, 50 et 70 % |
| Heure de pointe | 7 % de la journée | Mesuré sur deux avenues | Non dans la v93. Fait dans la v80 pour 6 et 8,5 % |
| Transit guidé par GPS | 40 % | Choix | Oui, 0 à 100 % |
| Matin et soir | Même volume que la moyenne | Choix, faute de données | Oui, ±30 % d'entrées et de sorties |

## Réactions des conducteurs

| Élément | Valeur | Nature | Testé |
|---|---|---|---|
| Renoncement quand la route s'allonge | Élasticité de 0,55, à partir de 1 %, 32 % au plus | Étude : ordre de grandeur de De Jong et Gunn | Oui, moitié et une fois et demie |
| Report vers le vélo | 6 % des trajets internes avec les sens uniques, 10 % avec les filtres | Choix | Oui, trois niveaux |
| Trajets qui disparaissent en plus | Aucun par défaut | Choix | Oui, 22 % des trajets touchés |
| Métro 15 | Jusqu'à 38 % du transit proche des gares | Choix, à partir d'études du Grand Paris | Oui, ouvert ou non |

Un trajet qui renonce peut avoir changé de mode, d'heure ou de destination. Le modèle ne sait pas lequel, et la page le dit.

## Réseau

| Élément | Nature | Testé |
|---|---|---|
| Capacités des rues et des feux | Choix par type de rue | Oui, ±20 % |
| Bouchons | Formules de type BPR, files aux feux | Oui, ±30 % |
| Trafic régional de fond | Étude | Oui, deux estimations |

## Comment lire les résultats

- **Sûr** : le sens d'un effet quand il se retrouve dans presque toutes les combinaisons.
- **Ordre de grandeur** : les pourcentages, avec la fourchette de la page « Solidité des plans ».
- **À ne pas utiliser** : le nombre exact de voitures dans une petite rue, ou le trafic d'une porte de la ville.

## Limites qui restent

1. Six comptages réels, tous utilisés pour le réglage, tous d'avant le chantier.
2. Les rues hors grands axes sont sous-estimées, d'un facteur 2,5 environ au total sur les six points disponibles.
3. Le transit a été réglé à nouveau pour chaque part testée, pas les trajets locaux.
4. Les combinaisons testent les hypothèses connues. Une erreur commune à toutes, par exemple l'emplacement des trajets locaux, n'apparaît pas dans la fourchette.
5. Les plans ont été trouvés avec le réglage publié. Avec d'autres hypothèses, un autre plan pourrait être meilleur.
6. Avec 15 % de voitures en plus, le calcul n'atteint pas l'écart de 0,1 % demandé : le transit d'un tirage peut bouger de 4 points et la durée en ville de 2,5 points. Les extrêmes de la fourchette sont donc moins sûrs que son centre.
7. Les communes voisines sont dans le calcul, mais sans comptage pour les vérifier.
8. Le coût des plans (v106) repose sur des prix publics et sur un nombre de panneaux et de potelets supposé. C'est un ordre de grandeur, hors études et travaux de chaussée : `methode_couts.md`.
9. Le bruit (v107) est calculé, jamais mesuré. Il reprend les erreurs du trafic, sous-estimé hors des grands axes, et le même mélange de véhicules partout : `methode_bruit.md`.
10. La fiche d'une école (v108) regarde la rue de son adresse, pas toujours celle où entrent les élèves. Position approximative pour 20 établissements sur 54 : `methode_ecoles.md`.
