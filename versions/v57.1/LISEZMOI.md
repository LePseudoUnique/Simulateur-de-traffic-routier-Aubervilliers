# Simulateur d'Aubervilliers, version 57.1

Elle remplace la v57, qui reste telle quelle dans son dossier. La v56 n'a pas été modifiée.

## Corrigé depuis la v57

- Du trafic qui longe la commune par la RN 2 était retiré par erreur avant la simulation finale.
- Les volumes « Modèle » de la carte et de `ajustement_comptages_57.csv` sont maintenant ceux de la simulation finale, et non d'une étape intermédiaire.

## Lancer

- Ouvrir `carte_comparative.html` dans un navigateur suffit pour voir le résultat.
- Pour tout recalculer : `python3 etude_circulation_aubervilliers_57_1.py` (environ 20 minutes), ou avec `--rapide` pour sauter les tirages multiples et l'analyse de sensibilité.
- Options nouvelles : `--sans-flux-regionaux` (ancien trafic de passage), `--part-gps 0.4`, `--detour-max 1.3`, `--avec-travaux` (rues fermées par le chantier de la ligne 15).

## Ce qui change

1. Le trafic de passage vient des trajets domicile-travail en voiture entre communes (INSEE, RP2023) et des accès à Roissy (emplois et passagers), au lieu d'un volume unique réglé à la main.
2. Ce trafic est ajusté sur 6 comptages réels par sens (RD 20, RN 2, RD 27) et 35 volumes de l'étude Systra de la Ville. Un comptage réel pèse trois fois plus.
3. Chaque chiffre porte une couleur de fiabilité : vert (comptage réel fiable), orange (source solide mais indirecte), rouge (estimation).
4. L'état de référence est celui d'avant le chantier de la ligne 15, car tous les comptages datent d'avant la fermeture du centre de l'avenue de la République.
5. Le trafic régional n'est plus compté deux fois sur l'A1, l'A86 et le périphérique. La vitesse du périphérique est calée sur la moyenne mesurée en 2024.
6. Le comptage de l'avenue de la République est replacé sur l'avenue, et le canal Saint-Denis suit son tracé OpenStreetMap.

## Effet sur les scénarios (heure de pointe, moyenne de 5 tirages)

| Transit dans les petites rues | v56 | v57.1 |
|---|---|---|
| S1 | -29 % (± 28) | +3 % (± 12) |
| S2 | -33 % (± 21) | +10 % (± 14) |
| S3 | -60 % (± 12) | -19 % (± 19) |

- Cause principale pour S2 : le programme pose deux filtres sur la rue Charles Tillon, et le trafic se reporte sur les rues voisines (Édouard-Vaillant, Arthur-Rimbaud, Anna-Coleman-Ladd, Hélène-Cochennec).
- Sans filtre sur les rues collectrices, les 4 tirages testés donnent entre -4 et -36 %, soit -18 % en moyenne. Ces tests sont fragiles : avec 30 itérations de calcul au lieu de 10, le tirage principal passe de -7 à +2 %.
- Le niveau même du transit dans les petites rues n'est pas connu : il varie de 1 à 6 selon le tirage, et aucun comptage n'y a été trouvé.
- Résultat stable : S2 retire environ 2,5 % des véhicules dans la commune (± 1).

## Limites à connaître

- Part de conducteurs guidés par GPS : 40 %, hypothèse. Aucune mesure publique trouvée.
- Volumes Systra : lus sur l'image de la carte, à 20 % près. Conversion de l'heure de pointe vers la journée calée sur la RN 2.
- Position exacte du comptage RD 20 : déduite du libellé « station-service ».
- Vitesses de l'A1 et de l'A86 : supposées comparables à celle du périphérique, faute de chiffre publié.
- L'avenue de la République vers les Quatre-Chemins est sous-estimée de moitié, et les 35 volumes Systra de 41 % au total.

## Fichiers de données ajoutés

| Fichier | Contenu |
|---|---|
| `flux_regionaux_57.csv` | flux de voitures entre communes et vers Roissy, par points d'entrée et de sortie |
| `comptages_drieat_57.csv` | comptages publics de l'État retenus autour de la commune |
| `trafics_systra_57.csv` | volumes lus sur les cartes de l'étude Systra (`cible` = 1 si utilisé pour l'ajustement) |
| `medianes_comptages_type_voie_57.csv` | repères par type de rue quand aucun comptage n'existe |
| `ajustement_comptages_57.csv` | compté, simulé, écart et contrôle « axe caché » |

## Sources

- Comptages de l'État : https://www.data.gouv.fr/datasets/trafic-routier-moyen-journalier-des-vehicules-legers-et-poids-lourds-en-ile-de-france-2022-2024-1
- Trajets domicile-travail : https://www.insee.fr/fr/statistiques/9004795
- Accès à Roissy : https://www.institutparisregion.fr/fileadmin/NewEtudes/000pack2/Etude_2371/NR_854_web.pdf
- Vitesse du périphérique : https://cdn.paris.fr/paris/2025/12/12/paris_ra2024-circulation-6-pages-09-12-copie-A1xD.pdf
- Étude Systra pour la Ville d'Aubervilliers, 2022 à 2024 (fournie par Léo)
- Réseau : OpenStreetMap
