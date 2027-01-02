# Réaliser un plan en plusieurs phases (v110)

Bouton « Réaliser en plusieurs phases », sous le résumé d'un plan. L'outil découpe le plan en 2, 3 ou 4 phases, recalcule toute la ville après chacune, et montre ce qui change sur la carte.

## Comment l'ordre est choisi

Un **changement** est ce qui se pose ensemble : une rue, les filtres d'un même quartier, le 20 km/h, ou une rue modifiée à la main. Les phases ont le même nombre de changements, à un près. Les projets (République, ligne 15) et les travaux comptent dès la phase 1.

1. L'outil calcule la ville avec chaque changement seul, puis avec le plan complet moins chaque changement.
2. En additionnant ces effets, il estime un grand nombre d'ordres.
3. Il calcule pour de vrai les 12 ordres les mieux estimés.
4. Il choisit selon la priorité.

| Priorité | Ce qui est mesuré après chaque phase, sauf la dernière | Ordre choisi |
|---|---|---|
| Ménager les rues voisines (par défaut) | Voitures en plus dans chaque rue nommée × longueur de la rue, hors grands axes | À moins de 10 % du plus faible total, celui où le transit baisse le plus tôt |
| Baisser le transit plus tôt | Transit dans les rues de quartier | À moins de 1,5 point du meilleur en moyenne par phase, celui qui charge le moins les autres rues |

Ces règles et ces seuils sont **nos choix**. Nous n'avons pas trouvé de norme qui fixe l'ordre des rues.

Cette recherche utilise 4 tirages de trajets et le calcul rapide, à l'heure de pointe, comme « Repenser les rues ». Les chiffres affichés viennent ensuite du calcul complet, pour le moment choisi.

## Résultats pour les 12 rues de la pré-suggestion

Ville d'aujourd'hui, heure de pointe, moyenne de 5 tirages. Transit dans les rues de quartier, comparé à aujourd'hui.

| Priorité | Phases | Transit après chaque phase (± écart type) | Gêne des autres rues* |
|---|---|---|---|
| Ménager les rues voisines | 2 | −5,3 % (± 2,5), −20,5 % (± 6,3) | 37 |
| Ménager les rues voisines | 3 | −3,8 % (± 1,4), −6,7 % (± 2,7), −20,5 % (± 6,3) | 85 |
| Ménager les rues voisines | 4 | −2,5 % (± 2,1), −3,7 % (± 2,4), −11,2 % (± 6,2), −20,5 % (± 6,3) | 142 |
| Baisser le transit plus tôt | 2 | −14,1 % (± 6,8), −20,5 % (± 6,3) | 118 |
| Baisser le transit plus tôt | 3 | −13,0 % (± 6,7), −17,6 % (± 7,3), −20,5 % (± 6,3) | 273 |
| Baisser le transit plus tôt | 4 | −10,9 % (± 8,4), −13,9 % (± 6,8), −18,4 % (± 8,0), −20,5 % (± 6,3) | 409 |

\* Total sur les phases intermédiaires, en voitures × km par heure, sur 4 tirages. Il se compare entre deux priorités, pour un même nombre de phases.

Ordres retenus en 3 phases :

- **Ménager les rues voisines** : phase 1, Cours du Fort, Rue Anna Coleman Ladd, Rue Colette, Allée Jane Evrard / Rue Rosa Bonheur ; phase 2, Rue Lécuyer, Rue Auvry, Rue des Quatre Chemins, Rue Alfred Jarry ; phase 3, Rue des Écoles, Rue Hémet, Rue Henri Barbusse, Rue Gaétan Lamy.
- **Baisser le transit plus tôt** : phase 1, Rue des Écoles, Rue Hémet, Rue Lécuyer, Rue Auvry ; phase 2, Rue Henri Barbusse, Cours du Fort, Rue Anna Coleman Ladd, Rue Colette ; phase 3, Rue des Quatre Chemins, Rue Alfred Jarry, Allée Jane Evrard / Rue Rosa Bonheur, Rue Gaétan Lamy.

**Lecture** : l'ordre qui ménage les rues voisines garde l'essentiel de la baisse du transit pour la dernière phase. L'autre fait baisser le transit dès la phase 1, mais charge environ trois fois plus les autres rues entre deux phases.

## Vérification de la méthode

- Les 34 650 ordres possibles en 3 phases ont été calculés, avec les mêmes 4 tirages. Pour « ménager les rues voisines », la méthode trouve le meilleur. Pour « baisser le transit plus tôt », elle trouve le même ordre que la recherche complète avec la même règle.
- Un ordre choisi sur 2 tirages reste parmi les 6 % meilleurs sur les 2 autres (trois essais).
- Ces essais portent sur les 12 rues seulement. Pour un autre plan, la méthode n'a pas été comparée à tous les ordres possibles.

## Ce qui est signalé

« À surveiller » : le transit augmente nettement, ou une rue est nettement plus chargée qu'elle ne le sera dans le plan complet.

## Limites

- Pour un plan autre que les 12 rues, ou un ordre modifié à la main, les phases intermédiaires sont calculées sur **un seul tirage** : ce sont des ordres de grandeur.
- Le calcul suppose que les conducteurs ont déjà changé leurs habitudes.
- La durée des phases, leur coût et les rues barrées pendant la pose ne sont pas comptés.

## Modifier

- Ajouter un type de changement : `phEls()` et `phEtatS()` dans `sources/page/phases.js`.
- Changer les seuils : `TOP`, `TOL` et `TOLQ` en tête de `sources/phases_ordre.js`, puis relancer `node sources/phases_calcul.js sources/donnees_page.json tirages sources/phases_mesures.json` (environ 3 minutes) et `sources/construire.sh`.
- Changer les 12 rues, les trajets ou le moteur : relancer aussi `phases_calcul.js`. La construction s'arrête si les rues ne correspondent plus.
- Contrôle : `node sources/tests/phases.js <page.html> <dossier d'images> ordi` (ou `tel`).
- Essais complets (34 650 ordres) : dossier `maquette_phases_plan`, dans les fichiers du projet et dans `recherches/` sur GitHub.
