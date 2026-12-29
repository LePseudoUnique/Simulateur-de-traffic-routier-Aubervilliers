# À intégrer après la v73 (demande de Léo, 26/12/2026)

Rien ne commence avant la livraison de la v73. Fonctions validées par Léo, dans cet ordre :

1. **Circulation animée.** Des points glissent dans les rues, plus denses et plus lents là où ça bouche. Quand on ferme une rue ou qu'on change son sens, l'animation réagit avec une transition visible : les voitures se raréfient dans la rue, et on voit où elles se reportent.
2. **Rideau avant / après.** Une barre à faire glisser sur la carte : la ville d'aujourd'hui d'un côté, le plan de l'autre.
3. **Mode présentation.** Une visite guidée d'une minute : le problème, la fermeture de l'avenue de la République, le report sur les rues de quartier, puis la solution.
4. **« Et dans ma rue ? »** On tape son adresse, la carte y va et répond en une phrase.
5. **La journée en accéléré.** Un curseur fait défiler les heures. Il faut d'abord étendre l'essai minute par minute à toute la ville.
6. **Tester mon trajet.** Un itinéraire d'adresse à adresse, recalculé avec les rues modifiées ou le plan choisi.
   - Deux choix : le plus court en distance, le plus rapide à l'heure de pointe, bouchons compris.
   - Le même trajet avant et après le plan, en minutes et en mètres.
   - Si le départ ou l'arrivée est hors de la ville, et seulement dans ce cas, l'habitant choisit une porte ou une rue de sortie (portes_frontieres.csv). Une porte est suggérée selon la direction. La page précise que la durée ne compte que la partie simulée.
   - Les adresses sont des données personnelles : recherche dans la page, avec la Base Adresse Nationale d'Aubervilliers embarquée. Rien n'est envoyé ni enregistré.
   - La recherche d'adresse sert aussi au point 4 : à construire une seule fois.
   - Mention : « estimation du modèle, pas un guidage en temps réel ».
7. **Revue complète** du code, de la stabilité et des performances, une fois ces fonctions livrées, dans un fil séparé.

Deux conditions :

- Les animations suivent les vrais résultats du modèle, jamais un effet inventé.
- Elles portent la mention « illustration, pas du temps réel ».

Rappel : la phrase « Et dans ma rue ? » parle du nombre de commerces et d'écoles dans des rues plus calmes. Aucun pourcentage de ventes.

## Ajouts du 27 décembre 2026, après la livraison de la v73

- **Page** : nommer dans la réponse les rues qui se chargent le plus. Pour les 12 sens uniques, la rue des Cités double (déjà signalé dans le LISEZMOI de la v73 et visible sur la carte, mais pas écrit dans la page).
- **Choix de Léo attendu** : garder les 12 rues, ou prendre la variante à 13 rues sans rue de déviation du Département.
- **Boucle André Karman / Écoles** (tourner obligatoire, aucune rue fermée) : variante proposée pour la v74, en attente de l'accord de Léo. Les 12 rues restent le plan par défaut.
  - Plan : `superblocs/essai_v3/plans/12_rues_boucle_karman.json`. Note : `superblocs/essai_v3/note_superblocs_v3.md`.
  - Mesures provisoires : transit égal aux 12 rues, rue André Karman de 124 à 46 voitures par heure, durée des trajets +1,3 point.
  - À faire : interdictions de tourner propres à un plan dans la page, dessin du carrefour (48.9061, 2.3842), mesures avec le calcul complet dans les trois situations, durée des bus.
- **Rue André Karman** : le modèle y compte environ 125 voitures par heure, sûrement trop peu. À recaler dès qu'un comptage existe.

## État au 27 décembre 2026, après la v75

- Points 4 et 6 livrés dans la v75, avec une seule recherche d'adresse. Restent le point 5 (journée en accéléré) et le point 7 (revue complète).
- Ajoutés à la v75 à la demande de Léo : nouveau symbole des commerces ; bilan des commerces chiffré sous la carte seulement s'il est positif, sinon « Commerces : voir le détail ».
- À faire quand c'est possible : comparer quelques trajets de la page à de vrais trajets chronométrés en voiture, à l'heure de pointe.

## État au 27 décembre 2026, après la v76

- Point 5 livré dans la v76, sous une forme plus simple que prévu : un état moyen de la ville par heure, de 6 h à 22 h. L'essai minute par minute sur toute la ville n'est pas assez fiable (`simulation_dynamique/essai_v3`).
- Pour reprendre le minute par minute : plans de feux réels, files pour tourner, et une journée de comptages par quart d'heure.
- Reste le point 7 (revue complète).

## État au 27 décembre 2026, après la v77

- Point 7 livré : revue complète dans la v77. Aucun chiffre publié ne change (recalcul complet identique à la v76). Bugs corrigés et mesures de vitesse : LISEZMOI de la v77.
- Les sept points de la liste sont livrés.
- La page est découpée dans `sources/page/`. Les noms de fichiers n'ont plus de numéro de version.
- Essai de Léo sur son téléphone, à l'horizontale, le 27 décembre 2026 : rien à signaler.
- Reste à faire : comparer quelques trajets à de vrais trajets chronométrés ; recaler la rue André Karman dès qu'un comptage existe.

## État au 27 décembre 2026, après la v78

- Demande de Léo : mettre en avant ce qui va dans le bon sens (moins de transit), garder les détails factuels. Livré dans la v78.
- Règle à garder pour les versions suivantes : une baisse n'est annoncée que si elle est nette, la marge reste à côté du chiffre, les contreparties restent à un clic (`sources/page/effets.js`, contrôle `sources/tests/effets.js`).
- Après un changement de plan, de rue ou de profil de la journée : relancer `sources/heures_tirages.js` (environ 25 min).
