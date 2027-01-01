# Alertes de changement d'axe — Aubervilliers

Pièce du pipeline voirie, 1er janvier 2027. Objectif : entre les
veilles, ne signaler à Léo que ce qui change vraiment sur un axe —
réouverture, fermeture, capacité, échéance — sans bruit. Aucun message
n'est envoyé par cette pièce, rien n'est programmé ici : c'est le
mécanisme, testable, que les veilles existantes utilisent.

## Axes surveillés et état connu daté

Le détail est dans `axes-surveilles.csv` (une ligne par axe : état
connu, date de l'état, échéance, sources à revérifier, critère
d'alerte, qualification transit). État au 1er janvier 2027 :

- **Rue Heurtault** — barrée (Chemin Vert – Nicolas Rayer), réouverture
  attendue vers le **8 janvier 2027**, sans réduction annoncée.
  C'est l'alerte la plus proche.
- **Rue du Landy (RD20)** — double sens restauré le 19 décembre 2026
  sur Félix-Faure–Heurtault ; voies, capacité et comptages après
  réouverture introuvables publiquement ; ERD022 (élargissement sud
  28 m) affectation inconnue ; concertation Département jusqu'en 2027.
- **Rue du Port** — sens unique temporaire depuis le 19 octobre 2026,
  ~16 mois.
- **Rue Ernest-Prévost** — végétalisation octobre 2026 – mars 2027,
  régime de janvier 2027 non précisé.
- **Jean-Jaurès (RD932) Quatre-Chemins** — requalification, 2×2 voies
  maintenues, achèvement non confirmé.
- **République (RD20)** — projet de sens unique motorisé vers 2027,
  gare ligne 15 Est annoncée 2031.
- **Quais du canal, Félix-Faure, Anatole-France** — aucun comptage
  public, estimés Systra ±15 % : l'alerte serait un premier comptage
  sourcé et daté.

## Sources publiques à revérifier, par axe

- Page travaux de la Ville d'Aubervilliers et arrêtés municipaux :
  Heurtault, Port, Ernest-Prévost, Landy (état terrain).
- Département de la Seine-Saint-Denis : Landy/RD20, République,
  Jean-Jaurès (chantier, capacité, concertation).
- Plaine Commune : PLUi et emplacements réservés (ERD022 et autres),
  délibérations.
- DRIEAT / data.gouv : nouveaux comptages (collecte du pipeline).
- SGP / Grand Paris Express : gare ligne 15 Est et fermetures liées.

Chaque revérification note la date de publication de la source, pas
seulement la date de consultation.

## Critère d'alerte — pas de bruit

On alerte seulement si, par rapport à l'état connu daté du CSV, l'un
de ces trois changements est établi par une source datée :

1. **Changement d'état** : réouverture, fermeture, sens unique créé
   ou levé, fin de chantier confirmée.
2. **Changement de capacité** : voies ajoutées/retirées, élargissement
   activé, comptage nouveau qui déplace la valeur connue.
3. **Changement d'échéance** : date annoncée avancée, repoussée ou
   précisée (ex. Heurtault ne rouvre pas le 8 janvier).

Pas d'alerte pour : republication sans changement, rumeur sans source,
travaux déjà connus, article de presse sans fait nouveau. Si une
échéance passe sans confirmation publique (Heurtault le 9 janvier
sans annonce), c'est une alerte « échéance passée sans confirmation »,
pas un silence.

Après alerte, la ligne du CSV est mise à jour (nouvel état, nouvelle
date) : le même fait ne ré-alerte jamais.

## Format du message à Léo

Court, texte seulement, une alerte = un fait :

> **Alerte axe — rue Heurtault** : rouverte le 8 janvier 2027, double
> sens restauré, aucune réduction annoncée. Qualification transit :
> défavorable/neutre (retour de capacité, report possible depuis les
> rues voisines). Source : page travaux Ville, publiée le [date].

Toujours : axe, fait daté, qualification **favorable / défavorable /
mixte / incertain** pour la réduction du trafic de transit avec le
mécanisme concret (capacité, attractivité, risque de report vers les
rues résidentielles), source citée avec sa date, incertitude signalée
si elle existe. Distinguer fermeture temporaire et aménagement
permanent.

## Comment les veilles l'utilisent

- **Veille quotidienne jusqu'au 18 janvier 2027 inclus** (déjà
  programmée, chaque matin) : à chaque passage, revérifier les axes
  du CSV dans leurs sources, comparer à l'état connu daté, et
  n'envoyer que les alertes au sens ci-dessus ; une ligne « rien n'a
  bougé » sinon. Heurtault vers le 8 janvier et Landy en priorité.
  Le CSV est mis à jour à chaque changement confirmé.
- **Veille hebdomadaire du lundi** : reprend les alertes de la semaine,
  les qualifie dans le contexte transit, met à jour le radar
  d'apaisement seulement si un fait, un statut ou une échéance a
  changé.
- **Tableau de bord mesuré/estimé/manquant** : un comptage nouveau
  déclenche à la fois une alerte et le passage de l'axe à « mesuré »
  (comptage sourcé et daté uniquement).

## Après le 18 janvier 2027

La veille quotidienne s'arrête comme prévu ; le mécanisme ne
disparaît pas. Le CSV reste la référence d'état daté, revérifié par
la veille du lundi. Si Léo veut des alertes entre lundis après le
18 janvier, il faudra le lui demander explicitement et programmer
une revérification dédiée — rien n'est prolongé automatiquement.
Les échéances longues (Port début 2028, République vers 2027, gare
2031, concertation Landy 2027) restent dans le CSV pour la veille
hebdomadaire.
