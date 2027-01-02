# Simulateur d'Aubervilliers, version 109

Outil réalisé par Léo Hardi-Bost.

Ouvrir `simulateur_v109.html` dans un navigateur. Aucune version précédente n'a été modifiée.

## Ce qui change

**Le modèle est maintenant comparé à la carte 2024 du Département.** Le calcul du trafic et les effets des plans sont ceux de la v108.

- **Dans les détails, page « Comptages »**, un bloc « Autre vérification : la carte du Département ».
- **18 portions de rue comparées, 7 bien reproduites.** Aucune n'a servi au réglage du modèle.
- **Une vérification seulement** : la carte ne donne ni le sens, ni l'heure, ni la situation depuis le chantier. L'heure de pointe en est déduite.
- **Un écart reste inexpliqué sur Jean-Jaurès** : il est signalé, sans choisir entre les deux sources.
- **Rien n'est figé** : les valeurs sont dans `calcul/verification_departement.csv`.

Détail, sources et limites : `methode_comptages_departement.md`. Résultats : `verification_departement_resultats.csv`.

## Contrôles

Lancés le 02/01/2027, sur ordinateur et sur téléphone simulé.

- **Les 56 séries de contrôles de la page et le contrôle du moteur passent** (`sources/tests/tous.sh`).
- **Nouveau contrôle** `comptages_dep.js`.
- **Aucun essai sur un vrai téléphone**, et aucun comptage refait sur place.

## Rappel de la v108

**Chaque école a maintenant sa fiche : le trafic devant, avant et après le plan, et les rues à apaiser en premier.** Les calculs de trafic et les effets des plans sont ceux de la v107.

- **Une page « Écoles »** dans les détails : les 54 écoles, collèges et lycées, regroupés en 40 adresses, avec ce que le plan change devant chacune.
- **Un calque « Écoles »** sur la carte. Toucher une école ouvre sa fiche : trafic devant, rues et victimes d'accidents à moins de 150 mètres, rues à apaiser. Toucher une rue permet d'y tester un changement.
- **L'incertitude est écrite** : si les calculs ne sont pas d'accord entre eux, la fiche dit « incertain ». Le nombre de voitures est « à ne pas citer » dans les rues sans comptage.
- **Rien n'est figé** : la liste est un tableau, `calcul/ecoles.csv`, où l'on corrige l'entrée des élèves, ajoute ou retire une école.

**Ce que ça montre : les plans changent peu de choses devant les écoles.** Avec les 12 sens uniques, à l'heure de pointe, travaux compris : moins de trafic devant 3 adresses, plus devant 1, effet incertain devant 2, peu de changement devant 34.

**À quel point s'y fier.** Le sens du changement est plus sûr que le nombre de voitures, sous-estimé dans les petites rues. La position est approximative pour 20 établissements sur 54, et la fiche le dit. L'adresse n'est pas toujours l'entrée des élèves.

Source de la liste : Annuaire de l'éducation (ministère de l'Éducation nationale, Licence Ouverte 2.0), sans téléphone ni courriel. Calcul et limites : `methode_ecoles.md`. Aperçus : `apercu/v108_*.png`.

## Rappel de la v107

**L'outil estime maintenant le bruit du trafic, rue par rue.** Les calculs de trafic et les effets des plans sont ceux de la v106.

- **Une couleur de carte, « Bruit du trafic »** : quatre niveaux, de « peu de bruit » à « très fort ». Un bouton montre ce que le plan change.
- **Une page « Bruit »** dans les détails : adresses au-dessus du niveau conseillé par l'OMS et de la valeur limite française, rues plus calmes ou plus bruyantes, calcul, sources et limites.
- **La fiche de chaque rue** donne son niveau et celui de la carte officielle de 2022.
- **Rien n'est figé** : le bruit vient du trafic du modèle. De meilleurs comptages l'amélioreront sans autre travail.

**Ce que ça montre : les plans déplacent le bruit plus qu'ils ne le réduisent.** À l'heure de pointe, avec les travaux, les adresses au-dessus du niveau conseillé (53 dB) et de la limite (68 dB) changent ainsi :

| Plan | Au-dessus de 53 dB | Au-dessus de 68 dB |
|---|---|---|
| 12 sens uniques | environ −20 | environ +30 |
| 35 filtres + 20 km/h | environ +60 | environ +140 |
| Projet République seul | environ −30 | environ +10 |

Une rue proche d'un seuil change de niveau pour un tout petit écart : ces nombres sont des ordres de grandeur.

**À quel point s'y fier.** Comparé à la carte officielle de Bruitparif, le calcul tombe à 5 dB près dans 73 % des rues (92 % sur les grands axes) et donne plutôt moins de bruit. Hors des grands axes, le trafic est sous-estimé : la page montre le niveau bas et le niveau haut. Aucune mesure de bruit n'a été faite pour l'outil.

Calcul, sources et limites : `methode_bruit.md`. Pour changer une valeur : `calcul/bruit_parametres.json`. Aperçus : `apercu/v107_*.png`.

### Contrôles de la v107

Lancés le 02/01/2027, sur ordinateur et sur téléphone simulé.

- **Les 55 séries de contrôles passent** (`sources/tests/tous.sh`), sur la page livrée.
- **Nouveau contrôle** `bruit.js` : niveaux refaits hors de la page pour six situations, adresses au-dessus des deux seuils, bruit qui suit le trafic et les vitesses, aucun débordement dès 360 pixels de large.
- **Comparaison à la carte officielle** refaite à chaque construction (`sources/bruit/controle.js`).
- **Aucun essai sur un vrai téléphone.**

## Rappel de la v106

**Les calculs de trafic et les effets des plans sont ceux de la v105.** Les détails ont une nouvelle page, « Coût ».

- **Un ordre de grandeur, pas un devis** : 5 200 à 96 000 € pour les 12 sens uniques, 24 000 à 90 000 € pour les 15 filtres, 52 000 à 210 000 € pour les 35 filtres.
- **Ce qui est compris et ce qui ne l'est pas**, côte à côte, sans rien à déplier.
- **Une comparaison** avec un vrai chantier à Aubervilliers, la rue du Landy.
- **Jusqu'où s'y fier** : chaque élément est noté solide, moyen ou fragile, puis cinq limites sont expliquées.
- **Ce qui n'est pas chiffré est dit** : projet de l'avenue de la République, ligne 15, travaux datés, fermetures.

Le nombre de panneaux et de potelets par rue est une hypothèse. Calcul, sources et limites : `methode_couts.md`. Pour changer un prix ou une quantité : `calcul/couts_prix.csv` et `calcul/couts_regles.json`. Aperçus : `apercu/v106_*.png`.

### Contrôles de la v106

Lancés le 02/01/2027, sur ordinateur et sur téléphone simulé.

- **Toutes les séries de contrôles passent** (`sources/tests/tous.sh`).
- **Nouveau contrôle** `couts.js` : prix refaits à la main, total de chaque plan, rues changées une par une, limites visibles, aucun débordement de 360 à 1 440 pixels de large.
- **Détails conservés** : `details.js` compare la v106 à la v105. Deux textes diffèrent, tous voulus : le nombre de sources et le numéro de version.
- **Aucun essai sur un vrai téléphone.**

## Rappel de la v105

**On peut choisir un mois et voir la ville avec ses travaux à ce moment-là.** Les villes de départ existantes, leurs calculs et les effets des plans sont ceux de la v104.

- **Nouveau choix dans « Ville et heure »** : « La ville à un mois précis », d'octobre 2026 à mars 2028. Le menu liste les rues en travaux, leurs dates et leurs horaires.
- **Huit chantiers datés**, tirés de la page travaux de la Ville et de ses arrêtés. La rue du Port est à sens unique vers le nord jusqu'au 25 février 2028. La rue Heurtault est barrée en journée jusqu'au 8 janvier 2027.
- **Le chantier de la ligne 15 suit son calendrier** : la traversée de l'avenue de la République rouvre à l'automne 2027, date annoncée par la Ville.
- **Tout se modifie dans la page** : changer une date, retirer un chantier, en ajouter un sur la rue de son choix. Le lien de partage garde ces changements.
- **« Voir ce que ces travaux changent »** compare à la même ville sans ces chantiers.
- **Un chantier compte s'il est en place le 15 du mois**, et seulement pendant ses horaires.

À savoir : ces villes sont calculées en direct, sur un seul tirage. Aucun comptage ne permet de vérifier l'effet des chantiers. D'autres fermetures sont annoncées en 2027 sans date (arrêté 424) : elles ne sont pas comptées.

