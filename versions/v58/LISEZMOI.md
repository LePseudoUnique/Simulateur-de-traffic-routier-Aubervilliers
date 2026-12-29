# Simulateur d'Aubervilliers, version 58

Construite à partir de la v57.1. Les versions 56, 57 et 57.1 n'ont pas été modifiées.

## Lancer

- Ouvrir `carte_comparative.html` dans un navigateur.
- Tout recalculer : `python3 etude_circulation_aubervilliers_58.py` (environ 30 minutes). `--rapide` saute les tirages multiples et l'analyse de stabilité.
- `--niveau-velo prudent|central|optimiste` choisit le niveau des résultats principaux (central par défaut).

## Ce qui change

1. **Temps à trajets identiques.** Les temps moyens comparent les mêmes trajets qu'à l'état actuel. Avant, la moyenne ne portait que sur les voitures restantes : elle baissait quand les trajets longs passaient au vélo, sans que personne ne roule plus vite. Les verdicts et le report de dissuasion utilisent le nouveau temps.
2. **Trois niveaux de report vers le vélo et la trottinette**, calculés sur les mêmes tirages, avec un sélecteur dans la page.
3. La fabrication de la page est plus rapide, avec un résultat identique.

| Cible, trajets voiture internes courts | Prudent | Central | Optimiste |
|---|---|---|---|
| S1 | 3,9 % | 6,4 % | 9 % |
| S2 | 6 % | 10 % | 14 % |
| S3 | 6 % | 10 % | 19 % |

- Prudent : proche de l'étude de Lambeth à Londres (-6,4 % de km en voiture, forte incertitude).
- Central et optimiste : hypothèses au-dessus de cette mesure, appuyées sur le contexte local. L'optimiste reprend les valeurs des versions 46 à 57.
- S1 suit les proportions de S2. S3 est égal à S2 en prudent et en central, faute d'étude chiffrant l'effet du seul 20 km/h.

## Résultats en heure de pointe, moyenne de 5 tirages

| | Temps interne (prudent / central / optimiste) | Voitures en ville | Transit dans les quartiers |
|---|---|---|---|
| S1 | +4,3 / +4,0 / +3,5 % | -1,3 / -1,8 / -2,3 % | +2,2 / +3,4 / +2,8 % |
| S2 | +4,1 / +3,5 / +3,0 % | -1,2 / -2,0 / -2,6 % | +9,3 / +9,6 / +9,9 % |
| S3 | +8,9 / +7,8 / +6,9 % | -2,3 / -3,2 / -4,6 % | -21,2 / -23,5 / -22,9 % |

Aucun scénario ne valide tous ses critères, quel que soit le niveau. Les écarts entre niveaux sont plus petits que la variation d'un tirage à l'autre.

## Limites

- Celles de la v57.1 restent valables, dont l'effet de S2 sur les quartiers, lié à l'emplacement des filtres.
- L'analyse de stabilité ne porte que sur le tirage principal et le niveau central.
- La fourchette sur 5 tirages ne vaut que sans Ligne 15, sans projet République et sans aménagement manuel.

## Fichiers

- `fourchette_report_modal.csv` : tous les résultats par niveau, avec l'ancien mode de calcul du temps pour comparaison.
- Dans `resultats_scenarios.csv`, trois colonnes nouvelles : `niveau_report_velo`, `ecart_interne_ancienne_methode_pct`, `trajets_internes_retires_pct`.
