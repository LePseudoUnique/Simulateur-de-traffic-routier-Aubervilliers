# La part de l'heure de pointe (v80)

**Note v83.** La part de 7 % ne change pas. Le réseau a été corrigé et le réglage refait (`methode_corrections_rues.md`) : les résultats ci-dessous sont ceux de la v80, les nouveaux sont dans `LISEZMOI.md` et dans la note v83 de `regle_choix_du_plan.md`. Avec 6 % de la journée dans l'heure de pointe, les 12 rues font baisser le transit de 20 % ± 7 ; avec 8,5 %, de 21 % ± 7.

## En bref

Les comptages publiés sont des totaux par jour. Le modèle, lui, calcule une heure de pointe. Il faut donc dire quelle part de la journée passe pendant cette heure.

- Jusqu'à la v79, le modèle prenait **8,5 %**, sans source.
- La v80 prend **7 %**, d'après deux avenues d'Aubervilliers.
- Le réglage sur les comptages et tous les résultats ont été refaits.

## D'où viennent les 7 %

« Heure de pointe » veut dire ici la moyenne de 8 h à 9 h et de 17 h à 18 h, comme dans l'étude Systra.

| Lieu | Par heure (Systra) | Par jour (comptage) | Part |
|---|---|---|---|
| Avenue Jean Jaurès | 1 335 | 19 237 (DRIEAT, 2024) | 6,9 % |
| Avenue de la République | 790 | 11 900 (Département, octobre 2022) | 6,6 % |
| Les deux ensemble | 2 125 | 31 137 | 6,8 % |
| Paris, à moins de 3 km, mêmes heures | 55 séries de comptages | les mêmes séries | 5,3 % (médiane) |
| Paris, heure la plus chargée du jour | 55 séries | les mêmes séries | 6,2 % (médiane) |

Trois réserves :

- **Les volumes par heure de Systra viennent d'un modèle**, réglé sur 50 comptages et lu sur ses cartes à 20 % près. Ce ne sont pas des comptages.
- **Par sens, l'avenue de la République donne 7,7 % et 5,9 %** : deux avenues ne font pas une moyenne solide.
- **Paris donne moins.** La vraie part peut être de 6 %. Les résultats ont donc aussi été refaits avec 6 %, voir plus bas.

Aucune source locale ne donne 8,5 %. La valeur de 7 % est retenue parce qu'elle vient d'Aubervilliers, pas parce qu'elle donne de meilleures notes. Les points gardés à part n'ont pas servi à la choisir.

## Ce qui a été refait

1. **Les comptages par jour** deviennent des trafics par heure avec 7 %.
2. **Le trafic local** suit la même part. Le nombre de trajets par jour ne change pas (98 400). Il en passe moins pendant l'heure de pointe : environ 6 900 par heure au lieu de 8 400.
3. **Le réglage des trajets** sur les comptages, pour les 17 tirages.
4. **Le retard relevé sur les bus**, multiplié par 1,46. Les horaires de bus, eux, n'ont pas changé. Avec moins de voitures, il faut un retard plus fort par voiture pour retrouver les mêmes durées. Ce retard compte dans les durées affichées, pas dans le choix de la route.
5. **Tous les résultats publiés**, les 11 jeux d'hypothèses, la journée heure par heure et les notes.

N'ont pas changé : le programme de calcul (`moteur.js`, `etats.js`), les plans, les rues, le partage du vert aux feux (il dépend des proportions entre rues, pas du total) et le profil de la journée.

## Est-ce que le modèle colle mieux aux comptages ?

| Contrôle | v79 | v80 |
|---|---|---|
| 6 comptages réels, utilisés pour le réglage : écart moyen | 9,9 % | 9,7 % |
| Les mêmes : bonnes notes | 3 sur 6 | 6 sur 6 |
| **13 points cachés : écart médian** (visé : 25 % au plus) | 35,1 % | **20,2 %** |
| **6 comptages réels cachés : écart moyen** | 32,5 % | **40,8 %** |
| 6 comptages réels cachés : bonnes notes | 1 sur 6 | 2 sur 6 |
| 35 points Systra du réglage : bonnes notes | 18 | 18 |
| 43 points Systra non utilisés : bonnes notes | 14 | 18 |
| 6 temps de trajet relevés sur Google Maps par Systra | 5 dans la fourchette | 5 dans la fourchette |

**Le progrès est réel mais partiel.** Quand on cache une route, l'écart typique baisse et passe sous l'objectif. Mais l'écart moyen sur les vrais comptages cachés augmente : l'avenue de la Division Leclerc vers le nord-ouest est devinée au double de son trafic (+112 %, contre +61 % en v79). Une partie du gain sur les notes vient aussi de ce que la note et le réglage utilisent maintenant la même part : c'est attendu, pas une preuve.

## Avant / après

Heure de pointe, moyenne de 5 tirages ± écart type. « Net » : l'effet va dans le même sens dans au moins 8 tirages sur 10 et dépasse sa marge.

