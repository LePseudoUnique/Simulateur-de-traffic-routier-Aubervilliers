# Une réponse pour toute la ville : la liste, les niveaux, la recherche (v85)

Ce fichier remplace `methode_recalcul.md` (le bouton « Actualiser » des versions précédentes).

## Le parcours (v104)

Le bandeau a deux parties.

1. **Votre scénario**, ce que vous décidez : ville et heure, projets, vos changements de rues. L'outil n'y touche jamais.
2. **Ce que l'outil suggère** : le niveau de changement (ou « Affiner » pour fixer soi-même les maximums), les rues suggérées, et un seul bouton. Il dit « Repenser les rues » si une recherche va partir, « Lancer le calcul » si seul votre scénario est simulé, « Demander des suggestions » si l'outil n'a encore rien le droit de proposer.

Une rue suggérée peut être gardée (elle passe alors dans votre scénario), inversée ou retirée. Ce qui est retiré n'est plus proposé, sauf si on l'autorise à nouveau. Chaque simulation est gardée tant que la page reste ouverte, pour revenir en arrière ou comparer.

### L'état des rues suggérées

| Étiquette | Sens |
|---|---|
| pré-suggestion | liste préparée à l'avance, cherchée pour la ville d'aujourd'hui, travaux compris, à l'heure de pointe (`regle_choix_du_plan.md`) |
| à repenser / à recalculer | votre scénario ou le niveau a changé depuis cette liste |
| en cours, 17 % | la recherche tourne |
| repensées : 7 changements | la liste a changé : rues nouvelles, retirées, sens changés, filtres et 20 km/h ajoutés ou retirés, par rapport à la liste d'avant le calcul |
| confirmées | la recherche est faite, rien de nettement mieux : la liste reste |
| rien trouvé | aucun des changements essayés n'apporte un gain net |
| non repensées | liste reçue par un lien, ou calcul arrêté ou fait sans recherche |

Une recherche ne change donc pas toujours la liste, et l'étiquette le dit. Code : `etatSug()` et `ecartListe()` dans `sources/page/reglages.js`.

## Les quatre niveaux

| Niveau | Trajets en ville, environ au plus | Rues proposées | Filtres | 20 km/h | Repère mesuré : transit / trajets |
|---|---|---|---|---|---|
| Léger | +1,5 % | 6 | 0 | non | -16,7 ± 6,5 / +1,2 ± 0,8 % |
| Modéré | +3 % | 12 | 0 | écoles | -21,2 ± 5,1 / +1,7 ± 0,8 % |
| Ambitieux | +8 % | 12 | 8 | toute la zone | -24,8 ± 4,6 / +4,6 ± 0,5 % |
| Très ambitieux | +20 % | 12 | 20 | toute la zone | -44,0 ± 5,9 / +19,2 ± 2,1 % |

Rues et filtres : maximums. Repères : données de la v83, ville d'aujourd'hui, heure de pointe, aucune rue imposée, 10 tirages ± écart type, pour un mélange type (colonne `repere` de `sources/niveaux.csv`, mesures dans `sources/niveaux_mesures.json`).

**D'où viennent les limites.** Aucune étude ne fixe ces seuils. Ce sont des choix de l'outil, tirés de ces mesures. La limite de « Léger » est le seuil de 1,5 % que l'outil utilisait déjà pour dire que les trajets s'allongent. Elle était de 1 % dans la maquette : avec les données de la v83, 6 rues seules coûtent déjà +1,2 %.

**Les niveaux se distinguent-ils ?** Oui dans ce contexte. Écart de transit entre deux niveaux voisins, tirage par tirage : -4,5 ± 2,9 points de Léger à Modéré, -3,6 ± 1,3 de Modéré à Ambitieux, -19,2 ± 7,3 d'Ambitieux à Très ambitieux, 10 tirages sur 10 à chaque fois. Avec une rue imposée ou un autre contexte, l'écart peut disparaître.

**La limite s'ajoute à ce que coûtent déjà les choix de l'utilisateur.** Elle est contrôlée sur une moyenne, avec 0,5 point de tolérance. La liste peut la dépasser si rien de mieux n'est trouvé : la page l'écrit alors.

## Ce que fait la recherche

1. Points de départ : la liste actuelle, les plans déjà étudiés, et rien.
2. Le mélange (filtres, 20 km/h) dans les limites du niveau, puis les sens uniques avec ce mélange.
3. Les filtres un par un : essai de retrait de chaque filtre proposé, puis jusqu'à 8 emplacements en plus, là où passe le plus de transit (petites rues, hors bus, grands axes et impasses, sans isoler de carrefour).
4. Choix sur 4 tirages de trajets, contrôle sur 6 autres. Jusqu'à trois mélanges proches vont au contrôle. À niveau égal, la liste ne change que si le gain est net sur ces 6 tirages, ou si elle est plus légère pour un résultat aussi bon : au moins 3 aménagements de moins, transit et trajets pas moins bons en moyenne (à 0,5 et 0,2 point près), et mieux notée dans au moins 5 tirages sur 6. Ces seuils sont des choix de l'outil. À résultat proche, moins d'aménagements est mieux : 0,25 point de transit par filtre ou par rue (choix de l'outil).
5. « Repenser les rues », sans rien changer d'autre, laisse de côté les mélanges et les emplacements déjà refusés dans le même cas, et essaie les suivants. Changer une rue, le niveau ou le contexte remet tout à zéro.

Rues jamais proposées en sens unique : bus, grands axes, impasses, rues trop circulées selon les comptages.

## Limites

- **Le résultat dépend du chemin.** La recherche peut manquer un meilleur plan, et passer par un autre niveau peut donner une autre réponse.
- **Le point de départ des filtres est le plan étudié.** Un ensemble tout neuf, qui ne marche qu'à plusieurs, peut échapper à la recherche.
- **« Vient du plan étudié »** veut dire : l'un des 35 emplacements de l'étude des filtres. **« Placé par l'outil »** : un autre emplacement. Aucun des deux ne dispense de vérifier sur place les accès et les secours.
- Le choix final se fait sur les 6 tirages de contrôle : un léger optimisme est possible.
- La recherche porte sur l'heure de pointe moyenne, même si un autre moment est affiché.
- « Voitures dans la ville » et « petites rues » viennent d'un seul tirage pour une proposition. Le report vers le vélo est une hypothèse.
- Les 35 filtres ensemble, ou un quartier de 13 filtres (rues des Cités, Sadi Carnot, André Karman), ne sont dans aucun niveau : ce quartier seul, ajouté aux 12 rues, allonge les trajets d'environ 40 %. Il reste dans « Affiner ».

## Faire évoluer

- **Changer un niveau** : `sources/niveaux.csv`, puis `construire.sh`.
- **Refaire les repères après un changement de données** : `bash sources/refaire_niveaux.sh` (environ 15 min), relire `niveaux.csv`, puis `construire.sh`.
- Code : `page/reglages.js` (parcours), `page/liste.js` (liste), `page/actualiser.js` et `optim.js` (recherche), `dosage.js` (mélange), `dose.py` et `niveaux.py` (données).
