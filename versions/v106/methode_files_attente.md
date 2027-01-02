# Les files d'attente aux feux (v69)

**Note v73.** Cette page décrit la v69. Depuis la v73, chaque feu a son propre partage du vert, et les chiffres ci-dessous ont changé : voir `methode_feux.md` pour les feux, et le tableau « Solidité » de la page pour l'effet des réglages.

**Note v80.** Le trafic de l'heure de pointe a baissé (`methode_heure_de_pointe.md`). Le retard relevé sur les bus est donc multiplié par 1,46, pour garder le même accord avec les horaires qu'en v79. Scripts : `preparation/part_pointe/`.

**Note v83.** Le réseau est corrigé, sans nouveau réglage de ce retard : l'accord avec les horaires de bus reste presque le même (corrélation 0,96, écart moyen 12,6 secondes par kilomètre, contre 12,1 en v80).

## Le problème

Jusqu'à la v68, un feu coûtait 12 secondes, quel que soit le trafic. Comparé aux horaires de bus, le simulateur comptait 69 secondes de retard par kilomètre en pointe, contre 118 pour les bus. En journée : 27 contre 97.

## Ce que calcule la v69

1. **Attente au feu.** Elle augmente avec le trafic : attente normale du feu rouge, puis file qui s'allonge quand il arrive plus de voitures que le feu n'en laisse passer. La formule est inspirée de celle du Highway Capacity Manual, le manuel américain de référence.
2. **Débordement.** Quand la file est plus longue que la rue (6,5 m par voiture), elle bloque une partie du carrefour précédent.
3. **Retard relevé sur les bus.** L'écart qui reste avec les horaires est ajouté à la durée, rue par rue, en proportion du trafic. Il n'est pas utilisé pour choisir la route, afin de garder l'accord avec les comptages.
4. **Trafic en journée.** Il passe de 48 % à 88 % de celui de la pointe : les horaires de bus montrent presque autant de retard entre 11 h et 15 h qu'en pointe.

## D'où vient la mesure

[Horaires d'Île-de-France Mobilités](https://transport.data.gouv.fr/datasets/reseau-urbain-et-interurbain-dile-de-france-mobilites), fichier du 25 décembre 2026, Licence Mobilités. Pour 22 sens de lignes de bus, on compare le temps prévu entre les mêmes arrêts à l'heure chargée et la nuit. 5 secondes par arrêt sont retirées pour les montées plus nombreuses (hypothèse).

## Le résultat du réglage

| Retard par km, en secondes | Bus | v68 | v69 |
|---|---|---|---|
| Heure de pointe | 118 | 69 | 144 |
| Journée, 11 h à 15 h | 97 | 27 | 105 |

Le lien entre les retards simulés et ceux des bus, ligne par ligne, passe de presque nul à 0,63 en pointe et 0,65 en journée. Ce lien est mesuré sur les lignes qui ont servi au réglage.

**Test sur des lignes mises de côté.** Le retard moyen reste du bon ordre (127 pour 148 dans un essai, 156 pour 118 dans l'autre). En revanche, le modèle ne devine pas quelles rues sont les plus bouchées là où aucun bus ne sert de repère : le lien y est presque nul.

**Accord avec les comptages.** Il reste proche de la v68 : écart moyen de 862 contre 773 sur les 6 comptages réels, et écart médian de 41 % contre 42 % avec l'étude Systra.

## Les résultats dépendent-ils de ces réglages ?

Variantes sur les 5 tirages publiés, à l'heure de pointe : transit de quartier, puis durée des trajets en ville.

| Variante | 58 filtres | 20 filtres |
|---|---|---|
| Réglage retenu | -35 % ; +46 % | -23 % ; -0,3 % |
| Feux moins capables | -36 % ; +47 % | -28 % ; 0 % |
| Feux plus capables | -36 % ; +45 % | -24 % ; -0,8 % |
| Sans débordement | -35 % ; +46 % | -25 % ; -0,2 % |
| Sans le retard relevé sur les bus | -35 % ; +48 % | -23 % ; -0,2 % |

La durée affichée en minutes dépend du réglage. La comparaison entre les plans, très peu.

## Remplacer la mesure

`calcul/retards_rues_80.json` contient le retard par rue. Pour utiliser une meilleure source, par exemple des données GPS sous contrat avec la mairie, il faut garder le format du fichier, relancer le script de `calcul/`, puis `sources/refaire_donnees.sh` et `sources/construire.sh`. Les programmes de mesure et de réglage sont dans `preparation/files_attente_v69/`, à titre de trace.