| Ville d'aujourd'hui | v79 | v80 |
|---|---|---|
| Voitures en circulation dans la ville, par heure | 9 700 | 8 050 |
| Durée moyenne d'un trajet en ville | 6 min 55 s | 6 min 39 s |
| **12 rues : transit de quartier** | -17 % ± 7 | **-17 % ± 8** (net) |
| 12 rues : durée des trajets | +1,0 % ± 0,5 | +1,0 % ± 0,3 |
| 12 rues : durée des bus | +0,6 % ± 0,4 | +0,7 % ± 0,9 |
| 12 rues : rue des Cités, voitures par heure | 89 à 183 | 69 à 138 |
| 12 rues + boucle Karman : transit | -18 % ± 8 | -19 % ± 8 (net) |
| 12 rues + boucle Karman : durée | +2,3 % ± 1,0 | +1,9 % ± 0,5 |
| 13 rues : transit | -13 % ± 5 | -11 % ± 10 (net de justesse) |
| 35 filtres : transit, durée | -34 % ± 23, +46 % | -32 % ± 18, +49 % |
| **15 filtres : transit** | -8 % ± 8 (net) | **-5 % ± 5 (pas net)** |

| Autres situations | v79 | v80 |
|---|---|---|
| **Effet du chantier** sur le transit de quartier | +22 % ± 10 | **+40 % ± 12** |
| Effet du chantier sur la durée | +3,7 % ± 0,7 | +2,6 % ± 1,1 |
| Fermeture définitive sans plan : transit | +18 % ± 9 | **+42 % ± 10** |
| **Fermeture définitive avec les 12 rues** : transit | -1 % ± 7 (pas net) | **+13 % ± 8 (hausse nette)** |
| Fermeture définitive avec les 12 rues : durée | +6,2 % ± 1,3 | +5,4 % ± 1,6 |
| Traversée rouverte avec les 12 rues : transit | -19 % ± 10 | -12 % ± 7 (net) |
| Traversée rouverte avec les 12 rues : durée | +1,3 % ± 0,5 | +1,9 % ± 0,5 |
| Traversée rouverte, projet République : transit | +13 % ± 4 | +21 % ± 8 |

La fermeture définitive et le chantier sont comparés à la traversée rouverte.

**Pourquoi le chantier pèse plus lourd.** Avant le chantier, il y a maintenant moins de transit dans les petites rues (117 km parcourus par heure contre 148). Les voitures déviées s'ajoutent à un trafic plus faible : en kilomètres, la hausse passe de 33 à 46.

## Le plan de 12 rues reste-t-il le meilleur ?

**Dans la ville d'aujourd'hui, oui.** Dans les 11 jeux d'hypothèses, elles font baisser le transit de 13 à 20 %, pour 0,5 à 1,7 % de durée en plus. Avec 6 % de la journée dans l'heure de pointe au lieu de 7 %, la baisse est de 13 % ± 9 ; avec 8,5 %, de 16 % ± 8. Sur 12 autres tirages, qui avaient servi à choisir le plan : -19 % ± 6. La baisse dépasse toujours sa marge, mais parfois de peu. Les plans à filtres sont plus sensibles : les 15 filtres font entre -2 % et -10 %.

**La page affiche pourtant « Résultat fragile, il tient dans 0 % des 11 jeux ».** Ce verdict demande que les trois objectifs du projet soient atteints à la fois : au moins 15 % de transit en moins dans les rues de quartier (atteint dans 8 jeux sur 11), des durées tenues (10 sur 11) et moins de voitures ou de transit dans toute la ville (1 sur 11). C'est ce dernier qui bloque, souvent de peu : -1,9 % de voitures pour -2 % demandés. En v79, les trois étaient atteints dans 1 jeu sur 9. La direction de l'effet est donc solide, l'atteinte de tous les objectifs ne l'est pas.

**Si la traversée reste fermée pour toujours, non : il ne suffit plus.** Sans plan, le transit monte de 42 % ± 10 (36 % ± 14 sur les 12 autres tirages, en hausse dans les 17). Les 12 rues évitent plus de la moitié de cette hausse, dans 16 tirages sur 17, mais il reste +13 % ± 8. Sur les 12 autres tirages, la moyenne est presque la même (+12 %) avec une marge plus large (± 18) : le sens est probable, le chiffre exact ne l'est pas. Les deux autres plans ne font pas mieux de façon nette (+11 % ± 11 avec la boucle Karman, +19 % ± 10 pour les 13 rues). Le plan par défaut n'a pas été changé. Chercher un plan fait pour cette situation est une étude à part, à lancer si Léo le souhaite.

## Changer cette valeur

1. Modifier la ligne `part_pointe` de `calcul/reglages_note.csv`. La même valeur sert au réglage et aux notes.
2. Relancer `calcul/etude_circulation_aubervilliers_83.py --coeurs 4` (30 à 40 minutes), refaire les tirages (`preparation/part_pointe/LISEZMOI.md`), puis `sources/refaire_donnees.sh` et `sources/construire.sh`.
3. `construire.sh` s'arrête si le trafic local du calcul ne correspond pas à la part écrite dans le fichier.

**Ce qui réglerait la question** : un comptage heure par heure sur une semaine, dans deux ou trois rues d'Aubervilliers. La mairie, le Département ou la DRIEAT peuvent en avoir un.

## Sources

- Systra pour le Département, éléments de diagnostic technique : volumes 8 h-9 h et 17 h-18 h, temps de trajet
- Département, réunion publique du 25 mars 2025, p. 7 : avenue de la République, octobre 2022
- DRIEAT, trafic moyen journalier 2022-2024 : https://www.data.gouv.fr/datasets/trafic-routier-moyen-journalier-des-vehicules-legers-et-poids-lourds-en-ile-de-france-2022-2024-1
- Ville de Paris, comptages permanents, licence ODbL : https://opendata.paris.fr/explore/dataset/comptages-routiers-permanents/
- Île-de-France Mobilités, horaires de bus : https://prim.iledefrance-mobilites.fr/
