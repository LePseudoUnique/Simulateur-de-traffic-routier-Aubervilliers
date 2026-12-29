# Préparation de la version 82 (réunion à la mairie du 18 janvier)

Pas une version à montrer : ce sont les changements déjà faits et testés sur une copie de la v79. Ils seront reportés sur la v81 dès sa livraison.

- `modifications_sur_v80.patch` : la même chose, à jour, sur le dossier de la v80. À préférer.
- `modifications.patch` : tous les changements, à appliquer sur le dossier de la v79 (`patch -p1 < modifications.patch`, puis `bash sources/construire.sh sortie.html`). Les données de la page, le registre des sources et l'audit sont refaits par la construction.

Contenu : aucun bilan des commerces en première page, guide et fiches de sources corrigés, explication des filtres « fragiles », lien de partage sans adresse, fiche A4 imprimable, % à côté de chaque variation, évolution par type de rue (grands axes, collectrices, petites rues) et priorité aux grands axes expliquée.

Reste à faire : chiffres définitifs de la v80 pour comparer 12 et 13 rues, solidité des 13 rues (sources/sensibilite.js), report sur la v81, ajout du CO2 et des accidents à la fiche.

Limite connue à écrire dans la v82 : la rue du Landy, entre la rue du Port et la rue Heurtault, est encore à sens unique dans le modèle. OpenStreetMap l'a remise à double sens le 25 décembre 2026 (https://www.openstreetmap.org/way/23652155). Correction prévue avec le recalage des rues sous-estimées.

## 12 ou 13 rues, chiffres de la v80

Ville d'aujourd'hui, heure de pointe, 5 tirages. `solidite_13_rues_v80.json` : 11 jeux d'hypothèses, la colonne 1 est celle des 13 rues. Les colonnes 2 à 5 retrouvent exactement celles de la v80.

| | 12 rues | 13 rues |
|---|---|---|
| Transit de quartier | -16,7 % ± 8,4 | -10,6 % ± 9,7 (net de justesse) |
| Durée des trajets | +1,0 % ± 0,3 | -0,4 % ± 0,3 |
| Voitures dans les petites rues | -6,4 % ± 1,2 | -5,1 % ± 1,7 |
| Habitants avec plus de trafic autour | 11 % | 7,5 % |
| Transit, selon les 11 jeux | -13 à -20 % | -10 à -16 % |
| Objectif de 15 % de transit en moins atteint | 8 jeux sur 11 | 2 jeux sur 11 |
| Les trois objectifs ensemble | 0 sur 11 | 0 sur 11 |
| Fermeture définitive : transit | +12,9 % ± 7,9 | +19,4 % ± 9,7 |

Conclusion : les chiffres ne confirment pas le passage aux 13 rues. Choix de Léo, 27 décembre 2026 : garder les 12 rues à l'ouverture, les 13 rues restent dans le menu.
