# Coût des aménagements (v106)

Page « Coût » des détails. Elle donne un ordre de grandeur pour comparer les plans. Ce n'est pas un devis, et rien n'agit sur le trafic.

## Calcul
Montant = nombre d'aménagements × quantité supposée × prix public, avec une valeur basse et une valeur haute.

- Prix, dates et adresses des sources : `calcul/couts_prix.csv`.
- Quantités par aménagement et textes de la page : `calcul/couts_regles.json`.
- Calcul : `sources/couts.js`. Affichage : `sources/page/couts.js`.
- Sens uniques : la valeur basse compte un changement par rue, la haute un par tronçon de rue.

| Aménagement | Bas | Haut | Contenu supposé |
|---|---|---|---|
| Sens unique créé ou inversé, double sens | 432 € | 4 000 € | 4 à 8 panneaux, 2 à 6 vélos peints |
| Filtre fixe | 757 € | 4 960 € | 3 potelets et 4 panneaux, ou 5 jardinières et 6 panneaux |
| Filtre sur une ligne de bus | 6 846 € | 10 960 € | borne, travaux de sol, panneaux (minimum) |
| Rue à 20 km/h | 198 € | 2 320 € | 2 à 4 panneaux, 0 à 2 marquages |

## Limites
- Les quantités sont nos hypothèses. Un technicien de voirie doit les vérifier.
- Le bas est sans doute trop optimiste : au Quesnoy (Nord), une rue en zone 30 était estimée de 1 970 à 15 050 € hors taxes en 2023.
- La TVA est souvent non précisée (écart possible de 20 %). Les prix ne sont pas corrigés de l'inflation.
- Non compris : études, concertation, chaussée, trottoirs, feux, éclairage, entretien, imprévus.
- Non trouvés : prix payés à Aubervilliers, borne automatique complète, coût du projet de l'avenue de la République. La page le dit.

## Modifier
Changer un prix ou une quantité dans les deux fichiers de `calcul/`, puis relancer `sources/construire.sh`. Contrôle : `node sources/tests/couts.js <page.html>`.
