# Simulateur d'Aubervilliers, version 67

La v66, avec les voitures des habitants et les emplois placés dans les bons quartiers. Aucune version précédente n'a été modifiée. Ouvrir `simulateur_v67.html` dans un navigateur. Le fichier est autonome.

## Ce qui change

- **Voitures des habitants** : chaque quartier INSEE (28) a son vrai nombre de voitures, d'après le recensement 2023. Avant, environ un trajet sur quatre partait du mauvais quartier. Total inchangé : environ 17 250 voitures.
- **Emplois** : placés d'après la base Sirene de décembre 2026.
- **Nouvelle carte « Voitures des habitants »** : voitures, part des ménages équipés et fiabilité, par quartier.
- **Tout est recalculé** : 17 tirages, sens uniques, deux plans de filtres, étude du bouton « Recalculer le plan ».

Les filtres de chaque plan sont ceux de la v66. Le plan complet reste affiché à l'ouverture.

## Résultats à l'heure de pointe

Estimations du modèle, moyenne de 5 tirages ± écart type.

| | 74 filtres | 26 filtres | 26 filtres et 20 km/h |
|---|---|---|---|
| Transit dans les rues de quartier | -28 % ± 4 | -24 % ± 4 | -28 % ± 4 |
| Durée des trajets en voiture dans la ville | +186 % ± 33 | +14 % ± 3 | +19 % ± 3 |
| Voitures dans la ville | -11,3 % ± 0,4 | -2,1 % ± 0,3 | -2,4 % ± 0,5 |
| Habitants avec au moins 10 % de trafic en plus autour de chez eux | 44 % | 21 % | 21 % |
| Habitants avec au moins 10 % de trafic en moins | 32 % | 9 % | 19 % |

74 filtres et 20 km/h : transit -25 % ± 3, durée +232 % ± 42, habitants 42 % en plus et 34 % en moins.

En v66 : transit -41 % et durée +51 % avec 74 filtres, -29 % et +9,6 % avec 26 filtres.

En heure creuse, le plan complet garde un avantage sur le transit : -42 % ± 6 contre -29 % ± 11, avec une durée de +100 % contre +6 %.

## Limites

- **La durée de +186 % n'est pas à lire au point près.** Quelques rues, comme Jacques Salvator et Charron, dépassent trois fois leur capacité dans le modèle ; la formule d'encombrement s'emballe alors. Le sens est fiable, pas la valeur.
- **Les comptages ne départagent pas la v66 et la v67.** Écart moyen sur les 6 comptages réels : 921 puis 773 véhicules par jour. Écart médian sur 31 estimations Systra : 31 % puis 40 %. Contrôle « axe caché » : 23 % puis 28,5 %, au-dessus du seuil de 25 %.
- Emplois : milieu de la tranche d'effectif, et 25 % des agents de la mairie comptés à l'hôtel de ville. Ce sont des hypothèses.
- Le réseau n'a que 460 carrefours : les voitures d'un quartier partent de quelques points.
- La solidité du plan à 26 filtres face aux autres hypothèses n'est pas testée. Celle du plan complet l'est : il tient dans 0 % des 9 cas.
- Les filtres sont à vérifier sur place : secours, livraisons, accès des riverains.

## Vérifications

- La page redonne les moyennes et écarts types du script, pour les trois aménagements d'origine, en pointe et en heure creuse.
- Deux calculs séparés du plan à 26 filtres donnent -24 et -25 % de transit, et +14 % de durée. L'écart vient des réglages recalculés en v67.
- Page parcourue sur écran d'ordinateur et de téléphone simulé, sans erreur. Pas de test sur un vrai téléphone.

## Fichiers

- `voitures_par_quartier.csv`, `origines_par_commune.csv`, `plan_par_rue.csv` : tableaux
- `methode_voitures_habitants.md` : méthode et sources de la correction
- `methode_recalcul.md`, `methode_indicateurs.md`, `regle_choix_du_plan.md` : repris de la v66 (deux notes ajoutées)
- `calcul/` : script (`python3 etude_circulation_aubervilliers_67.py`), données et résultats
- `tirages/` : 17 tirages de trajets ; 0 à 4 sont publiés
- `sources/` : `bash construire67.sh sortie.html` reconstruit la page ; `refaire_donnees.sh` refait d'abord les données si le calcul change
- `preparation/` : programmes qui ont produit `quartiers_67.json` (données brutes non fournies)
