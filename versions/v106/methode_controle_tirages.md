# Contrôle des résultats sur 12 autres tirages (v84)

## Pourquoi

Le modèle connaît le nombre de trajets, pas leur liste exacte. Un tirage est une répartition possible. Les chiffres publiés sont la moyenne de 5 tirages (0 à 4). Pour la fermeture définitive, ces 5 tirages sont optimistes : avec les 12 rues, +9 % ± 15 de transit de quartier, contre +31 % ± 18 sur les 12 autres (5 à 16).

## Ce qui est calculé

`sources/controle_tirages.js` refait chaque cas publié sur les 17 tirages, dans chaque ville de départ, à l'heure de pointe et en journée. Quatre mesures : transit dans les rues de quartier, voitures dans la ville, voitures dans les petites rues, durée des trajets en voiture dans la ville. Les tirages 0 à 4 doivent redonner les chiffres publiés, sinon `construire.sh` écarte le contrôle et le signale.

## Ce que la page affiche

« Net » garde la même règle partout : au moins 8 tirages sur 10 dans le même sens, au moins 1 %, et un effet au moins égal à sa marge.

| 5 tirages publiés | 12 autres | La page dit |
|---|---|---|
| peu importe | hausse nette | une hausse, avec le chiffre du contrôle s'il change la conclusion |
| baisse nette ou hausse nette | pas retrouvée | « n'est pas confirmée », avec les deux valeurs |
| pas net | baisse nette | « pas net » sur les 5 tirages, et la baisse du contrôle à côté |
| pas net | pas net | « pas net », avec les deux valeurs |
| même conclusion | écart d'au moins 10 points | « Taille incertaine », avec les deux valeurs |

Un écart de moins d'un point ne change rien. Une hausse nette que le contrôle trouve plus forte, mais trop dispersée pour être nette, reste une hausse.

La règle est prudente : une hausse trouvée au contrôle l'emporte, une baisse trouvée seulement au contrôle ne devient pas un gain. Le seuil de 10 points est un choix (`ECART_CTL` dans `sources/page/controle.js`). Le tableau complet est dans Résultats.

## Limites

- Les tirages changent la répartition des trajets, pas les hypothèses du modèle. Un résultat confirmé reste une simple estimation.
- Le contrôle ne porte pas sur les bus, le CO2, les accidents ni les listes de rues, qui restent sur 5 tirages.
- Une rue modifiée ou une combinaison non publiée est calculée sur un seul tirage, sans contrôle.
- Le chantier se compare à la ville d'avant les travaux et sert de point de départ : son contrôle est calculé mais n'est pas affiché.
