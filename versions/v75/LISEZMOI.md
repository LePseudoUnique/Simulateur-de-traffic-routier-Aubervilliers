# Simulateur d'Aubervilliers, version 75

Outil réalisé par Léo Hardi-Bost.

Ouvrir `simulateur_v75.html` dans un navigateur. Le fichier est autonome. Aucune version précédente n'a été modifiée.

## Ce qui change

- **Et dans ma rue ?** On tape son adresse. La carte y va et dit si la rue devient plus calme ou plus chargée, avec les commerces et les écoles à moins de 300 m.
- **Tester mon trajet.** D'une adresse à une autre : le trajet le plus rapide, bouchons compris, et le plus court, avant et après les changements, en minutes et en mètres.
- **Les deux suivent vos changements.** Rue fermée, sens inversé, filtre, projet, plan actualisé : la réponse est recalculée à chaque fois.
- **Trajet qui sort de la ville.** Dans ce cas seulement, on choisit par quelle rue sortir ou entrer. Une sortie est conseillée. La durée ne compte que la partie simulée.
- **Vie privée.** La recherche se fait dans la page. Rien n'est envoyé ni enregistré.
- **Commerces.** Nouveau symbole, une petite boutique carrée. Le bilan n'est chiffré sous la carte que si plus de commerces ont une rue plus calme que plus chargée. Sinon, un lien « Commerces : voir le détail » mène au tableau complet.

**Le calcul du trafic n'a pas changé** : le moteur est le même fichier qu'en v74, et tous les résultats publiés sont repris tels quels.

Méthode et limites des deux fonctions : `methode_adresse_et_trajet.md`.

## Les trois plans de sens uniques, ville d'aujourd'hui, heure de pointe

Estimations du modèle, moyenne de 5 tirages ± écart type.

| Plan | Transit de quartier | Durée des trajets en ville | Durée des bus | Rue qui se charge le plus |
|---|---|---|---|---|
| **12 rues (par défaut)** | -17 % ± 7 | +1,0 % ± 0,5 | +0,6 % | Rue des Cités, de 89 à 183 voitures par heure |
| 12 rues + boucle Karman | -18 % ± 8 | +2,3 % ± 1,0 | +2,1 % | Rue des Cités, de 89 à 185 |
| 13 rues, sans rue de déviation | -13 % ± 5 | -0,3 % ± 0,4 | +0,2 % | Rue Paul Doumer, de 57 à 133 |

- **La boucle soulage surtout une rue** : rue André Karman, de 128 à 47 voitures par heure. Le transit total ne baisse pas nettement plus, et les trajets dépassent l'objectif de durée.
- **Avec une fermeture définitive de la traversée**, aucun des trois plans ne ramène nettement le transit sous celui de la traversée rouverte. Les chiffres sont dans `regle_choix_du_plan.md`.

## Ce que le chantier a changé

La présentation compare la ville d'aujourd'hui à l'avant-chantier : +22 % ± 10 de transit dans les rues de quartier et +3,7 % ± 0,7 de durée. Les rues qui se chargent le plus sont Bernard et Mazoyer (de 64 à 271 voitures par heure), Édouard Poisson (de 130 à 251) et Chapon (de 163 à 213).

## Limites

- **Les durées de trajet n'ont pas été comparées à de vrais trajets en voiture.** Elles servent surtout à comparer avant et après.
- 585 adresses sur 5 139 sont dans une allée ou une résidence absente du modèle : la page prend la rue la plus proche et le dit.
- Toutes les limites de la v73 restent valables. Écart médian de 35 % sur les repères gardés à part : un chiffre pour une rue précise est un ordre de grandeur.
- **Aucun comptage ne date d'après la fermeture de l'avenue de la République.** Le modèle compte environ 128 voitures par heure rue André Karman, sans doute trop peu.
- La solidité des deux nouvelles variantes face aux autres hypothèses n'est pas testée.
- La boucle Karman est à vérifier sur place : largeur pour les camions, bennes et secours, vélos, entrées de parking.
- Avec une rue modifiée, les chiffres et les voitures animées viennent d'un seul tirage.
- Aucune donnée TomTom n'est utilisée.

## Vérifications

- Les 5 139 adresses trouvent une rue, à 6 m en médiane et 148 m au plus.
- 1 500 trajets tirés au hasard : tous existent, aucun n'emprunte une rue fermée. Durées identiques à celles d'un autre algorithme sur 59 trajets.
- Rue fermée ou inversée à la main : le trajet change, dans le calcul et dans la page.
- Écart de durée annoncé : il va dans le même sens sur les autres tirages dans 99 % des cas ou plus.
- Aucune requête réseau, rien d'écrit dans le navigateur, adresse absente de l'état de la page.
- La page et le calcul séparé donnent les mêmes trafics, rue par rue. 35 filtres rouverts, 35 alertes. 56 combinaisons de calques sans erreur.
- Essais sur écran d'ordinateur et de téléphone simulé. Pas de test sur un vrai téléphone.

## Fichiers

- `methode_adresse_et_trajet.md` : les deux nouvelles fonctions. `methode_animation.md` : voitures animées, rideau, présentation. Les autres `methode_*.md` viennent de la v73.
- `plan_par_rue.csv` : plan par défaut et filtres. `variantes_par_rue.csv` : les trois plans de sens uniques.
- `calcul/` : script et données de la v73, inchangés, plus `variantes_sens_uniques.json`
- `sources/` : la page et le moteur. `tirages/` : les 17 tirages de trajets. `preparation/` : traces des études et de l'ancienne interface.

## Faire évoluer l'outil

- **Mettre à jour les adresses** : `sources/adresses75.py` avec les fichiers récents de la Base Adresse Nationale, puis `construire75.sh`.
- **Régler les deux fonctions** : `MOI` et `SORTIE` dans `sources/moi.js`, `R` au début de `sources/trajet.js`.
- **Changer le plan par défaut** : `defaut` dans `calcul/variantes_sens_uniques.json` (`1` = 12 rues, `1b` = avec la boucle, `1c` = 13 rues). Puis `bash sources/construire75.sh sortie.html`, sans refaire le calcul.
- **Ajouter une variante** : un bloc dans ce même fichier, puis `situations.sh` et `construire75.sh`.
- **Changer l'état d'une rue** (travaux, sens, fermeture) : une ligne dans `calcul/etat_des_rues.csv`, puis `situations.sh` et `construire75.sh`.
- **Changer la page** : `sources/ui.html`, et un fichier par fonction : `calques.js`, `animation.js`, `rideau.js`, `presentation.js`, `actualiser.js`, `rues.js`, `moi.js` (panneau), `trajet.js` (calcul).
- **Ajouter une étape à la présentation** : une ligne dans `sources/presentation.js`.
- **Tout refaire** : `python3` sur le script de `calcul/`, `bash sources/refaire_donnees.sh`, puis `construire75.sh`. Le paquet Python `shapely` est nécessaire.
- **Contrôler** : les programmes de `sources/tests/`.
