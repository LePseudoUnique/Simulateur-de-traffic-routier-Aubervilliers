# Plans de quartier : règle et sources (v61)

La partie « commerces » n'a pas changé : voir `methode_et_sources.md` de la v60.

## 1. La règle, écrite avant de regarder les résultats de trafic

1. **Axes ouverts** : autoroutes, voies rapides, axes primaires, secondaires et tertiaires d'OpenStreetMap, plus la rue Ferragus (détour du projet avenue de la République). Toutes les autres rues sont des rues de quartier.
2. **Aucune traversée** : aucun trajet en voiture par les rues de quartier ne relie deux axes différents. Entrer et ressortir par le même axe reste permis.
3. **Accès** : tout carrefour accessible en voiture avant le plan le reste, aujourd'hui comme avec le projet République, et aussi dans les communes voisines.
4. **Le moins d'interventions possible** : un filtre et une rue passée à double sens comptent pareil.
5. **Bus** : un filtre sur une rue de bus compte 10 fois plus. Il n'est posé que s'il n'y a pas d'autre solution, et il laisse passer le bus.

Le trafic simulé n'entre jamais dans le calcul. Le plan ne dépend donc d'aucun tirage.

Trois précisions techniques ont été ajoutées en cours de calcul, avant tout résultat de trafic : intervenir aussi sur les rues mitoyennes, garantir l'accès des voisins, et n'imposer la règle qu'aux trajets qui empruntent au moins une rue de la commune.

## 2. Sources de la règle

| Principe | Source |
|---|---|
| Pas d'itinéraire traversant, toutes les adresses accessibles | [Walk Wheel Cycle Trust, guide des quartiers à faible trafic, partie 5](https://www.walkwheelcycletrust.org.uk/our-services/infrastructure-design-guidance/an-introductory-guide-to-low-traffic-neighbourhood-design/an-introductory-guide-to-low-traffic-neighbourhood-design-contents/5-design/) |
| Quartier entier borné par des axes ; une traversée oubliée concentre le trafic ; passages réservés aux bus | [Living Streets et London Cycling Campaign](https://londonlivingstreets.com/wp-content/uploads/2018/04/campaigns_ltln_detail.pdf) |
| Chaque poche de rues locales reliée à un seul axe ; essai avec du matériel provisoire | [Ministère luxembourgeois des Transports, fiche A12](https://transports.public.lu/dam-assets/planifier/outils/apaisement/fr/a12.pdf) |
| Réserver le transit à quelques axes | [Cerema, ADMA et Club des villes cyclables, 2021](https://villes-cyclables.org/mediacenter/uploads/fiche-plan-de-circulation---cr-masterclass-congres-cvtc_adma_cerema_nov2021.pdf) |

Sont des choix de notre part, sans source : le poids de 10 pour les rues de bus, l'égalité entre un filtre et un double sens, et la rue Ferragus gardée ouverte.

## 3. Calcul

`plan_quartiers_61.py` résout un problème d'optimisation exact. Le minimum est prouvé : 81 interventions. Plusieurs plans donnent ce même minimum ; six filtres environ peuvent changer de place.

Un second programme, écrit à part, a parcouru tous les chemins possibles : aucune traversée restante, aucun carrefour perdu sur 1 815, avec et sans le projet République.

## 4. Lignes de bus

- Relevé [OpenStreetMap](https://www.openstreetmap.org) du 25 décembre 2026 et [tracés officiels d'Île-de-France Mobilités](https://data.iledefrance-mobilites.fr/explore/dataset/traces-des-lignes-regulieres-de-bus-en-ile-de-france/) du 7 septembre 2026, licence ODbL. Une rue est protégée si l'une des deux sources y fait passer un bus.
- De la v55 à la v60, la liste était vide sans que rien ne le signale. Le calcul s'arrête désormais dans ce cas.
- Le temps de parcours des bus sur ces rues n'est pas simulé. Les déviations de chantier ne sont pas suivies.

## 5. Ce que le calcul de trafic a montré ensuite

- Le transit dans les quartiers baisse de 56 % en pointe (moyenne de 5 tirages, écart type 36). Tirage par tirage : -20, -75, -81, -21 et -92 %. Dans les deux tirages faibles, le transit qui reste entre et ressort par le même axe, ce que la règle permet : l'avenue des Magasins Généraux longe l'avenue Victor Hugo, et les rues neuves du Fort d'Aubervilliers (Camille Claudel, Colette) forment une boucle. Nous n'avons pas changé la règle après coup.
- Les trajets en voiture qui restent dans la ville s'allongent de 40 % (écart type 16), soit d'environ 4 min 45 à 6 min 40. Il faut ressortir sur un axe pour changer de quartier.
- Avec le projet République, un seul tirage : 308 secondes sans filtres, 468 avec (+52 %).
- Un second plan, équivalent pour la règle, donne -59 % et +37 % : la conclusion ne dépend pas du plan retenu.

## 6. Limites

- Le plan est théorique. Largeur des rues, virages des bus et des camions, bennes, livraisons et pompiers ne sont pas vérifiés.
- Les axes viennent des catégories d'OpenStreetMap. Une rue mal classée change le plan.
- Quelques filtres sont sur des rues mitoyennes : ils demandent l'accord de la commune voisine.
- Le 20 km/h de « Filtres et 20 km/h » est encore placé d'après un tirage de trafic, comme avant.
- Les sens uniques aussi. Ils ne dépendent pas de la règle de quartier.
