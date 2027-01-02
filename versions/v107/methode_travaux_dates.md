# Travaux datés : choisir un mois et voir les rues en travaux

Ajouté dans la v105. Dans « Ville et heure », l'option « La ville à un mois précis » calcule la ville avec les travaux en place ce mois-là.

## La règle

- **Un chantier compte s'il est en place le 15 du mois.** C'est un choix de l'outil, pour qu'un mois donne une seule ville. La rue Heurtault, qui rouvre le 8 janvier 2027, n'est donc pas comptée en janvier. Le menu le dit.
- **Un chantier qui a des horaires ne compte que pendant ces heures.** La rue Heurtault est barrée de 8 h à 17 h 30 : elle est ouverte à 18 h et la nuit. L'« heure de pointe » mêle matin et soir : elle compte tous les chantiers.
- **Le chantier de la ligne 15** suit aussi ses dates, lues dans `calcul/etat_des_rues.csv`.
- **« Voir ce que ces travaux changent »** compare à la même ville sans les chantiers de `calcul/travaux.csv`. La ligne 15 reste des deux côtés.
- **L'outil ne propose aucun changement dans une rue en travaux** ce mois-là.

## Modifier les dates

**Dans la page** : « Ville et heure », « La ville à un mois précis », puis « Changer les dates, ajouter un chantier ». Chaque chantier peut aussi être retiré du calcul. Pour en ajouter un, toucher une rue sur la carte, puis « Ajouter des travaux datés ». Ces changements restent dans le scénario et dans son lien de partage.

**Pour tout le monde** : une ligne dans `calcul/travaux.csv`, puis `bash sources/construire.sh page.html` (quelques secondes). Il n'y a pas de nouvelle recherche à lancer.

| Colonne | Contenu |
|---|---|
| `id` | nom court du chantier, en minuscules. Plusieurs lignes avec le même `id` forment un seul chantier. Il ne commence pas par « n » |
| `rue` | nom de la rue, comme dans OpenStreetMap |
| `noeud_a`, `noeud_b` | identifiants OpenStreetMap des deux carrefours du tronçon |
| `action` | `ferme`, `sens_a_b` (sens unique de a vers b) ou `sens_b_a` |
| `heures` | vide pour jour et nuit, ou par exemple `8-17.5` pour 8 h à 17 h 30 |
| `du`, `au` | `AAAA-MM-JJ` ou `AAAA-MM` |
| `chantier`, `source`, `remarque` | nature des travaux, lien vers l'arrêté ou l'annonce, précision libre |

La construction s'arrête si un tronçon est introuvable, si une date est mal écrite ou si la source manque. Premier mois proposé : `DEPUIS` dans `sources/travaux.py`. Le dernier mois suit les dates.

## Les chantiers retenus

Sources lues le 1er janvier 2027 : la [page travaux de la Ville](https://www.aubervilliers.fr/Tout-savoir-sur-les-travaux-pres-de-chez-vous) et les 145 arrêtés municipaux publiés de juillet à décembre 2026 ([4e trimestre](https://www.aubervilliers.fr/Arretes-2026-4eme-trimestre-octobre-decembre)). Ce sont des images : ils ont été lus par reconnaissance de texte, puis les chantiers retenus ont été relus un par un.

| Rue | Effet | Dates | Source |
|---|---|---|---|
| Rue du Port, entre la rue du Landy et la rue Régine Gosset | sens unique vers le nord | 19/10/2026 au 25/02/2028 | [arrêté 577](https://www.aubervilliers.fr/IMG/pdf/act2026aub-577.pdf) |
| Rue Heurtault, phase 2 | barrée de 8 h à 17 h 30 | 23/11/2026 au 08/01/2027 | [lettre aux riverains](https://www.aubervilliers.fr/IMG/pdf/exe-information_riverains_stationnement_interdit.pdf) |
| Rue Heurtault, phase 1 | barrée de 8 h à 17 h 30 | 28/09 au 20/11/2026 | [plan de déviation](https://aubervilliers.fr/IMG/pdf/plan_de_deviation_dea_aubervilliers_2026.pdf) et page de la Ville |
| Rue du Landy, du boulevard Félix Faure à la rue Heurtault | sens unique vers l'est | 20/04 au 18/12/2026 | [arrêté 667](https://www.aubervilliers.fr/IMG/pdf/act2026aub-667.pdf) |
| Rue du Moutier | barrée de 8 h à 17 h | 30/09 au 30/11/2026 | [arrêté 572](https://www.aubervilliers.fr/IMG/pdf/act2026aub-572.pdf) |
| Rue des Gardinoux | sens unique vers l'est | 12/10 au 18/12/2026 | [arrêté 558](https://www.aubervilliers.fr/IMG/pdf/act2026aub-558.pdf) |
| Rue Ernest Prévost | barrée de 8 h à 16 h | 19/10 au 30/11/2026 | [arrêté 553](https://www.aubervilliers.fr/IMG/pdf/act2026aub-553.pdf) |
| Rue de la Maladrerie | barrée | 28/09 au 20/11/2026 | page de la Ville |

## Les sources ne disent pas toujours la même chose

- **Rue Heurtault, phase 2** : la lettre et la page de la Ville disent 8 janvier 2027, l'arrêté 619 dit 17 décembre 2026. Retenu : 8 janvier.
- **Rue Heurtault, phase 1** : la page dit 20 novembre, le plan de déviation 27 novembre. Retenu : 20 novembre.
- **Rue du Port** : l'arrêté va jusqu'au 25 février 2028, la note aux riverains annonce 16 mois. Les deux concordent à peu près.

## Ce qui n'est pas compté

- **Travaux d'assainissement jusqu'au 31/12/2027** (arrêté 424) rues du Landy, du Moutier, Heurtault, du Colonel Fabien et du Port. Les rues y seront fermées « suivant l'avancement », sans dates. D'autres fermetures viendront donc en 2027 : à ajouter quand la Ville les datera.
- **Rue du Port**, arrêté 480 (14/09 au 21/11/2026) : fermetures selon l'avancement, sans dates.
- **Câbles de la RATP**, Quatre-Chemins, rue des Postes et boulevard Barbusse (21/09 au 11/12/2026) : la lettre dit que la circulation est maintenue, la page de la Ville dit le contraire.
- **Avenue de la République**, arrêté 658 (11/01 au 10/02/2027) : couloir de bus seulement. Arrêté 644 (23/01 au 05/03/2027) : chaussée rétrécie seulement.
- **Rue Paul Verlaine** (arrêté 590, jusqu'au 30/03/2027) : il prolonge un arrêté 520 dont le contenu n'a pas été trouvé.
- Stationnement interdit, travaux de nuit ou d'une journée.
- Les travaux des villes voisines et les arrêtés publiés après le 1er janvier 2027.

## Limites

- Les dates sont des prévisions. Un chantier peut finir plus tôt ou plus tard.
- Aucun comptage n'a été fait pendant ces travaux : l'effet calculé n'est pas vérifié sur le terrain.
- Ces villes sont calculées en direct, **sur un seul tirage**. Les chiffres publiés sur plusieurs tirages, et leurs marges, ne valent pas pour elles. Un petit écart ne veut rien dire.
- Une rue rétrécie ou un feu de chantier n'est pas représenté.

## Où

`sources/page/travaux.js` (menu, fiche d'une rue, calcul de la ville, lien), `sources/travaux.py` (lecture du tableau), `sources/tests/travaux.js` (contrôles).
