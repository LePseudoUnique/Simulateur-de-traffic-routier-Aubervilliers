# Le trafic va-t-il d'abord sur les grands axes ?

> Mesures sur la v79. La confirmation sur la v80 est dans `../v80/confirmation_v80.md`.

27 décembre 2026. Mesures sur la v79, cinq tirages, heure de pointe, situation d'aujourd'hui. À refaire sur la v80 avec la correction du quai Adrien Agnés.

## Ce que le modèle fait déjà

- Capacité par voie et par heure : 1 150 voitures sur une avenue principale, 850 sur une route secondaire, 260 dans une rue résidentielle.
- À temps égal, un conducteur préfère l'avenue : une pénalité de 0,08 s'applique sur l'avenue et de 1,05 dans la rue résidentielle, avec un poids de 0,22. Une rue locale est aussi parcourue plus lentement que sa limite.

Source : `calcul/etude_circulation_aubervilliers_73.py` de la v79 (`CAP_PER_H`, `HWY_REDIRECTION_PENALTY`, `HIERARCHY_REDIRECTION_WEIGHT`, `lenteur`). Ces valeurs sont des réglages du modèle, pas des mesures locales.

## Ce qui manque

La règle de choix du plan (`regle_choix_du_plan.md`) regarde le transit et la durée. Elle ne regarde pas où va le trafic déplacé.

## Mesure (voitures × km par heure, v79)

| Plan | Hausses sur les axes | Hausses sur les collectrices | Hausses dans les petites rues | Part des hausses dans les petites rues | Bilan net des petites rues |
|---|---|---|---|---|---|
| 12 rues | 279 | 50 | 262 | 44 % | −185 (−6 %) |
| 13 rues | 211 | 54 | 286 | 52 % | −154 (−5 %) |

Les petites rues sont donc soulagées au total, mais environ la moitié des hausses tombe sur d'autres petites rues. Avec la correction du quai, les parts sont de 44 % et 53 %.

Rues les plus chargées, en voitures par heure :
- 12 rues : rue des Cités (89 à 183), rue Solférino (9 à 79), rue Emma Chenu (16 à 79).
- 13 rues : rue Paul Doumer (57 à 133), rue Emma Chenu (16 à 56), rue Camille Claudel (32 à 69).

## Critère proposé, écrit avant la recherche sur la v80

1. Le trafic total des petites rues doit baisser.
2. Aucune petite rue ne doit passer au-dessus de 4 000 véhicules par jour à cause du plan. Au-delà, le Cerema déconseille en général de mélanger vélos et voitures (https://www.bourgogne-franche-comte.developpement-durable.gouv.fr/IMG/pdf/ann3_recos_cerema_cle2b36ba.pdf).
3. Entre deux plans dont le gain sur le transit est comparable, compte tenu de l'incertitude, on garde celui qui a la plus petite part de hausses dans les petites rues.
4. Chaque petite rue nettement chargée est nommée : au moins 50 voitures par heure après, +20 voitures et +20 % (seuils déjà utilisés par la page).
