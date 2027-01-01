# TomTom MOVE / Traffic Stats — conditions vérifiées avant tout essai

Vérification du 1er janvier 2027 pour le simulateur de trafic
d'Aubervilliers.
Aucun compte créé, aucun essai activé, aucune clé utilisée. Plan de requêtes
existant : `plan-requetes-tomtom-move.md` (28 décembre 2026).

## Verdict

**Publier : NON en l'état de l'essai gratuit — à confirmer par écrit avant
toute activation.**

L'accord d'évaluation public de TomTom MOVE limite l'essai à l'évaluation
interne et interdit le partage avec des tiers. Publier des cartes ou des
chiffres dérivés sur le simulateur public, même non commercial et même
agrégés, n'est donc pas couvert par les conditions publiques de l'essai.
Il faut une autorisation écrite de TomTom (ou une licence payante / petite
zone / recherche qui l'autorise expressément) **avant** d'activer les
30 jours, sinon l'essai ne servirait qu'à regarder des données qu'on ne
pourrait ni conserver utilement ni publier.

## Ce que disent les sources publiques (consultées le 1er janvier 2027)

### 1. Accord d'évaluation MOVE (le texte qui gouverne l'essai)

Source : « TomTom Online Evaluation Agreement for Traffic Analytics
Products, Route Monitoring & Junction Analytics », PDF hébergé sur
move.tomtom.com (fichier daté 2023, toujours en ligne au 1er janvier 2027) :
https://move.tomtom.com/assets/TomTom%20Evaluation%20Agreement%202023.pdf

- **Usage interne seulement** (clause 2.1) : licence limitée à
  « internal evaluation and testing ».
- **Pas de partage** (clause 2.2) : le produit ne doit en aucun cas être
  utilisé à des fins commerciales ou génératrices de revenus, ni
  « shared with any third party ». Un site public, même citoyen et
  gratuit, partage avec des tiers au sens de cette clause.
- **Tout le reste est interdit** (clause 2.3) : tout usage non expressément
  permis est « strictly prohibited ».
- **Travaux dérivés** (clause 3.2) : interdiction de créer des
  « derivative works » des produits licenciés. La clause vise le produit,
  mais elle ne donne aucun droit positif de publier des résultats dérivés ;
  combinée à 2.1-2.3, elle ferme la porte plutôt qu'elle ne l'ouvre.
- **Benchmark interdit** (clause 3.4) sans approbation écrite préalable.
- **Propriété intellectuelle** (clause 7.1-7.2) : droits de propriété
  intellectuelle et droits de base de données (directive UE) chez TomTom
  et ses concédants ; produit licencié, non vendu.
- **Fin d'essai** (clause 12.5) : à l'expiration, l'accès prend fin. Le
  texte ne dit **rien** sur un droit de conserver les rapports téléchargés
  ni les paramètres dérivés après l'essai : silence = pas de droit accordé
  (clause 2.3).
- **Attribution** : aucune formule d'attribution n'est prescrite dans
  l'accord d'évaluation, précisément parce qu'aucune publication n'y est
  autorisée. La mention à afficher devra venir de l'autorisation écrite.
- **Inscription** (clause 5.3) : email professionnel et nom d'entreprise
  de l'employeur demandés au minimum — un particulier / projet citoyen
  n'est pas le profil prévu par le formulaire ; autre point à faire
  confirmer par écrit.
- **Restrictions d'usage** (clauses 3.3 et 6.1.2) : TomTom peut limiter le
  nombre de requêtes et suspendre l'accès en cas de dépassement des
  limites du « Trial Plan » choisi à l'inscription. Le contenu chiffré de
  ce Trial Plan n'est pas public avant inscription.
- TomTom peut modifier les conditions à tout moment en les publiant sur
  move.tomtom.com, sans notification individuelle (clause 13) : revérifier
  le jour de l'inscription et archiver la version acceptée.

### 2. Documentation Traffic Stats (produit et limites techniques)

Source : documentation TomTom Traffic Stats, consultée le 1er janvier 2027 :
https://docs.tomtom.com/traffic-stats/documentation/product-information/introduction
et https://docs.tomtom.com/traffic-stats/documentation/user-guide/introduction

- Essai gratuit de **30 jours** via le portail MOVE (rapports prêts à
  l'emploi) ou l'API Traffic Stats (clé fournie après inscription MOVE) ;
  Traffic Stats Batch : évaluation de 60 jours sur jeux d'échantillon.
- Données historiques issues de Floating Car Data anonymisées ; analyses
  Route, Area (vitesses, temps de parcours, taille d'échantillon par
  segment) et Area Traffic Density (taille d'échantillon seule).
- Limites par défaut d'une requête : Route Analysis 24 plages de dates,
  24 time-sets, 20 itinéraires, 200 km max ; Area Analysis 1 plage de
  dates (1 an max), 24 time-sets, 1 zone de 20 000 km² max ; time-set
  minimum 15 minutes. Ce sont les limites du produit, **pas** forcément
  celles du Trial Plan gratuit, qui ne sont pas publiques.

### 3. Prix après essai

**Non public.** La page tarifaire TomTom (consultée le 1er janvier 2027,
https://docs.tomtom.com/pricing) ne donne aucun prix pour Traffic Stats :
produit renvoyé vers l'équipe commerciale (« talk to our Sales team »).
Un revendeur (ADCi, page consultée le 1er janvier 2027,
https://www.adci.com/tomtom-traffic-analytics) indique une licence au
« cost per directional mile », fonction de l'itinéraire, des dates et des
time-sets — sans tarif chiffré. Aucun prix « petite zone » ou
non-commercial public n'a été trouvé.

## Ce qui n'est pas public (à ne pas deviner)

- Limites chiffrées du Trial Plan gratuit (nombre de rapports, taille de
  zone, historique accessible) avant inscription.
- Droit de conserver rapports, exports et paramètres dérivés après les
  30 jours : absent de l'accord public.
- Droit de publier agrégats, cartes ou chiffres dérivés, même non
  commerciaux : absent, et contredit par les clauses 2.1-2.2.
- Formule d'attribution à afficher en cas de publication autorisée.
- Prix après essai, licence petite zone / recherche / non-commerciale,
  durée minimale d'engagement.
- Éligibilité d'un particulier sans entreprise au formulaire MOVE.

## Requêtes prioritaires pour les rues manquantes

Rappel de l'inventaire du 1er janvier 2027 : aucune rue de quartier
comptée ; quais du canal, Félix-Faure et Anatole-France manquants ; Landy
sans comptage après réouverture. Si l'autorisation écrite est obtenue,
lancer dans cet ordre (détail dans `plan-requetes-tomtom-move.md`) :

1. **R1 — Area Analysis, Aubervilliers + marge 500 m, semaine type
   récente** (4 semaines ouvrées hors vacances), time-sets horaires
   6 h-22 h + nuit, export Shape + JSON **avec taille d'échantillon par
   segment**. Couvre d'un coup quais, Félix-Faure, Anatole-France et
   toutes les rues des plans Léger/Modéré/Ambitieux, avec le moyen de
   repérer les segments à échantillon trop faible.
2. **R3 — Même zone, semaine du comptage DRIEAT (18-24 nov. 2024)** :
   relier volumes relatifs FCD et comptage absolu Jean-Jaurès
   (≈19 400 véh/j) pour estimer un taux de pénétration par type de voie,
   sans jamais présenter l'échantillon comme un comptage.
3. **R2 — Avant/après Landy** (même saison 2025 vs janvier-février 2027,
   mêmes time-sets) : effet réel de la remise en double sens du
   19 décembre 2026, axe par axe, reports compris.
4. **R4 — Route Analysis des traversées de transit** (Villette → A86,
   Saint-Denis → Quatre-Chemins, porte d'Aubervilliers → La Courneuve,
   raccourcis résidentiels), pointes et nuit, y compris semaine Heurtault
   fermée vs après réouverture (~8 janvier 2027).
5. **R5 — Centre-ville fin, tranches de 15 min aux pointes** si quota
   restant : rues du plan de sens uniques, là où l'échantillon FCD est le
   plus faible.

Préparer polygones, itinéraires et périodes **avant** l'activation :
les 30 jours ne se récupèrent pas.

## Questions exactes à poser à TomTom avant activation

Questions types, en anglais (langue de l'accord), pour un projet
citoyen non commercial sur une zone de 5,8 km² :

1. "I run a free, non-commercial public website simulating road traffic
   in Aubervilliers, France (5.8 km²). Am I eligible for the MOVE /
   Traffic Stats 30-day trial as an individual, without a company?"
2. "During the trial, may I publish aggregated, derived results (maps,
   per-street figures, calibrated model parameters) on that public
   website, with attribution? The evaluation agreement limits use to
   internal evaluation and prohibits sharing with third parties — is
   there a written authorisation or licence covering non-commercial
   public publication?"
3. "After the trial ends, may I keep the downloaded reports and the
   derived parameters, and keep them published? For how long?"
4. "What attribution wording do you require on published derived
   results?"
5. "What are the exact limits of the free Trial Plan (number of reports,
   area size, date ranges, historical depth)?"
6. "Is there a small-area, research or non-commercial licence for a
   single 5.8 km² municipality, and at what price? If pricing is per
   directional mile, what would the R1-R4 queries above cost?"
7. "May derived figures be shared with the municipality, Plaine Commune
   and the Département in a public consultation?"

Ne pas activer l'essai avant réponse écrite aux questions 1 à 3 au
minimum. Si la réponse est non, l'alternative reste les comptages
propres (demande au Département, Telraam) et l'open data DRIEAT déjà
collecté par le pipeline.
