# De la place pour des arbres : méthode (v95)

Quand une rue passe de double sens à sens unique, une partie de la chaussée ne sert plus aux voitures. L'onglet « Végétaliser » dit combien, et combien d'arbres pourraient y tenir. **C'est un nombre d'emplacements à étudier, pas un projet.**

## Le calcul

1. **Rues comptées.** Celles de la liste qui passent de double sens à sens unique. Une rue déjà à sens unique, dont le sens est inversé, ne libère rien. Une rue fermée par un filtre garde ses deux sens : elle n'est pas comptée.
2. **Largeur actuelle.** Lue sur la photo aérienne, entre les bordures ou les voitures garées.
3. **Place gagnée.** Largeur actuelle moins la largeur gardée pour rouler : 3, 3,5 (par défaut) ou 4 m. 4 m au moins si un bus passe.
4. **Arbres.** Tous les 2,5 m, le programme regarde si un arbre tient : bande assez large, façade assez loin, propriété privée à 2 m au moins, pas d'arbre existant trop près. Il choisit le côté de la rue qui en permet le plus.
5. **Stationnement.** Deux résultats : en gardant toutes les places, ou en remplaçant une file. Une file n'est remplacée que si elle fait gagner au moins un arbre pour 4 places.

## Les règles

| Arbre | Bande plantée | Tronc à la façade | Écart entre arbres | Houppier adulte |
|---|---|---|---|---|
| Petit | 1,5 m | 4 m | 8 m | 4 m |
| Moyen | 2 m | 5 m | 8 m | 7 m |
| Grand | 3 m | 6 m | 10 m | 8 m |

| Règle | Source ou nature |
|---|---|
| Façade à 4, 5 ou 6 m, limite de propriété à 2 m, ouverture de 1,5 m | [Plaine Commune, Plan Arbre 2030, annexe 3](https://plainecommune.fr/fileadmin/user_upload/Portail_Plaine_Commune/2_Projets/Plan_Arbre/Plan_Arbre_2030.pdf) |
| Bande et houppier selon la taille, écart minimum de 5, 8 ou 10 m | [Ville de Montpellier, distances de plantation](https://montpellier.fr/sites/default/files/2024-12/Distances-de-plantation-suivant-l-espace-aerien.pdf). La valeur retenue dans chaque tranche est un choix. |
| Écart d'au moins 8 m | Médiane des arbres d'alignement d'Aubervilliers : 7,7 m (1 735 arbres, fichier de Plaine Commune du 27/05/2026). Calcul : `sources/vegetal/ecart_arbres.py` |
| 3 m pour rouler | [SDIS de la Marne, voie engins](https://www.marne.gouv.fr/index.php/contenu/telechargement/39990/296176/file/Avis%20d%C3%A9favorable%20SDIS%20Annexe%20Fiche%20technique%2020%20-%20Voie%20engins.pdf). Règle à confirmer avec les pompiers de Paris. |
| 3,5 m et 4 m avec vélos en face ou bus, file de stationnement de 2 m | [Ville de Paris, guide des doubles sens cyclables](https://cdn.paris.fr/paris/2024/09/30/guide-amenagements-cyclables-partie-2-dsc-juin-2023-5TMK.pdf) |
| 634 mm de pluie par an | Paris-Montsouris 1991-2020, Météo-France, [citée par Wikipédia](https://en.wikipedia.org/wiki/Climate_of_Paris) |
| Rien à moins de 10 m d'un bout de tronçon | Hypothèse |
| 5 m par place de stationnement, un arbre pour 4 places au moins | Hypothèse et choix |

## Les données

- **Largeurs** : `calcul/largeurs_rues.csv`, 117 lectures à l'œil sur 93 tronçons, dont 72 lisibles. Photo IGN BD ORTHO à 20 cm, prise le 27 août 2024. Précision : 0,5 m, ou 1 m si la photo est peu lisible.
- **La largeur de la BD TOPO n'est pas utilisée** : elle vaut 4 m presque partout. Ce n'est pas une mesure.
- **Façades** : bâtiments de la BD TOPO. **Propriétés** : cadastre Etalab. **Arbres** : Plaine Commune (Licence Ouverte) et OpenStreetMap (ODbL).

## Les limites

- **Non connus** : réseaux enterrés, entrées de garage, éclairage, livraisons, terrasses, balcons. Ils peuvent supprimer une bonne part des emplacements.
- **Rues du Fort d'Aubervilliers** : en travaux sur la photo. À mesurer sur place. Le Cours du Fort n'est pas mesuré.
- **Une rue notée « À mesurer »** perd plus de la moitié de ses arbres si elle est un peu plus étroite que lu.
- **Avenue de la République** : non comptée. La voie libérée par le projet va aux bus et aux vélos.
- **La liste « Où un sens unique ferait le plus de place »** ne regarde que la place. L'effet sur le trafic reste à simuler, rue par rue.
- L'ombre additionne les houppiers adultes. Elle ne tient pas compte des bâtiments.

## Changer une donnée

- **Une largeur, ou une rue de plus** : une ligne dans `calcul/largeurs_rues.csv`, puis `python3 sources/vegetal/geometrie.py sources/donnees_page.json calcul sources/vegetal/geometrie.json` (il faut `shapely`, `pyproj` et internet), puis `sources/construire.sh`.
- **Une règle** : `calcul/regles_plantation.json`, puis `sources/construire.sh`.
- **Le calcul** : `sources/vegetal.js`. **L'affichage** : `sources/page/vegetal.js`, un bloc à part.
