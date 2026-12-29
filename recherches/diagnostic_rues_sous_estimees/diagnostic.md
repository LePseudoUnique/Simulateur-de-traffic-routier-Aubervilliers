# Rues sous-estimées dans un seul sens : cause, gain et effet sur les plans

> Mesures sur la v79. La confirmation sur la v80 est dans `v80/confirmation_v80.md`.

Diagnostic du 27 décembre 2026, fait sur la v79. À confirmer sur la v80, qui n'est pas encore livrée. Aucune version n'a été modifiée et aucune nouvelle version n'est livrée.

## En bref

1. **Le quai Adrien Agnés est un vrai défaut du modèle.** Le modèle le traite comme une petite rue. La correction est simple et le trafic simulé y passe de 1 715 à 4 520 véhicules par jour vers le sud, pour 7 200 lus chez Systra.
2. **La rue et le pont du Landy vers l'est, et la rue Charles Tillon, ne sont pas de bons repères.** Sur la carte de Systra, ce trafic s'arrête net au milieu d'une rue. C'est très probablement un effet de leur propre modèle, et la carte des comptages de Systra n'en montre aucun sur le pont du Landy ni rue Charles Tillon. Il ne faut pas forcer notre modèle à les atteindre.
3. **La conclusion sur les plans ne change pas.** Avec la correction, les 12 et les 13 rues réduisent toujours le transit dans les quartiers, à peu près autant qu'avant. En revanche, la correction n'améliore que peu les autres rues.
4. **Tout n'est pas expliqué.** Il reste un écart sur la rue Heurtault et la rue de Crèvecœur.

## Causes trouvées, rue par rue

| Rue et sens | Modèle v79 | Lecture Systra | Cause | Certitude |
|---|---|---|---|---|
| Quai Adrien Agnés, sud | 1 253 | 7 200 | Classé « tertiary » dans OpenStreetMap, donc 600 véh/h et un trajet pénalisé. Les barres de Systra impliquent environ 900 à 1 260 véh/h. Le quai Lucien Lefranc, qui le prolonge, est classé « secondary ». | Forte |
| Rue du Landy, est | 1 676 | 9 000 | Le flux de Systra tourne entièrement dans la rue du Port et s'y arrête au milieu. | Bonne, pas prouvée |
| Pont du Landy, est | 2 580 | 8 800 | Même flux que la ligne précédente. | Bonne, pas prouvée |
| Rue Charles Tillon, nord | 814 | 3 700 | La barre de Systra commence et finit en pleine rue. Les valeurs du soir des deux sens semblent aussi inversées dans notre relevé (340 au nord, 190 au sud). | Bonne, pas prouvée |
| Bd Félix Faure, nord-ouest | 2 782 | 7 300 | Une partie du flux (environ 380 véh/h le matin) apparaît d'un coup à un carrefour. Le reste n'est pas expliqué. | Partielle |
| Rue de Crèvecœur, est | 632 | 3 300 | Pas trouvée. Juste à l'est, là où Systra a compté, sa barre est très fine : le modèle peut avoir raison à cet endroit. | Faible |

Sources : étude Systra, `sources_rd20/systra_elements_diagnostic_technique.pdf`, page 4 (lieux des comptages), page 9 (pointe du matin), page 10 (pointe du soir). Les valeurs Systra sont lues sur ces cartes, pas fournies en tableau.