Règles, sources, désaccords entre sources et travaux non comptés : `methode_travaux_dates.md`. Ajouter un chantier : une ligne dans `calcul/travaux.csv`, puis `bash sources/construire.sh page.html`. Aperçus : `apercu/v105_*.png`.

### Contrôles de la v105

Lancés le 02/01/2027, sur ordinateur et sur téléphone simulé.

- **Les 53 séries de contrôles passent** (`sources/tests/tous.sh`). `travaux.js` avait dépassé son délai de 90 secondes pendant que trois séries tournaient à la fois. Délai porté à 4 minutes, puis série relancée seule : elle passe.
- **Nouveau contrôle** `travaux.js` : 33 contrôles sur les rues fermées mois par mois et heure par heure, les sens, les dates modifiées, le lien de partage et l'affichage sur téléphone. Sans les chantiers, un mois de 2027 donne exactement le même résultat que « la ville aujourd'hui », pour trois plans.
- **Données** : celles de la v104, plus le tableau des travaux, sa source et le journal des versions. Même moteur.
- **Aucun essai sur un vrai téléphone.**

## Rappel de la v104

**Les calculs, le trafic et les effets des plans sont ceux de la v103.** Le bandeau du haut est refait, pour des élus sans vocabulaire technique.

- **Deux parties** : « Votre scénario » (ville et heure, projets, vos changements de rues) et « Ce que l'outil suggère » (niveau de changement, rues suggérées, bouton).
- **L'état des rues suggérées est écrit** : pré-suggestion, à repenser, en cours, repensées avec le nombre de changements, confirmées. Le menu nomme les rues retirées et marque les nouvelles.
- **« Repenser les rues »** remplace « Chercher encore mieux » et « Lancer la simulation ». « Lancer le calcul » reste quand l'outil ne cherche rien.
- **Garder une rue suggérée** la fait passer dans votre scénario. « Tout retirer » ne vide que la partie ouverte.
- **Projet République bloqué** : le bandeau dit par quoi (les travaux, la ville de départ, une suggestion, vos rues).
- **Fenêtre étroite ou basse** (moins de 1 180 pixels de large ou de 500 de haut) : chaque partie se replie en une ligne. Sur un ordinateur plus large, le bandeau prend environ 40 pixels de hauteur en plus, davantage quand les textes passent sur deux lignes.

La pré-suggestion vient des 12 rues cherchées pour la ville d'aujourd'hui, travaux compris : `regle_choix_du_plan.md`. États et règles : `methode_recherche.md`.

Où : `dires()`, `etatSug()`, `ecartListe()` et `ask()` dans `sources/page/reglages.js`, `menuListe` dans `liste.js`, `bloque` dans `projet.js`, bloc « v104 » à la fin de `style.css`. Ajouter un bouton au bandeau : une ligne `bl(...)` dans `ask()` et son menu dans `menu()` (`phrase.js`). Aperçus : `apercu/v104_*.png`.

### Contrôles de la v104

Lancés le 01/01/2027, sur ordinateur et sur téléphone simulé.

- **Les 52 séries de contrôles passent** (`sources/tests/tous.sh`).
- **Nouveau contrôle** `etapes_bandeau.js` : 81 contrôles sur les deux parties, les étiquettes, les cinq menus, le clavier, de 320 à 1 920 pixels de large. Il lance deux vraies recherches et vérifie que l'étiquette dit ce qui a changé. Avec le projet République ajouté : « confirmées ». Au niveau Léger : « repensées : 7 changements » (6 rues retirées, 1 sens changé).
- **Contrôles existants adaptés** au nouveau bandeau. `etapes.js` ouvre la partie repliée avant de cliquer, sur un écran étroit.
- **Détails conservés** : `details.js` compare la v104 à la v103. Trois textes diffèrent, tous voulus : deux mots renommés dans « Végétaliser » et le numéro de version.
- **Données** : identiques à celles de la v103, sauf le journal des versions. Même moteur.
- **Aucun essai sur un vrai téléphone.**

## Rappel de la v103

