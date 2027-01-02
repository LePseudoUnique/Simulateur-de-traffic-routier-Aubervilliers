# Fiche « Ma rue » enrichie — modèle réutilisable

Pipeline voirie/simulateur d'Aubervilliers, 1er janvier 2027. Une fiche
par rue ou axe, remplie strictement depuis l'inventaire
mesuré/estimé/manquant, l'export `axes.csv`, les axes surveillés et
les états des lieux du pipeline. Le simulateur n'est pas modifié.

## Règles de remplissage

- **Mesuré** = comptage réel sourcé et daté. **Estimé** = sortie de
  modèle ou lecture de carte, dite comme telle. **Manquant** = aucune
  donnée publique retrouvée, dit comme tel, valeur laissée vide —
  jamais zéro, jamais une fourchette de presse déguisée en mesure.
- Chaque valeur porte source, date, méthode et incertitude. Sans ces
  quatre mentions, la ligne n'est pas « mesurée ».
- Chaque projet est qualifié **favorable / défavorable / mixte /
  incertain** pour la réduction du trafic de transit et l'apaisement,
  avec le mécanisme concret : capacité motorisée réduite ou
  restaurée, attractivité de l'itinéraire, espace rendu aux modes
  doux, fermeture temporaire ≠ aménagement permanent.
- Le risque de report vers les rues résidentielles est toujours
  explicité, y compris quand il est inconnu faute de comptage.
- La fiche se termine par la prochaine source à aller chercher :
  qui détient la donnée, par quel canal, à quelle échéance.

## Structure

### 1. Identité de la rue
- Nom, numéro de route départementale/nationale le cas échéant.
- Tronçon concerné, gestionnaire (Ville, Département, État).
- Rôle dans le réseau : axe de transit, desserte locale, franchissement
  (canal, ferroviaire), rue de quartier des plans Léger/Modéré/Ambitieux.
- État connu daté : régime de circulation actuel, depuis quand,
  échéance connue (source datée).

### 2. Statut mesuré / estimé / manquant
| Statut | Valeur | Source | Date | Méthode | Incertitude |
|---|---|---|---|---|---|
| Mesuré / Estimé / Manquant | véh/jour, sens précisé, ou vide si manquant | organisme, jeu de données, poste | période de comptage ou de modèle | comptage directionnel, capteur permanent, affectation modèle, lecture de carte | marge, représentativité, écarts non résolus |

- Part de poids lourds si comptée.
- Comparaison aux ordres de grandeur publics si écart notable.
- Ce que le simulateur affiche pour cette rue, et avec quelle
  incertitude ±.

### 3. Projets qui apaisent
Pour chaque projet : nom, porteur, calendrier sourcé, mécanisme
(capacité réduite, sens unique motorisé, piste protégée, trottoirs,
végétalisation, fermeture), qualification favorable/mixte, et ce qui
reste à confirmer (délibération, début de travaux, régime définitif).

### 4. Projets qui menacent l'apaisement
Même format : réouverture sans réduction, élargissement réservé
(emplacement réservé PLUi), nouvelle liaison créée par l'immobilier,
capacité restaurée ou augmentée, qualification
défavorable/mixte/incertain, affectation inconnue dite comme telle.

### 5. Risque de report
- Rues résidentielles susceptibles de recevoir le trafic déplacé.
- Déviations annoncées pendant les travaux, comptages de report
  publiés ou absents.
- Contexte perturbant : fermetures voisines qui faussent l'observation.

### 6. Prochaine source à aller chercher
- Donnée manquante prioritaire, détenteur (Département, DRIEAT,
  Ville, Plaine Commune, SGP), canal (open data, demande de données,
  comptage terrain, TomTom MOVE), échéance ou condition préalable
  (ex. attendre la réouverture d'une rue voisine).
- Critère de bascule : la fiche passe à « mesuré » seulement avec
  comptage sourcé et daté.