**Un sens de circulation manquant.** La rue du Landy, entre la rue du Port et la rue Heurtault, est à sens unique vers l'est dans notre réseau. C'était un sens provisoire de travaux. OpenStreetMap indique le double sens rétabli, avec la mention « vérifié » le 22 décembre 2026 (https://www.openstreetmap.org/way/23652155/history). L'effet sur les volumes est faible, mais le plan de la ville doit être juste.

## Ce que j'ai écarté

- **Le poids des vrais comptages.** Ils pèsent déjà 3 fois plus que les lectures de la carte Systra.
- **La limite du réglage.** Sur ces rues, 98 à 99 % du trafic est déjà au maximum autorisé (deux fois la demande de départ). Desserrer cette limite reviendrait à forcer le modèle.
- **Les capacités des autres axes.** Les ramener aux valeurs de Systra n'améliore pas les points de contrôle et dégrade la RN 2.
- **L'hypothèse de Gemini (A86 et Pleyel).** Rien ici ne la confirme, mais je n'ai pas étudié en détail les entrées et sorties de la ville. Elle reste possible pour les écarts non expliqués.

## Correction proposée

1. Quai Adrien Agnés : même catégorie que le quai Lucien Lefranc (35 km/h, 850 véh/h par voie).
2. Rue du Landy, entre la rue du Port et la rue Heurtault : double sens.
3. Réglage : ne plus viser le Landy vers l'est (2 points), Charles Tillon (2 points) et Félix Faure vers le nord-ouest (1 point). Ces points restent affichés dans la comparaison, avec la raison.

Dans la nouvelle version, ces trois corrections iront dans un tableau modifiable (rue, valeur, source, date), pas dans le code.

## Gain mesuré

Cinq tirages, avant et après, avec le même calcul.

| Points comparés | Écart médian, v79 | Avec correction | GEH moyen, v79 | Avec correction |
|---|---|---|---|---|
| Quai Adrien Agnés vers le sud, 7 200 (véh/j simulés) | 1 715 | 4 520 | | |
| 6 vrais comptages | 6,0 % | 8,5 % | 2,1 | 2,2 |
| 29 lectures Systra utilisées au réglage | 24,1 % | 20,1 % | 5,6 | 4,5 |
| 39 lectures Systra gardées comme contrôle | 27,2 % | 28,1 % | 7,0 | 6,5 |
| 10 lectures douteuses ou près d'une coupure de la carte | 62,4 % | 67,5 % | 14,7 | 15,3 |

Le gain est donc net sur le quai et modeste ailleurs. Sur les points de contrôle, le GEH moyen baisse un peu mais l'écart médian ne s'améliore pas. Les vrais comptages sont très légèrement moins bien suivis. Les 10 lectures douteuses sont plus loin qu'avant, ce qui est attendu puisqu'une partie n'est plus visée.

Le modèle devient aussi plus stable sur le quai : d'un tirage à l'autre, il allait de 762 à 3 703 véhicules par jour, il va maintenant de 4 226 à 4 931. La v79 affiche 1 253 pour ce point ; la moyenne de mes cinq tirages est 1 715.

GEH : mesure d'écart habituelle entre trafic simulé et compté. Plus il est bas, mieux c'est ; moins de 5 est jugé bon.

**Test à l'aveugle.** J'ai refait le réglage en lui cachant toutes les lectures des deux quais (un tirage). Le quai Adrien Agnés vers le sud passe quand même de 769 à 4 356 véhicules par jour. Le gain vient donc de la correction de la rue, pas d'un forçage.

**Limite.** Le quai reste sous la lecture de Systra (7 200). Cette lecture vient elle-même d'un modèle, calé en partie sur un comptage de janvier 2022.

## Effet sur les plans, à l'heure de pointe

Cinq tirages, 50 passages, même moteur que la page. Mon calcul redonne exactement les résultats publiés de la v79 avant correction.

| Situation et plan | Transit dans les quartiers, v79 | Avec correction | Durée des trajets, v79 | Avec correction |
|---|---|---|---|---|
| Aujourd'hui, 12 rues | −16,9 % ± 7,3 | −20,0 % ± 6,0 | +1,0 % | +0,2 % |
| Aujourd'hui, 13 rues | −13,2 % ± 5,3 | −14,4 % ± 4,9 | −0,3 % | −0,8 % |
| Traversée rouverte, 12 rues | −19,0 % ± 10,4 | −22,0 % ± 9,9 | +1,3 % | +0,7 % |
| Traversée rouverte, 13 rues | −16,2 % ± 7,8 | −17,7 % ± 7,6 | −0,2 % | −0,4 % |
| Chantier seul, sans plan | +22,2 % ± 10,4 | +12,5 % ± 7,6 | +3,7 % | +4,4 % |

Les différences avant et après sont plus petites que la marge d'incertitude. Le chiffre qui bouge le plus est l'effet du chantier seul sur le transit, qui baisse de près de moitié.

**Hors pointe.** Les chiffres bougent davantage et restent très incertains. Aujourd'hui, 12 rues : −4,1 % ± 7,2 devient −2,3 % ± 10,1. Aujourd'hui, 13 rues : −6,3 % ± 6,8 devient −12,0 % ± 4,1.

**Pastilles de la page.** Pour les 12 rues aujourd'hui, le critère « transit dans les quartiers » passe d'incertain à atteint, et le critère « transit à travers la ville » passe d'incertain à non atteint.

**Si l'on continue de viser les points douteux** (corrections 1 et 2 seulement), les résultats sont proches : −18,4 % ± 7,2 pour les 12 rues et −12,8 % ± 5,0 pour les 13 rues. La conclusion ne dépend donc pas du choix de retirer ces points.

## Ce qui reste à faire

- Refaire ces mesures sur la v80, qui change la part de l'heure de pointe (7 % au lieu de 8,5 %).
- Corriger dans le relevé Systra le sens du boulevard de la Commanderie : noté nord-ouest alors que la grande barre est du côté sud-est. Ce point ne sert pas au réglage.
- Chercher la cause des écarts de la rue Heurtault (environ 900 contre 6 900) et de la rue de Crèvecœur vers l'ouest (environ 3 200 contre 8 700). Un vrai comptage directionnel sur le quai, le Landy et Heurtault trancherait.

## Refaire le calcul

Les programmes d'essai sont dans `scripts/`, les résultats dans `essais_v79/`. Ils lisent une copie de la v79 et n'écrivent dans aucune version.
