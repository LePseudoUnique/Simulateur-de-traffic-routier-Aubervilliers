# Indicateurs de la v63

Tout vient du modèle de la v62, sauf les accidents. Ce sont de simples estimations : aucun chiffre ne mesure un effet réel.

## Définitions

- **Petites rues, collectrices, grands axes** : kilomètres parcourus par les voitures sur chaque type de rue de la ville. Depuis la v82, une évolution sur les grands axes n'est comptée ni comme un gain ni comme un défaut (`methode_types_de_rues.md`).
- **Transit, voitures dans la ville, durée des trajets** : indicateurs de la v62. Les moyennes recalculées sont les mêmes.
- **Bus** (v73) : durée de toutes les lignes de jour dans la ville. Avant la v73, seulement des Quatre-Chemins à la Mairie. Les bus passent les filtres.
- **Temps perdu** (v73) : attente aux feux et dans les bouchons, par trajet en voiture dans la ville.
- **Habitants** : part vivant dans un carreau INSEE de 200 m où le trafic alentour change d'au moins 10 %.
- **Écoles et crèches** : nombre où le trafic alentour change d'au moins 20 %.
- **Effet net** : au moins 8 tirages sur 10 dans le même sens, moyenne d'au moins 1 (en %, points ou établissements), et moyenne supérieure ou égale à l'écart type. Avec 5 tirages, il en faut 4.
- L'écart type mesure la variation entre tirages, pas toutes les erreurs du modèle.

## Ce qui est montré en premier (v78)

L'objectif du projet est de réduire le trafic de passage. La première page montre donc trois indicateurs, toujours les mêmes, quel que soit leur sens : transit de quartier, voitures dans la ville, voitures dans les petites rues.

- Une baisse n'est annoncée que si l'effet est net. La marge est toujours affichée.
- La part d'habitants avec moins de trafic n'est en première page que si elle dépasse la part avec plus. Sinon, elle passe dans les contreparties. Les deux parts sont toujours données ensemble.
- Une ligne « Contreparties » résume ce qui se dégrade nettement et ouvre le détail complet.
- La baisse des voitures dans la ville dépend en partie du report vers le vélo, qui est une hypothèse.

## Repères sur la sécurité

- Accidents : fichiers nationaux 2018-2025, 108 victimes sur 1 199 dans les rues prévues à 20 km/h.
- Londres : -35 % de blessés dans les quartiers à trafic limité (intervalle 29 à 40 %), -2 % sur les rues voisines (intervalle -5 à +2 %). Seul le résumé a été lu : https://researchonline.lshtm.ac.uk/id/eprint/4676732

## Écartés

Bruit, temps gagné : le modèle ne les soutient pas. Trajets passés au vélo : hypothèse du modèle.

Le CO2 et les accidents, écartés jusqu'à la v80, sont estimés depuis la v81 avec une règle d'annonce plus stricte : `methode_co2_accidents.md`.

## Origine des voitures

Données de la v62 (17 tirages). Aucune commune n'est comptée directement. Un trajet de passage a deux bouts, donc le total des parts dépasse 100 %. Sous 2 %, l'ordre des communes n'est pas sûr.
