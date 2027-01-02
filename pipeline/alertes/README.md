# Alertes de changement d'axe — Aubervilliers

Mécanisme de suivi des axes du pipeline, état au 1er janvier 2027.
Objectif : ne retenir que ce qui change vraiment sur un axe —
réouverture, fermeture, capacité, échéance — sans bruit. Cette pièce
ne programme rien et n'envoie aucun message : elle définit l'état
connu daté de chaque axe, les sources à revérifier et le critère qui
fait d'un fait nouveau une alerte.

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

## Format d'une alerte

Court, une alerte = un fait :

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

## Utilisation dans le suivi

- À chaque revérification, comparer les sources publiques à l'état
  connu daté du CSV et ne retenir que les alertes au sens du critère
  ci-dessus. Le CSV est mis à jour à chaque changement confirmé.
- Un comptage nouveau déclenche à la fois une alerte et, après
  validation, le passage de l'axe à « mesuré » dans l'inventaire
  (comptage sourcé et daté uniquement).
- Les échéances longues (rue du Port début 2028, République vers
  2027, gare ligne 15 Est en 2031, concertation Landy en 2027)
  restent dans le CSV pour le suivi périodique.
