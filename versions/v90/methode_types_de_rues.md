# Les grands axes d'abord (v82)

Demande de Léo du 27 décembre 2026 : le trafic doit aller sur les grands axes avant les rues de quartier, car une avenue supporte bien mieux d'être chargée qu'une petite rue. L'outil le dit maintenant, et montre si le plan affiché va dans ce sens.

## Les trois types

| Type | Définition | Longueur  | Capacité dans le modèle, par sens, rue à double sens |
|---|---|---|---|
| Grands axes | rues classées « grand axe » dans le modèle, hors A86 | 17 km | 850 voitures par heure |
| Rues collectrices | relient un quartier à un grand axe | 6 km | 600 |
| Petites rues | toutes les autres | 48 km | 300 |

Capacité : valeur du milieu, pondérée par la longueur, avant l'effet des feux. Celles des rues locales viennent de MATSim (600 voitures par heure et par voie). Le partage en deux d'une rue étroite à double sens est une hypothèse. Source et détail : `methode_feux.md` et l'onglet « Sources ».

Quand une rue est pleine, le modèle y fait rouler environ 4,6 fois plus lentement si elle est petite, et 1,9 fois sur un grand axe, hors feux. La page recalcule ces nombres à partir de ses propres réglages.

## Où c'est affiché

- Première page : l'évolution sur les grands axes et les rues collectrices, sous celle des petites rues. Sur téléphone, faute de place, elle est dans « Voir le détail ».
- « Voir le détail », partie « Où roulent les voitures » : kilomètres avant et après, %, marge, et une phrase qui dit si le plan va dans le sens du principe.
- Fiche imprimée et onglet « Guide ».

La phrase dépend seulement des effets nets (même règle que partout). Petites rues en baisse nette : le principe est respecté. En hausse nette : c'est contraire au principe. Sinon : le principe n'est pas atteint.

**Une hausse sur les grands axes n'est plus comptée comme un défaut** dans « Gains et contreparties ». Elle est affichée à part. Elle a quand même un coût pour ceux qui y habitent, et la page le dit.

Le choix des plans, lui, ne change pas ici.

## Les pourcentages

Chaque « de X à Y voitures » a son %. Un astérisque prévient quand la rue avait moins de 50 voitures par heure au départ, car le % y grossit vite. Sous 5 voitures, aucun % : « presque vide avant ».

Contrôle : `sources/tests/types.js`.