**Les calculs, le trafic et les effets des plans sont ceux de la v102.** La page « Solidité des plans » (détails, « Peut-on s'y fier ? ») est réécrite pour des élus sans vocabulaire technique.

- **La réponse d'abord** : un bloc par plan, avec deux questions. Le transit recule-t-il dans les rues de quartier ? Les trajets en voiture s'allongent-ils ?
- **« 48 combinaisons d'hypothèses »** devient « recalculé 48 fois, en changeant les hypothèses ».
- **« 8 sur 10 »** devient « Le plus souvent » : 38 calculs sur 48, sans les 5 plus bas ni les 5 plus hauts. C'est le même calcul qu'avant (du 10e au 90e centile).
- **« Réglage publié »** devient « Chiffre annoncé », **« Extrêmes »** devient « Du plus bas au plus haut ».
- **Les fréquences sont en nombre de calculs** (« 46 fois sur 48 »), et non plus en pourcentage.
- **Les trois objectifs sont montrés un par un**, avant « Les trois ensemble ». Deux d'entre eux n'étaient pas dans le tableau.
- **Un chiffre annoncé trop favorable est signalé.** Pour les 12 sens uniques, −20 % est plus favorable que les 48 calculs refaits. Avec 15 % de voitures en moins, la baisse est de 6,0 %. Avec 15 % en plus, elle est de 9,1 %. Fourchette à citer : de 6 à 17 % de moins. Les 15 filtres sont aussi signalés.
- L'avis de « L'essentiel » et de « Ce résultat », le guide et « Plans côte à côte » emploient les mêmes mots.

Sources inchangées : `robustesse_combinaisons.csv` et `robustesse_une_hypothese.csv`, résumés par `sources/robustesse_bilan.js`. Les hypothèses sont des choix d'exploration, pas des mesures.

Où : `solPaneV93` dans `sources/page/robustesse.js`. Seuils des mots « presque toujours », « souvent » : `MOTF`. Seuils de « très peu », « un peu », « beaucoup » : `motDuree`. Ces phrases suivent les calculs toutes seules.

### Contrôles de la v103

Lancés le 01/01/2027, sur ordinateur et sur téléphone simulé.

- **Les 51 séries de contrôles passent** (`sources/tests/tous.sh`). Deux séries de recherche (`impose`, `situations_page` sur ordinateur) avaient dépassé leur délai, quatre séries tournant à la fois. Relancées à deux, elles passent.
- **Nouveau contrôle** : `solidite.js` compare les phrases de chaque plan aux résultats des 48 calculs, et vérifie que les anciennes formules ont disparu de la page.
- **Données** : identiques à celles de la v102, sauf le journal des versions. Même moteur.
- **Aucun essai sur un vrai téléphone.**

## Rappel de la v102

**Les chiffres, les trajets, le trafic et les effets des plans sont ceux de la v101.** Seul l'affichage de « Le trafic de chaque heure » (détails, « La journée ») change.

- **La réponse d'abord** : les heures les plus chargées, en une phrase.
- **Un graphique à la place du tableau** : une barre par heure, en couleur à partir de 98 % de la pointe moyenne.
- **« En plus pour 1 km »** : « + 2 min 01 » au lieu de « 121 s/km ».
- **La comparaison avec les horaires de bus** est repliée sous « Peut-on s'y fier ? », avec l'écart moyen et le plus grand écart.
- **Mots simples**, pour des élus sans vocabulaire technique.
- **La croix de fermeture** ne chevauche plus le texte du détail.

Sources inchangées : comptages routiers permanents de Paris, horaires d'Île-de-France Mobilités du mardi 12 janvier 2027, étude Systra.

Où : `jHeures` dans `sources/page/journee.js`, fin de `sources/page/style.css` (et le retrait à droite de `#pane`).

### Contrôles de la v102

Lancés le 01/01/2027, sur ordinateur et sur téléphone simulé.

- **Les 50 séries de contrôles passent** (`sources/tests/tous.sh`).
- **Contrôle adapté** : `journee.js` vérifie la phrase des heures les plus chargées, les 16 lignes du graphique et la comparaison avec les horaires de bus.
- **Données** : identiques à celles de la v101, sauf le journal des versions. Même moteur.
- **Aucun essai sur un vrai téléphone.**

## Rappel de la v101

**Les trajets, le trafic et les effets des plans sont ceux de la v100.**

La page « CO2 et accidents » estime le CO2 que pourraient absorber les arbres de la page « Végétaliser ».

- **Plan affiché à l'ouverture (12 rues)** : aucun arbre en gardant le stationnement, 19 en remplaçant une file. Devenus grands, ils absorberaient environ 600 kg de CO2 par an (de 360 à 840), soit 1,6 kg par jour. Les voitures en émettent environ 36 t par jour dans la ville.
- **Ces arbres ne compensent pas le trafic**, et la page le dit. Ce CO2 n'entre pas dans l'effet du plan et ne permet jamais d'annoncer un gain.
- **Le calcul est expliqué étape par étape**, en mots simples : taille des feuillages, absorption, CO2 émis pour planter, bilan après 50 ans.
- **Un lien dans les deux sens** entre « CO2 et accidents » et « Végétaliser ». Une colonne de plus dans le fichier CSV des rues.

Méthode, sources et limites : `methode_co2_arbres.md`. Valeurs à modifier : `calcul/carbone_arbres.json`. Calcul : `sources/carbone.js`. Affichage : `sources/page/carbone.js`.

### Contrôles de la v101

Lancés le 01/01/2027, sur ordinateur et sur téléphone simulé.

- **Les 50 séries de contrôles passent** (`sources/tests/tous.sh`). Ensuite, seule une marge d'affichage a changé : `carbone.js` a été relancé, pas le reste.
- **Nouveau contrôle** : `carbone.js` refait les totaux hors de la page, avec les trois largeurs de voie, et vérifie les liens, les textes et l'affichage jusqu'à 360 pixels de large. Il vérifie aussi que l'effet du plan sur le CO2 ne change pas.
- **Données** : identiques à celles de la v100, sauf les valeurs et la source du CO2 absorbé, son rôle dans l'influence des sources et le journal des versions. Même moteur.
- **Aucun essai sur un vrai téléphone.**

## Rappel de la v100

**Les trajets, le trafic et les effets des plans sont ceux de la v99.**

La page « Commerces » des détails s'ouvre sur un en-tête visuel. Tous les détails restent en dessous.

- **Avec un aménagement** : le nombre de commerces, une barre et cinq cases (rue plus calme, plus chargée, tendance incertaine, peu de changement ou très peu de voitures, rue non étudiée). Les cinq parts font le total.
- **Mots simples** dans l'en-tête, pour des élus sans vocabulaire technique. Les détails en dessous gardent leur texte.
- **Sur la ville de départ** : la répartition par activité.
- **Le calcul en trois temps** : situer, comparer, classer. Les seuils viennent de `CH` dans `sources/page/commerces.js` : les changer met à jour l'en-tête et le texte.
- **Sources** rappelées sous l'en-tête : Insee, base Sirene géolocalisée (décembre 2026), et trafic estimé par le modèle. Aucune vente n'est chiffrée.

Où : `comTete` dans `sources/page/commerces.js`, bloc « v100 » à la fin de `sources/page/style.css`. Aperçu : `apercu/v100_commerces.png`.

### Contrôles de la v100

Lancés le 01/01/2027, sur ordinateur et sur téléphone simulé.

- **Nouveau contrôle** `sources/tests/commerces.js` : 87 contrôles, aucun échec (les cases font le total, mêmes chiffres que le détail, rien ne déborde jusqu'à 320 pixels de large).
- **Détails conservés** : `details.js` compare la v100 à la v99. Le seul texte absent est la phrase « Vous utilisez la version 99 ».
- **Séries liées** : `moi`, `telephone`, `ouverture`, `bandeau`, `partage`, `effets` et `resume_cote` passent. La suite complète n'a pas été relancée : seul l'affichage de la page « Commerces » change.
- **Aucun essai sur un vrai téléphone.**

## Rappel de la v99

**Les trajets, le trafic et les effets des plans sont ceux de la v98.**

- **Le résumé s'ouvre à droite de la carte, en colonne**, à partir de 900 pixels de large et si la fenêtre est plus large que haute. « Résumé en bas » le déplace. Sur téléphone et dans une fenêtre étroite, il reste en bas. Rien n'est gardé dans le navigateur : la page s'ouvre toujours ainsi.
- **Le nombre d'écoles et de crèches sort de la colonne des pourcentages** et s'écrit en phrase, depuis le bord gauche. Même règle pour la part des habitants : la colonne ne contient que des variations.

Où : `sources/page/cote.js` (`cote(true)` à l'ouverture), `gains()` et `gainsHtml` dans `sources/page/reponse.js`, `.gains li.ph` dans `sources/page/style.css`.

### Contrôles de la v99

Lancés le 31/12/2026, sur ordinateur et sur téléphone simulé.

- **Les 48 séries de contrôles passent** (`sources/tests/tous.sh`). Trois séries de recherche avaient dépassé leur délai, quatre séries tournant à la fois. Relancées seules ou par deux, elles passent. La même recherche prend 163 s, contre 171 s dans la v98 : rien n'est ralenti.
- **Contrôles adaptés** : `resume_cote.js` vérifie l'ouverture à droite, le passage en bas, la fenêtre rétrécie puis élargie, et le résumé en bas sur téléphone. `bandeau.js` vérifie que la colonne ne contient que des variations et que les phrases partent du bord gauche.
- **Données** : identiques à celles de la v98, sauf le journal des versions.
- **Aucun essai sur un vrai téléphone.**

## Rappel de la v98

La v98 est une correction d'affichage dans le résumé. **Les trajets, le trafic et les effets des plans sont ceux de la v97.**

- **Chiffres alignés** : dans « Ce qui s'améliore », le nombre d'écoles et de crèches était calé sous les signes moins. Il commence maintenant au même endroit que les autres chiffres, résumé à droite, en bas et sur téléphone.
- **« Commerces »** est à la même hauteur que le bouton « Voir les détails ».

Où : `gainsHtml` dans `sources/page/reponse.js`, `.gains li b.sg` et `.act` dans `sources/page/style.css`.

### Contrôles de la v98

Lancés le 31/12/2026, sur ordinateur et sur téléphone simulé.

- **Sept séries, celles qui touchent au résumé et à l'ouverture de la page, passent toutes** : `bandeau`, `effets`, `resume_cote`, `telephone`, `ouverture`, `vegetal`, `partage`. La suite complète n'a pas été relancée : seul l'affichage du résumé change.
- **Nouveau contrôle** dans `bandeau.js` : les chiffres commencent au même endroit, à moins d'un pixel près, dans 8 tailles d'écran. Il échoue bien sur la v97.
- **Données** : identiques à celles de la v97, sauf le journal des versions.

## Rappel de la v97

La v97 montre les bus sur la carte, avec le bouton « Bus en direct ». **Les trajets, le trafic et les effets des plans sont ceux de la v96.**

- **Pourquoi il semblait en panne** : il colorait seulement les rues, avec des relevés qui s'arrêtent à minuit. La nuit, rien ne s'affichait.
- **Les 16 lignes qui s'arrêtent à Aubervilliers**, bus de nuit compris, sur leur tracé publié. Chaque bus porte son numéro et avance à sa vitesse.
- **Pastille pleine** : bus placé avec les heures annoncées en ce moment (11 lignes). **Pastille vide** : bus placé d'après les horaires. Ce n'est jamais du GPS.
- **Toucher une ligne** montre son trajet et ses arrêts. **Toucher un bus** montre sa destination et son prochain arrêt.
- **« Rejouer un jour »** : une heure en une minute, avec un curseur.
- L'ancienne couleur s'appelle « Bouchons vus par les bus », dans la liste des couleurs.

Méthode, contrôles, limites et mise à jour : `methode_bus_animes.md`. Le relais Google a changé : `relais/INSTALLATION.md`.

### Contrôles de la v97

- **Vrais bus, jeudi 31/12/2026 de 7 h 20 à 8 h 10** (vacances scolaires) : 34 à 44 bus en direct en même temps, sur les 11 lignes suivies. Sur dix relevés enregistrés de 7 h 37 à 8 h, 150 bus sur 162 gardent leur numéro d'un relevé au suivant, à une vitesse de 3 à 47 km/h.
- **Environ un bus sur quatre prévu aux horaires n'est pas annoncé** (425 en direct pour 560 prévus, surtout sur la 139, la 150 et la 239). Un second comptage, fait directement sur les annonces, donne 438 : l'écart vient des annonces, pas du placement. La page montre ce qui est annoncé, sans compléter.
- **Deux défauts trouvés avec les vrais bus et corrigés** : un bus qui roulait vers son terminus pouvait manquer, et un bus pouvait changer d'identité à chaque relevé.
- **Les 48 séries de contrôles passent**, sur ordinateur et sur téléphone simulé. Deux avaient dépassé leur délai et ont réussi une fois relancées seules. Après les deux corrections, seules les séries qui touchent aux bus et à l'ouverture de la page ont été relancées.
- **Tracés** : dans la ville, tous suivent des rues du simulateur, à moins de 25 m.
- **Aucun essai sur un vrai téléphone**, ni un jour d'école.

## Rappel de la v96

La v96 rend la page plus simple à lire. **Les trajets, le trafic et les effets des plans sont ceux de la v95.**

- **Résumé** : toutes les améliorations en avant, une seule contrepartie. Les autres contreparties, les marges (±) et la solidité du résultat sont en tête des détails.
- **« Voir les détails »** : un menu en quatre thèmes (vos résultats, comparer les plans, peut-on s'y fier, comprendre et régler) à la place de 14 onglets. Chaque section est repliée et affiche déjà sa réponse.
- **Panneau « Sur la carte »**, à gauche : la couleur des rues, puis chaque ajout, avec sa légende et ses réglages juste sous sa case.
- **Bandeau du haut** : cinq boutons courts, jamais coupés.
- **« Masquer »** sur les deux volets. Il reste toujours un bouton visible pour les rouvrir. Sur téléphone, le panneau de gauche est une feuille qui s'ouvre en bas.
- **Correction** : dans « Selon le report vers le vélo », la page affichait « NaN % » avec 15 ou 35 filtres.

Rien n'a été retiré : un contrôle compare tous les textes de l'ancien détail au nouveau, dans six situations.

#### Compléter la page

| Ajouter | Où |
|---|---|
| Une page dans les détails | une ligne dans `TABS` et une dans `PAGES`, `sources/page/detail.js`. Un titre `h2t(titre, réponse)` crée une section repliable |
| Un ajout sur la carte | une ligne dans `SUR`, `sources/page/calques.js`, et sa légende `AJ.<clé>` dans `sources/page/legende.js` |
| Une couleur de carte | une ligne dans `COUL`, `sources/page/calques.js` |
| Une amélioration dans le résumé | `gains()`, `sources/page/reponse.js`. Elle ne s'affiche que si l'effet est net |

### Contrôles de la v96

Lancés le 31/12/2026 sur la page de la v96, sur ordinateur et sur téléphone simulé.

- **46 séries de contrôles** (`sources/tests/tous.sh`), toutes réussies. Au premier passage, 2 ont échoué à cause du contrôle et non de la page : l'onglet « Niveaux » est maintenant dans le menu du téléphone, et la ville est aussi grande avec le résumé en bas qu'à droite dans une fenêtre de 1000 × 950. Les deux contrôles ont été adaptés, puis relancés.
- **Nouveaux contrôles** : `details.js` (tous les textes de la v95 se retrouvent dans les détails) et `bandeau.js` (bandeau, panneau « Sur la carte », boutons « Masquer », de 360 à 1600 pixels de large).
- **Données** : comparées une à une à celles de la v95. Seuls changent les noms de pages et le journal des versions. Le moteur de trafic et le moteur de recherche sont les mêmes fichiers.

**Non fait** : aucun essai sur un vrai téléphone, ni avec des personnes qui découvrent la page.

## Rappel de la v95

La v95 montre la place gagnée pour des arbres quand une rue passe de double sens à sens unique. **Les trajets, le trafic et les effets des plans sont ceux de la v94.**

- **Onglet « Végétaliser »** : arbres possibles, sol à planter, ombre, pluie qui tombe sur ce sol. En gardant tout le stationnement, ou en remplaçant une file.
- **Une coupe à l'échelle** de chaque rue mesurée, avant et après.
- **Un réglage** : largeur gardée pour rouler, 3, 3,5 ou 4 m.
- **« Où un sens unique ferait le plus de place »** : les autres rues à étudier, et un fichier CSV.
- **Carte « Rues à végétaliser »**, partie « Végétaliser » dans la fiche de rue, une ligne dans le résumé.

#### Ce que cela donne

Avec 3,5 m gardés pour rouler :

| Rues | Stationnement gardé | Une file remplacée |
|---|---|---|
| Plan affiché à l'ouverture, 12 rues | aucun arbre | 19 arbres, environ 40 places en moins |
| Toutes les rues mesurées, si elles passaient à sens unique | 287 arbres | 462 arbres |

- **Sur les 12 rues du plan, 5 seulement perdent un sens.** Les 7 autres sont déjà à sens unique et changent de sens : rien à gagner.
- **Les 19 arbres sont tous rue Alfred Jarry.** Avec 3 m gardés et tout le stationnement : 18 arbres.
- Le plus de place : rue du Commandant l'Herminier (40 arbres), rue de Saint-Gobain (37), rue Pierre Larousse (25).

**Ce sont des emplacements à étudier.** Réseaux enterrés et entrées de garage ne sont pas connus. Méthode, sources et limites : `methode_vegetalisation.md`. Largeurs : `calcul/largeurs_rues.csv`.

#### Contrôles de la v95

Lancés le 31/12/2026 sur la page de la v95, sur ordinateur et sur téléphone simulé.

- **44 séries de contrôles, toutes réussies** (`sources/tests/tous.sh`), dont `vegetal.js`, nouvelle : elle refait les totaux hors de la page.
- **Rien n'a bougé dans le calcul du trafic** : même moteur, mêmes tirages, mêmes données de page qu'en v94, sauf les données de l'onglet, trois fiches de sources et le journal des versions.

**Pas fait** : aucune largeur vérifiée sur place, aucun essai sur un vrai téléphone.

## Rappel de la v94

La v94 montre à quel point chaque source influence le calcul. **Les trajets, le trafic et les effets des plans sont ceux de la v93.**

- **Onglet « Sources »** : un classement de ce qui pèse le plus, sur le trafic des rues, le transit de quartier ou la durée en ville.
- **Sur chaque fiche** : une étiquette (forte, moyenne, faible, pas d'effet net) et les essais qui la justifient. Fiches rangées de la plus influente à la moins influente.
- **Onglet « Résultats »** : « De quoi dépend ce résultat », pour les plans testés.
- Une source non testée le dit, et donne son rôle.
- **Correction** : la source SRC-24 (navettes domicile-travail) n'a plus aucun effet depuis la v62. Sa fiche disait le contraire.

#### Ce qui pèse le plus

Part du trafic de la ville qui change de rue, apparaît ou disparaît quand on refait le calcul. Détail, seuils et limites : `methode_influence_sources.md`. Tous les chiffres : `influence_sources.csv`.

| Essai | Trafic qui change |
|---|---|
| Sans le trafic régional de fond | 25,6 % |
| Sans les trajets entre communes | 17,6 % |
| Sans aucun réglage sur des chiffres de trafic | 16 % |
| Heure de pointe : 8,5 % de la journée au lieu de 7 % | 15,7 % |
| Sans les voitures et les emplois par quartier | 13,2 % |
| Sans les 30 volumes de l'étude Systra | 10,9 % |
| Heure de pointe : 6 % de la journée au lieu de 7 % | 10,7 % |
| Sans les 6 comptages réels | 7,5 % |

Les influences ne s'additionnent pas, et les essais ne sont pas de même force.

Refaire ces essais : `sources/influence.sh` (environ 2 heures sur 4 cœurs), puis `sources/construire.sh simulateur_v96.html`. À relancer si les rues, les trajets, les plans ou le moteur changent.

#### Contrôles de la v94

Lancés le 30/12/2026 sur la page de la v94, sur ordinateur et sur téléphone simulé.

- **43 séries de contrôles, toutes réussies** (`sources/tests/tous.sh`), dont `influence.js`, nouvelle.
- **Rien n'a bougé dans le calcul** : même moteur, mêmes 17 tirages, mêmes données de page qu'en v93, sauf le registre des sources, le journal des versions et l'influence ajoutée.
- **Trajets publiés retrouvés** : le programme refait les 5 premiers tirages à l'octet près.
- **Corrigé** : sur téléphone, les fiches de sources ouvertes dépassaient de l'écran.

**Pas fait** : aucun essai sur un vrai téléphone. Influence non mesurée pour le chantier, la journée et le métro 15.

## Rappel de la v93

La v93 vérifie la solidité des résultats et l'affiche. **À l'heure de pointe moyenne et en journée, les résultats publiés sont exactement ceux de la v92.** Matin et soir changent : la page n'ajoute plus de trajets sans source.

- **Onglet « Solidité »** : chaque plan recalculé avec 48 combinaisons d'hypothèses, la fourchette obtenue, les hypothèses qui comptent, l'effet du hasard, la part de transit face aux comptages.
- **« Où vont les trajets »** et **« Accès à la ville en voiture »** dans l'onglet « Résultats ».
- **Deux réglages nouveaux** dans « Réglages et contrôles » : les trajets qui disparaissent, la part de transit au départ. Ils sont gardés dans le lien de partage.
- **Alerte** quand le calcul n'est pas assez stable.

## Ce que montrent les 48 combinaisons

Ville d'aujourd'hui, heure de pointe, 5 tirages. « 8 sur 10 » : la fourchette sans les cas extrêmes. Ce ne sont pas des probabilités.

| Plan | Transit de quartier, publié | 8 combinaisons sur 10 | Durée en ville, publié | 8 sur 10 |
|---|---|---|---|---|
| 12 sens uniques | -20 % | -17 % à -6 % | +0,5 % | -1 % à +2 % |
| 15 filtres | -7 % | -6 % à +1 % | +1,5 % | +1 % à +3,5 % |
| 15 filtres + 20 km/h | -14 % | -14 % à -0,5 % | +5 % | +3 % à +7 % |
| 35 filtres | -43 % | -46 % à -10 % | +47 % | +35 % à +66 % |
| 35 filtres + 20 km/h | -47 % | -52 % à -12 % | +50 % | +38 % à +68 % |
| Projet République seul | -7 % | -14 % à -2 % | +2 % | +0,5 % à +4 % |

- **La baisse de 20 % des 12 rues est une valeur haute.** Le transit de quartier recule dans 96 % des combinaisons, mais le plus souvent de moins de 17 %.
- **Aucun plan n'est le meilleur partout.** Les 35 filtres font le plus reculer le transit, mais allongent beaucoup les trajets dans la ville.
- **L'hypothèse qui compte le plus est le nombre de voitures.** Avec moins de voitures, tous les plans ont moins d'effet.
- **La part de transit reste inconnue.** Les comptages s'accordent aussi bien avec 21 % qu'avec 30 %. À 50 % ou plus, il faudrait bien moins de trajets locaux que ne le dit le recensement.
- **Les trois objectifs de la page ensemble** ne sont atteints que dans 8 % des combinaisons au plus.

## Les documents

| Document | Contenu |
|---|---|
| `methode_ecoles.md`, `calcul/ecoles.csv` | Fiche par école (v108) : liste, calcul, limites |
| `methode_bruit.md`, `calcul/bruit_parametres.json` | Bruit du trafic (v107) : calcul, valeurs sourcées, comparaison officielle, limites |
| `methode_couts.md`, `calcul/couts_prix.csv`, `calcul/couts_regles.json` | Coût des aménagements (v106) : calcul, prix sourcés, quantités supposées, limites |
| `methode_co2_arbres.md`, `calcul/carbone_arbres.json` | CO2 absorbé par les arbres possibles (v101) : calcul, sources, limites |
| `methode_vegetalisation.md`, `calcul/largeurs_rues.csv` | Place à végétaliser (v95) : règles, largeurs lues, limites |
| `methode_influence_sources.md`, `influence_sources.csv` | Influence de chaque source (v94) : essais, seuils, résultats, limites |
| `audit_v92.md` | Problèmes réels de la v92, reproches vérifiés et non retenus |
| `corrections_v93.md` | Erreurs corrigées, améliorations, nouvelles hypothèses, ce qui n'est pas fait |
| `rapport_validation_et_robustesse.md` | Rapport écrit automatiquement : comptages, part de transit, sensibilité, hasard, stabilité |
| `hypotheses_et_limites.md` | Hypothèses, leur nature, leurs limites |
| `donnees_manquantes.md` | Données à demander, par priorité |
| `robustesse_une_hypothese.csv`, `robustesse_combinaisons.csv` | Tous les résultats de la solidité |

## Refaire les calculs

`sources/robustesse.sh` (environ 3 heures sur 4 cœurs), puis `sources/construire.sh simulateur_v96.html`. Ajouter une hypothèse : une ligne dans `JEUX` ou `PLAGES`, dans `sources/robustesse.js`. Ajouter une donnée : `calcul/points_de_comptage.csv`.

### Contrôles de la v96 de la v93

Lancés le 30/12/2026 sur la page de la v93, sur ordinateur et sur téléphone simulé.

- **42 séries de contrôles, toutes réussies à la fin** (`sources/tests/tous.sh`). Au premier passage, 39 sur 42. Deux avaient dépassé le délai, quatre séries tournant en même temps, et passent seules. La troisième, le partage, avait aussi dépassé le délai, puis échoué parce que le contrôle cherchait un titre renommé dans la v93. Le contrôle a été corrigé, pas la page.
- **Moteur** : trafic identique au bit près entre v92 et v93 pour les plans publiés, en pointe et en journée (`moteur_v93.js`).
- **Solidité** : 25 hypothèses une par une, 17 tirages, 48 combinaisons sur 5 tirages, puis 50 étapes contre 200.

**Pas fait** :
- Le test « route cachée » n'a pas été refait. Celui affiché date de la v83.
- Aucun essai sur un vrai téléphone.
- La solidité n'est calculée que pour la ville d'aujourd'hui à l'heure de pointe. La page écrit « Solidité non testée » ailleurs.
- Aucune comparaison avec les relevés de bus ni avec TomTom.

## Rappel de la v92

**Les bus en direct sont branchés** : l'adresse du relais installé le 29/12/2026 est dans `sources/relais.json`. Le calcul et les résultats sont ceux de la v87.

- Le bouton « Bus en direct » (« En direct » sur téléphone) colore la carte d'après les bus du moment.
- La page a besoin d'internet pour cela seulement. À l'ouverture, puis toutes les 2 minutes, elle lit une adresse chez Google. Elle n'y ajoute ni adresse, ni trajet, ni plan. Comme pour tout site, Google voit l'adresse IP du visiteur.
- Les contrôles refusent toute autre requête (`sources/tests/relais_ok.js`).

Contrôles faits : lecture réelle du relais sur ordinateur, Pixel 7 et écran de 360 pixels ; `direct`, `ouverture`, `calques`, `fiabilite`, `partage`, `telephone`, `resume_cote`, `presentation`, `moi`, et `journee` et `nouveautes` sur téléphone. Les autres contrôles de la v87 n'ont pas été relancés.

## Rappel de la v91


Seul le relais change : il lit les bus toutes les 5 minutes de 7 h à 20 h, avec les deux quotas d'IDFM, et garde les départs annoncés. La page est celle de la v90.

Contrôles faits : `relais/essai_code.js`, `direct`, `ouverture`. Les autres contrôles datent de la v90.

## Rappel de la v90


**Le calcul et les résultats sont ceux de la v87.**

- **Bus en direct, sans clé à saisir** : un relais en ligne garde la clé et lit les bus pour tout le monde. Méthode : `methode_direct.md`.
- **Onglet « En direct » de la v89 retiré**, TomTom compris.

Contrôles faits : `direct`, `ouverture`, `calques`, `fiabilite`, `partage`, `telephone`, `moi`, `victimes`, `resume_cote`, `nouveautes` (téléphone). Les autres contrôles de la v87 n'ont pas été relancés.

## Rappel de la v87

Demande de Léo du 28 décembre 2026. **Le calcul, la recherche et les résultats sont ceux de la v86.**

- **Résumé à droite** : un bouton dans le résumé (« Environ 20 % de transit en moins… ») le place à droite de la carte, en colonne. Le même bouton le remet en bas.
- **La ville s'affiche plus grande** avec le résumé à droite, car elle est presque carrée :

| Fenêtre, en pixels | Taille de la ville à droite, par rapport au bas |
|---|---|
| 1920 × 1080 | × 1,4 |
| 1440 × 900 | × 1,2 |
| 1280 × 640 | × 2,0 |
| 1024 × 768 | × 2,4 |

Mesuré dans Chromium avec `sources/tests/resume_cote.js` (largeur de la commune sur la carte, situation d'ouverture).

- **Le bouton n'apparaît que si c'est utile** : fenêtre d'au moins 900 pixels de large et plus large que haute. Sur téléphone, rien ne change : à l'horizontale, le résumé était déjà à droite.
- **Le résumé s'ouvre toujours en bas.** Le choix n'est pas gardé après fermeture de la page, car l'outil n'écrit rien dans le navigateur.
- **Corrigé au passage** : quand on change la largeur de la fenêtre, la ville se recadre. Sur ordinateur, elle pouvait rester décalée ou coupée.

Fichiers de page : `cote.js` (nouveau), `style.css`, `page.html`, `carte.js` (recadrage), `plan.js` (un mot).

## Rappel de la v85

Cette version part de la v84. **Le trafic et les résultats publiés sont exactement les mêmes.** Ce qui change, c'est la façon de s'en servir. Méthode complète : `methode_recherche.md`.

- **Un parcours en trois étapes** : le contexte, à quel point changer, « Lancer la simulation ». Un seul bouton, toujours utilisable. Il n'y a plus de plan prédéfini à choisir.
- **Un élu impose un changement sur une rue, l'outil cherche une réponse pour toute la ville**, sans toucher à ce choix.
- **Quatre niveaux** au lieu d'un nombre fixe de sens uniques et de filtres. **L'allongement des trajets que le niveau accepte est écrit avant de lancer** : dans le menu, à côté du bouton, et dans l'en-tête.
- **Tout ce qui est proposé entre dans « Votre liste »** : à garder, inverser ou retirer, puis à relancer.
- **« Chercher encore mieux » remet aussi les filtres en question.** Ce qui est choisi ou gardé ne bouge jamais.
- Le bouton « Chercher un plan » de la v84 est remplacé par ce parcours. Les plans étudiés restent accessibles par un code de partage (`plan=1`, `1b`, `1c`, `2` à `5`).

#### Les niveaux, sur les données de la v83

Ville d'aujourd'hui, heure de pointe, sans rue imposée, mélange type, 10 tirages ± écart type.

| Niveau | Trajets acceptés, environ | Transit mesuré | Trajets mesurés |
|---|---|---|---|
| Léger | +1,5 % | -16,7 % ± 6,5 | +1,2 % ± 0,8 |
| Modéré | +3 % | -21,2 % ± 5,1 | +1,7 % ± 0,8 |
| Ambitieux | +8 % | -24,8 % ± 4,6 | +4,6 % ± 0,5 |
| Très ambitieux | +20 % | -44,0 % ± 5,9 | +19,2 % ± 2,1 |

Ces limites sont des choix de l'outil, pas des normes.

#### Recherches essayées dans la page

Heure de pointe, 6 tirages de contrôle, transit de quartier / durée des trajets en ville (± écart type). Recherches lancées à la suite dans certains cas : le résultat dépend du chemin.

| Cas | Avant | Après la recherche |
|---|---|---|
| Ville d'aujourd'hui, Modéré (après Léger) | -18 ± 4,6 / +1,2 ± 0,6 % | -22 ± 4,1 / +2,9 ± 0,7 % : 12 rues, 20 km/h près des écoles |
| Ville d'aujourd'hui, Ambitieux (après Modéré) | -22 ± 4,1 / +2,9 ± 0,7 % | -29 ± 8,9 / +7,0 ± 1,2 % : 12 rues, 1 filtre, 20 km/h |
| Un filtre imposé rue Sadi Carnot, Très ambitieux | -23 ± 3,3 / +2,8 ± 0,7 % | -47 ± 3,8 / +20 ± 1,4 % : 18 filtres proposés, 20 km/h |
| Affiner, 12 rues et 15 filtres, recherche relancée | -25 ± 6,1 / +4,4 ± 1,0 % | -25 ± 4,9 / +3,1 ± 0,7 % : 11 rues, 6 filtres |
| Traversée fermée pour toujours, rue Trevet imposée, Très ambitieux | +29 ± 19,0 / +7,0 ± 0,6 % (choix seul : +58 ± 19,8 / +5,3 ± 0,4 %) | -18 ± 8,7 / +23 ± 1,5 % : 14 filtres, 20 km/h |

- **La première recherche du cas « Affiner » ne change rien** : c'est en relançant que la liste passe de 15 à 6 filtres. Même transit, moins d'aménagements. L'exemple donné avec la maquette (15 filtres ramenés à 9) venait des données de la v82.
- **La fermeture définitive est comparée à la traversée rouverte.** La baisse a un prix élevé : des trajets environ 23 % plus longs.
- Dans la maquette, certains filtres étaient notés « Placé par l'outil » alors qu'ils font partie des 35 emplacements étudiés (rue Sadi Carnot par exemple). L'étiquette est corrigée.

## Repris de la v84

#### Le projet République et la fermeture définitive

Heure de pointe, moyenne ± écart type. La fermeture définitive est comparée à la traversée rouverte.

| Transit dans les rues de quartier | 5 tirages publiés | 12 autres tirages |
|---|---|---|
| Fermeture définitive, sans plan | +41 % ± 23 (net) | **+64 % ± 18** (net) |
| Fermeture définitive, 12 rues | +9 % ± 15 (pas net) | **+31 % ± 18** (net) |
| Fermeture définitive, projet République | +37 % ± 22 (net) | **+45 % ± 12** (net) |
| Fermeture définitive, projet et 12 rues | +3 % ± 15 (pas net) | **+11 % ± 12** (pas net) |
| Traversée rouverte, projet République | +21 % ± 15 (net) | +20 % ± 14 (net) |
| Traversée rouverte, projet et 12 rues | -7 % ± 11 (pas net) | -9 % ± 9 (pas net) |
| Ville d'aujourd'hui, projet République | -7 % ± 5 (net) | -13 % ± 7 (net) |
| Ville d'aujourd'hui, projet et 12 rues | -28 % ± 6 (net) | -35 % ± 5 (net) |

**À retenir pour la mairie :**

- **Si la traversée ferme pour toujours, les 12 rues ne suffisent pas à éviter une hausse du transit.** Elle est d'environ 31 % sur les 12 tirages de contrôle. La page l'écrit maintenant en premier, à la place de « pas net ».
- **Avec le projet République en plus, la hausse n'est plus nette, mais elle reste probable** : le transit augmente dans 13 tirages sur 17. En échange, les trajets en voiture dans la ville durent environ 7 % de plus (9 % au contrôle), et les petites rues portent environ 9 % de voitures en plus.
- **Cette combinaison est une hypothèse, pas un projet annoncé.** Le calcul suppose que les bus et les vélos traversent la partie fermée. Le résultat est donc plutôt favorable.
- Pour la ville d'aujourd'hui et la traversée rouverte, le contrôle confirme les résultats publiés des plans de sens uniques.

#### 12 ou 13 rues

Ville d'aujourd'hui, heure de pointe.

| | 12 rues | 13 rues |
|---|---|---|
| Transit de quartier | -20,5 % ± 6,3 | -16,2 % ± 5,8 |
| Durée des trajets en ville | +0,5 % ± 1,1 | -0,8 % ± 0,8 |
| Transit, selon les 11 jeux | -12 à -23 % | -13 à -21 % |
| Objectif de 15 % de transit en moins | atteint dans 10 jeux sur 11 | atteint dans 9 jeux sur 11 |
| Les trois objectifs ensemble | 0 sur 11 | 0 sur 11 |

**Les 13 rues sont plus convaincantes qu'en v82** : leur baisse est maintenant nette. L'écart entre les deux plans est plus petit que la marge. Les 12 rues restent affichées à l'ouverture, selon le choix de Léo du 27 décembre 2026.

#### Où vont les voitures, ville d'aujourd'hui

| Plan | Grands axes | Rues collectrices | Petites rues |
|---|---|---|---|
| 12 rues | +0,2 % ± 0,3 | -4,2 % ± 2,4 | -6,2 % ± 2,0 |
| 13 rues | 0,0 % ± 0,5 | -1,0 % ± 3,6 | -4,9 % ± 1,6 |

Si la traversée ferme pour toujours, c'est l'inverse, même avec les 12 rues : +9,7 % dans les petites rues et -4,7 % sur les grands axes, par rapport à la traversée rouverte.

Une recherche de plan qui charge moins les petites rues n'a pas trouvé mieux : `regle_choix_du_plan.md`, note v83.

#### Le modèle est-il plus juste ?

En partie. Il suit mieux les points du réglage et la plupart des autres. **Mais un contrôle devient moins bon** : quand on cache une route au modèle, l'écart médian sur 13 points passe de 20 à 33 %, au-dessus des 25 % visés. Ce contrôle est maintenant affiché comme échoué. Sur les mêmes points, l'écart moyen baisse de 34 à 30 %, et de 41 à 31 % sur les 6 vrais comptages. Tableau complet : `methode_corrections_rues.md`.

## CO2 et accidents

**La page estime le CO2 et les accidents corporels potentiellement évités**, pour chaque plan et pour chaque rue modifiée. Le détail est dans Résultats, « CO2 et accidents ». Méthode et sources : `methode_co2_accidents.md`.

**Aucun plan publié ne donne de gain certain.** La première page le dit, et renvoie à l'estimation. Un gain y apparaît seulement s'il est net et s'il reste une baisse sans aucun trajet supposé passer au vélo, au bus ou à la ligne 15.

Ville d'aujourd'hui, par jour de 6 h à 22 h, moyenne de 5 tirages ± marge :

| Plan | CO2 | CO2 sans aucun report | Accidents par an, sur 125 |
|---|---|---|---|
| 12 rues (par défaut) | -1,4 t ± 0,3 | +0,6 t ± 0,3 | -0,5 ± 0,6 (pas net) |
| 12 rues + boucle Karman | -1,3 t ± 0,2 | +0,8 t ± 0,2 | -1,0 ± 0,6 (pas net) |
| 13 rues | -1,7 t ± 0,2 | +0,4 t ± 0,2 | -0,4 ± 0,5 (pas net) |
| 15 filtres | -2,4 t ± 0,1 | +1,0 t ± 0,2 | -1,5 ± 0,5 (net, mais +0,3 sans aucun report) |
| 15 filtres et 20 km/h | -2,2 t ± 0,1 | +1,4 t ± 0,2 | -2,1 ± 0,5 (net, mais trafic déplacé possible) |
| 35 filtres | -0,1 t ± 0,3 (pas net) | +9,3 t ± 0,5 | -1,2 ± 3,4 (pas net) |
| 35 filtres et 20 km/h | 0,0 t ± 0,3 (pas net) | +9,8 t ± 0,5 | -1,2 ± 3,3 (pas net) |

Repère : les voitures émettent environ 36 t par jour dans la ville. La baisse de CO2 vient donc des trajets supposés abandonner la voiture. Sans eux, les détours font rouler un peu plus.

## Les trois plans de sens uniques, ville d'aujourd'hui, heure de pointe

| Plan | Transit de quartier | Durée des trajets en ville | Durée des bus | Rue qui se charge le plus |
|---|---|---|---|---|
| **12 rues (par défaut)** | -20 % ± 6 | +0,5 % ± 1,1 | +0,7 % | Rue Solférino, de 12 à 91 voitures par heure |
| 12 rues + boucle Karman | -22 % ± 10 | +1,6 % ± 0,9 | +2,0 % | Rue Solférino, de 12 à 102 |
| 13 rues, sans rue de déviation | -16 % ± 6 | -0,8 % ± 0,8 | 0,0 % | Rue Paul Doumer, de 39 à 96 |

- Avec les 12 rues, la rue des Cités passe de 70 à 138 voitures par heure et la rue Ernest Prévost de 143 à 183.
- **La boucle soulage surtout une rue** : rue André Karman, de 89 à 34 voitures par heure. Le transit total ne baisse pas nettement plus, et les trajets dépassent l'objectif de +1,5 %.

## Ce que le chantier a changé

Par rapport à l'avant-chantier : +42 % ± 21 de transit dans les rues de quartier et +2,6 % ± 0,9 de durée. La rue qui se charge le plus est Bernard et Mazoyer (de 52 à 250 voitures par heure). Les quais Lucien Lefranc (de 548 à 691) et Adrien Agnés (de 508 à 622, deux sens) prennent aussi une partie du trafic dévié.

## Rappel des versions précédentes

- **v86** : voitures roses et bleu-vert visibles en permanence tant que des changements sont affichés. `methode_animation.md`
- **v84** : projet République combinable avec tout, alerte « non respecté », contrôle sur 12 autres tirages. `methode_projet_republique.md`, `methode_controle_tirages.md`
- **v83** : quai Adrien Agnés et rue du Landy corrigés, trafic et résultats entièrement recalculés, forme des accidents selon la gravité. `methode_corrections_rues.md`
- **v82.1** : voitures animées réparées.
- **v82** : partage et fiche à imprimer, grands axes d'abord, pourcentages partout, plus de bilan des commerces en première page.
- **v81** : CO2 et accidents. Modifier une rue à la main ne retire plus de trajets d'office.
- **v80** : la part de la journée dans l'heure de pointe passe de 8,5 % à 7 %. `methode_heure_de_pointe.md`

## Limites

- **Les 5 tirages publiés sont optimistes pour la fermeture définitive.** Les tableaux et la carte viennent toujours de ces 5 tirages. Le contrôle porte sur le transit, les voitures dans la ville, les petites rues et la durée des trajets, pas sur les bus, le CO2, les accidents ni les listes de rues.
- **Le plan à 13 rues inverse la rue Auvry**, qui est probablement sur un itinéraire de remplacement du Département. Le plan schématique ne permet pas de trancher : à confirmer avec le Département.
- La solidité (11 jeux d'hypothèses) n'est pas calculée avec le projet République. Le projet avec les filtres ou les 13 rues n'est calculé que sur un seul tirage.
- **CO2 et accidents sont des ordres de grandeur.** Les accidents ne suivent que le trafic : ni la baisse de la vitesse, ni les travaux sur la rue, ni les vélos en plus. Ils sont comptés dans la ville seulement.
- **Rues encore mal suivies vers une seule direction** : rue Heurtault vers le sud (77 voitures par heure pour 480 selon Systra), boulevard de la Commanderie (56 pour 535), rue de Crèvecœur vers l'est (25 pour 230). La cause n'est pas trouvée. Aucune n'a été forcée pour coller aux chiffres.
- **Deux lectures de la carte Systra sont peut-être fausses** et n'ont pas été corrigées : rue Charles Tillon (les deux sens du soir semblent échangés) et boulevard de la Commanderie (le sens de la flèche).
- **La rue du Landy à double sens** vient d'OpenStreetMap seulement. Si c'est faux sur place, mettre `actif` à 0 dans `calcul/corrections_rues.csv` et tout refaire.
- **La part de 7 % reste incertaine.** Elle s'appuie sur deux avenues et sur des volumes par heure issus d'un modèle. Paris donne 5 à 6 %. Un comptage heure par heure à Aubervilliers trancherait.
- **Quand on lui cache une route, le modèle se trompe encore trop** : 33 % d'écart médian sur 13 points (20 % en v82, 25 % visés). Ce contrôle porte sur un seul tirage.
- **La forme de la journée vient de comptages de Paris**, à moins de 3 km, pas d'Aubervilliers. Comparée aux horaires de bus : corrélation 0,96, 13 secondes par kilomètre d'écart moyen. Le contrôle n'est pas tout à fait indépendant.
- **Mêmes départs et arrivées à toute heure.** Dans la journée, la carte montre un seul tirage ; les chiffres des plans publiés en moyennent 5. Avant 7 h et après 20 h, c'est le moins sûr.
- **Les durées de trajet ont été comparées à 6 relevés Google Maps seulement** (5 dans la fourchette, la rue du Goulet dépasse). Elles servent surtout à comparer avant et après.
- 585 adresses sur 5 139 sont dans une allée ou une résidence absente du modèle : la page prend la rue la plus proche et le dit.
- **Un seul vrai téléphone essayé.** Léo a ouvert la v77 sur son téléphone Android, à l'horizontale, sans problème le 27 décembre 2026. La v85 n'a été essayée que sur un téléphone simulé.
- **Une recherche prend 2 à 3 minutes** seule sur 4 cœurs (139 à 178 s), 3 à 6 minutes avec d'autres calculs en cours. Durée non mesurée sur un vrai téléphone, sans doute plus longue. Autres limites de la recherche : `methode_recherche.md`.
- Toutes les limites de la v73 restent valables. Un chiffre pour une rue précise est un ordre de grandeur.
- **Aucun comptage ne date d'après la fermeture de l'avenue de la République.** Le modèle compte environ 90 voitures par heure rue André Karman, sans doute trop peu.
- La solidité de la variante avec la boucle Karman n'a pas été refaite.
- **Le lien de partage** donne les chiffres de la version ouverte : une autre version peut donner d'autres chiffres, et la page le dit.
- **Un code, pas un lien, tant que l'outil n'est pas en ligne** : il faut envoyer le fichier avec.
- La boucle Karman est à vérifier sur place : largeur pour les camions, bennes et secours, vélos, entrées de parking.
- Avec une rue modifiée, les chiffres et les voitures animées viennent d'un seul tirage. La marge affichée est alors la marge habituelle des plans publiés (médiane), pas une marge calculée pour ce cas.
- Aucune donnée TomTom n'est utilisée.

## Vérifications

- **Version 87 : les 41 passages de contrôle finissent sans erreur.** Dont `resume_cote.js` (nouveau) : le résumé à droite sur cinq tailles de fenêtre, et le bouton absent sur téléphone et en fenêtre haute. Le passage des quatre niveaux avait été coupé par sa limite de temps (28 min) quand trois contrôles tournaient ensemble. Relancé seul, il est allé au bout. La limite de `tous.sh` est relevée à 83 min.
- **Mêmes données qu'en v86** : dans `donnees_page.json`, seul le journal des versions change.
- Les points suivants viennent des versions précédentes.
- **Le trafic et les résultats publiés de la v84 sont repris à l'identique.** `moteur.js` reçoit des fonctions en plus pour les mélanges. Dans `donnees_page.json`, seuls changent le journal des versions, le quartier noté sur chaque filtre du plan et les données des niveaux. Les tests des chiffres publiés passent sans changement.
- **32 passages de contrôle sur la page livrée, sans erreur** : ouverture, chiffres mis en avant, projet République et alerte (93), CO2 et accidents, partage et fiche, types de rue, téléphone simulé, note de fiabilité, couleurs, situations, accidents, voitures animées, adresse et trajet, journée, présentation, gestes au hasard (120), liste de rues, niveaux, filtres imposés ou gardés, 30 combinaisons de contexte et de réglages. Tout relancer : `bash sources/tests/tous.sh <dossier de la version> <dossier des journaux>` (environ 1 h).
- Les anciens contrôles passaient par des menus retirés : `sources/tests/menus.js` fait le même choix par le code de partage. `actualiser.js`, `progression.js` et `chercher.js`, qui testaient des boutons disparus, sont remplacés par `niveaux.js`, `filtres_bougent.js`, `filtres_fixes.js`, `liste.js` et `impose.js`.
- La route cachée échoue toujours, comme en v83 : 33 % d'écart médian pour 25 % visés.
- Impression essayée avec Chromium seulement : à vérifier une fois avec le navigateur et l'imprimante utilisés pour la réunion.
- Aucune requête réseau, rien d'écrit dans le navigateur.

## Fichiers

- `methode_recherche.md` : la liste, les niveaux et la recherche (v85).
- `methode_projet_republique.md` : le projet combiné aux autres choix, et l'alerte. `methode_controle_tirages.md` : le contrôle sur 12 autres tirages.
- `methode_corrections_rues.md` : les corrections du réseau (v83) et leur effet sur les comptages.
- `methode_partage_et_fiche.md` : lien et fiche. `methode_types_de_rues.md` : grands axes, collectrices, petites rues, pourcentages.
- `methode_co2_accidents.md` : le CO2 et les accidents. Paramètres : `calcul/parametres_co2_accidents.json`.
- `methode_heure_de_pointe.md` : la correction de la v80. Scripts : `preparation/part_pointe/`.
- `methode_fiabilite.md` : la note de fiabilité. `fiabilite_par_comptage.csv` : la note de chaque point, avec le détail du calcul.
- `methode_journee.md` : la journée en accéléré. `methode_adresse_et_trajet.md` : adresse et trajet. `methode_animation.md` : voitures animées, rideau, présentation. Les autres `methode_*.md` viennent de la v73.
- `plan_par_rue.csv` : plan par défaut et filtres. `variantes_par_rue.csv` : les trois plans de sens uniques.
- `calcul/` : script et données, réglage refait en v83, plus `variantes_sens_uniques.json`, `profil_journee.csv` (trafic de chaque heure) et `journee/` (données et scripts de ce profil)
- `sources/` : la page (`page/`), le moteur (`moteur.js`), les données et les contrôles (`tests/`). `tirages/` : les 17 tirages de trajets. `preparation/` : traces des études.

## Faire évoluer l'outil

- **Corriger, ajouter ou retirer une école** : une ligne dans `calcul/ecoles.csv`, puis `construire.sh`. Distance autour de l'école : `EC` dans `sources/page/ecoles.js`.
- **Changer un niveau** (limite de trajets, nombre de rues ou de filtres) : `sources/niveaux.csv`, puis `construire.sh`. Après un changement de données : `bash sources/refaire_niveaux.sh` d'abord (environ 15 min).
- **Corriger une rue mal décrite dans OpenStreetMap** (catégorie, sens manquant) : une ligne dans `calcul/corrections_rues.csv`, puis « Tout refaire ».
- **Changer la forme d'une gravité, ou la taille des zones d'accidents** : `GRAV` et `ZONE` dans `sources/page/victimes.js`.
- **Ajouter ou corriger un comptage** : une ligne dans `calcul/points_de_comptage.csv`, puis `construire.sh`. La note est recalculée. Seuils : `calcul/reglages_note.csv`.
- **Changer la part de l'heure de pointe** : ligne `part_pointe` du même fichier, puis refaire le réglage (`methode_heure_de_pointe.md`).
- **Changer le trafic d'une heure** : une ligne dans `calcul/profil_journee.csv`, puis `bash sources/construire.sh sortie.html`. Relancer aussi l'effet heure par heure (ci-dessous), sinon la page revient à un seul tirage par heure et `construire.sh` le signale.
- **Changer ce que le projet République demande** : `calcul/projet_republique_regles.json`, puis `construire.sh`.
- **Publier une autre combinaison avec le projet** : `PROJET` dans `sources/cas.js`, puis `bash sources/projet.sh` (environ 45 min), le contrôle ci-dessous, puis `construire.sh`.
- **Refaire le contrôle sur 12 autres tirages**, après un changement de trafic, de plan ou de rue : dans `sources/`, `node controle_tirages.js donnees_page.json moteur.js ../tirages plan2/rend.json controle_tirages.json` (environ 1 h), puis `construire.sh`. Un contrôle périmé est signalé et n'est pas affiché.
- **Refaire l'effet heure par heure**, après un changement de plan, de rue ou de profil : dans `sources/`, `node heures_tirages.js donnees_page.json moteur.js ../tirages quartiers_par_troncon.json ../calcul/profil_journee.csv heures_tirages.json` (environ 25 min), puis `construire.sh`.
- **Refaire le CO2 et les accidents**, après un changement de trafic, de plan ou de rue : quatre commandes à la fin de `methode_co2_accidents.md` (environ 1 h 30).
- **Changer un facteur d'émission ou un exposant** : `calcul/parametres_co2_accidents.json`, puis les mêmes commandes.
- **Refaire la solidité**, après un changement de trafic ou de plan. Pour les 13 rues, depuis le dossier de la version : `node sources/sensibilite.js preparation/part_pointe/sensibilite/jeux.json sources/moteur.js preparation/part_pointe/sensibilite/plan_13_rues.json sources/plan2/rend.json sources/plan2/sensibilite_1c.json` (15 à 30 min) ; pour les 12 rues, `plan_12_rues.json` et `sensibilite.json`, puis `construire.sh`. Un calcul périmé n'est pas repris.
- **Changer la fiche imprimée** : `sources/page/imprimer.js`. **Le lien** : `partage.js`. **Le guide** : `guide.js`. **Les textes des sources et des contrôles** : `sources/textes.py`.
- **Changer les chiffres mis en avant** : `sources/page/effets.js`.
- **Mettre à jour les adresses** : `sources/adresses.py` avec les fichiers récents de la Base Adresse Nationale, puis `construire.sh`.
- **Régler les deux fonctions** : `MOI` et `SORTIE` dans `sources/page/moi.js`, `R` au début de `sources/trajet.js`.
- **Changer le plan par défaut** : `defaut` dans `calcul/variantes_sens_uniques.json` (`1` = 12 rues, `1b` = avec la boucle, `1c` = 13 rues). Puis `bash sources/construire.sh sortie.html`, sans refaire le calcul.
- **Ajouter une variante** : un bloc dans ce même fichier, puis `situations.sh` et `construire.sh`.
- **Changer l'état d'une rue** (travaux, sens, fermeture) : une ligne dans `calcul/etat_des_rues.csv`, puis `situations.sh` et `construire.sh`.
- **Changer la page** : `sources/page/`, puis `construire.sh`. Structure dans `page.html`, apparence dans `style.css`, un fichier par fonction : `phrase.js` (menus et liste des rues), `reponse.js` (la réponse), `carte.js` et `couches.js` (carte), `calques.js` (couleurs et ajouts), `cote.js` (résumé en bas ou à droite), `animation.js`, `rideau.js`, `presentation.js`, `journee.js`, `moi.js` (adresse et trajet), `calcul.js` (lien avec le moteur), `reglages.js`, `liste.js` et `actualiser.js` (parcours, liste, recherche).
- **Ajouter une fonction** : un nouveau fichier dans `sources/page/` et son nom dans `ordre.txt`. `construire.sh` s'arrête si un fichier est oublié.
- **Ajouter une étape à la présentation** : une ligne dans `sources/page/presentation.js`.
- **Tout refaire**, dans l'ordre : le script de `calcul/`, les 17 tirages (`preparation/part_pointe/LISEZMOI.md`), `bash sources/refaire_donnees.sh`, `python3 preparation/origines_par_commune.py sources/base/donnees_v62.json origines_par_commune.csv`, la solidité, l'effet heure par heure, le CO2 et les accidents, le contrôle sur 12 autres tirages, puis `construire.sh`. Compter environ 5 heures sur 4 cœurs. Le paquet Python `shapely` est nécessaire.
- **Contrôler** : les programmes de `sources/tests/`. La première ligne de chacun dit comment le lancer. À passer en premier : `ouverture.js`, `telephone.js` et `hasard.js` (gestes au hasard).
