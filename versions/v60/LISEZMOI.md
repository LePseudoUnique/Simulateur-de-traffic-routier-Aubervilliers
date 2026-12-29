# Simulateur d'Aubervilliers, version 60

La v59, plus l'effet estimé sur les commerces. Aucune version précédente n'a été modifiée. Ouvrir `simulateur_v60.html` dans un navigateur. Le fichier est autonome.

## Ce qui change par rapport à la v59

- Vue « Commerces » sur la carte : 837 commerces, rues plus calmes, plus chargées ou incertaines, et fourchette de variation des ventes en %.
- Quatrième chiffre du récap : variation des ventes pour toute la ville, pondérée par la taille estimée des commerces.
- Réglage « Ventes prises à d'autres rues de la ville » dans la légende (50 % par défaut).
- Fiche de rue et onglet « Commerces » : détail rue par rue, études, hypothèses.

Le moteur de trafic est celui de la v59. Les trois autres chiffres du récap sont identiques sur les 6 combinaisons comparées.

## Résultats, moyenne de 5 tirages

| Aménagement | Heure de pointe | Heures creuses |
|---|---|---|
| Rues en sens unique | −0,1 à 0 % | 0 % |
| Filtres modaux | −0,1 à +0,1 % | 0 % |
| Filtres et 20 km/h | −0,3 à +0,2 % | −0,1 à +0,1 % |

Projet avenue de la République seul, heure de pointe, un seul tirage : −0,4 à +0,3 %.

Du cas prudent au cas optimiste. Le cas central est proche de 0.

## Limites

- Simple estimation. Aucune donnée de ventes d'Aubervilliers n'est utilisée.
- Les pertes possibles des rues plus chargées ne sont pas dans le total.
- Boutiques sans salarié et marchés absents.
- Celles de la v59 restent valables.

Détail et liens : `methode_et_sources.md`.

## Reconstruire la page

Dans `sources/` : `python3 assemble.py donnees_v60.json moteur_v59.js simulateur_v60.html`.
`tirages/` contient les trajets des tirages 2 à 5 et le patch du script v58 qui les a extraits. `prepare_commerces.py` part de la base Sirene (non fournie, car elle contient des identifiants d'entreprises).
