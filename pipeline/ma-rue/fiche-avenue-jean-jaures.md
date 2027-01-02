# Fiche « Ma rue » — Avenue Jean-Jaurès (RD932)

Remplie le 1er janvier 2027 depuis l'inventaire mesuré/estimé/manquant,
l'export `axes.csv` et les axes surveillés du pipeline. Aucune valeur
inventée ; le manquant est dit comme tel.

## 1. Identité de la rue

- Avenue Jean-Jaurès, RD932, axe nord-sud majeur d'Aubervilliers,
  carrefour des Quatre-Chemins.
- Rôle : un des trois axes comptés du simulateur (avec République
  RD20 et Victor-Hugo RD901), support du trafic de transit nord-sud.
- État connu daté : requalification des Quatre-Chemins en cours au
  28 décembre 2026 — passage souterrain supprimé, **2×2 voies
  maintenues**, trottoirs 4-5,50 m, pistes 2,20 m (axes surveillés).
  Achèvement non confirmé publiquement au 28 décembre 2026.

## 2. Statut mesuré / estimé / manquant

| Statut | Valeur | Source | Date | Méthode | Incertitude |
|---|---|---|---|---|---|
| **Mesuré** | 10 448 véh/j ouvré sens nord + 8 988 sens sud ≈ **19 400 véh/j**, ~4,7 % PL (TMJ 10 252 + 8 985) | DRIEAT, « Trafic routier moyen journalier en Île-de-France 2022-2024 », postes 103-104 (RN2), CSV `comptages-drieat-2022-2024-aubervilliers.csv` | 18-24 nov. 2024 | Comptage directionnel, 7 jours | Faible sur la semaine comptée ; représentativité annuelle non établie |

- Sous les ordres de grandeur publics de 25 000-40 000 véh/jour :
  l'écart avec la mesure DRIEAT est un fait à garder en tête avant
  de citer un chiffre rond pour cet axe.
- Un comptage réel figure aussi parmi les 6 comptages de calage du
  simulateur (fiches sources, 2022-2024) ; valeur exacte non relue
  dans les fiches le 1er janvier 2027.
- Contexte mesuré : périphérique sud ~85 000-106 000 véh/j par sens,
  A1 ~40 000-96 000, A86 ~34 000-94 000 (DRIEAT 2022-2024, capteurs
  permanents, 2023) — le cadre autoroutier qui alimente le transit,
  pas des axes du simulateur.
- Le transit total d'Aubervilliers (~27 000 voitures/jour) reste une
  **estimation du modèle**, pas un comptage ; le diagnostic PLM 2021
  (MRAe 28 fév. 2024 : 41 % des VL et 61 % des PL en transit) vaut à
  l'échelle de Plaine Commune, pas pour cette avenue.

## 3. Projets qui apaisent

- **Requalification des Quatre-Chemins** : suppression du passage
  souterrain, trottoirs élargis à 4-5,50 m, pistes de 2,20 m.
  Mécanisme : espace rendu aux modes doux et traversées à niveau,
  sans réduction des voies motorisées. Qualification : **mixte** —
  favorable pour piétons et cyclistes, neutre pour la capacité de
  transit tant que les 2×2 voies sont maintenues. À confirmer :
  achèvement et régime définitif du carrefour.

## 4. Projets qui menacent l'apaisement

- **Maintien des 2×2 voies** dans la requalification : la capacité
  motorisée de l'axe de transit nord-sud est conservée, l'attractivité
  de l'itinéraire aussi. Qualification : **neutre à défavorable**
  pour la réduction du transit — ce n'est pas une augmentation,
  mais ce n'est pas un apaisement de la circulation automobile.
- **ZAC du Fort** : boucle connectée à Jean-Jaurès, ~910 logements
  phase 1 et ~920 phase 2, livraisons phase 2 dès 2028 (mémoire du
  projet, génération de déplacements non vérifiée). Mécanisme :
  trafic local nouveau débouchant sur l'axe. Qualification :
  **incertain**, faute de génération de déplacements sourcée.
- Aucun élargissement réservé propre à Jean-Jaurès n'est documenté
  dans les sources du pipeline lues le 1er janvier 2027 — dit comme
  tel, pas comme une absence prouvée.

## 5. Risque de report

- Toute réduction future de capacité sur Jean-Jaurès reporterait
  vers les axes parallèles déjà non comptés (quais du canal,
  Félix-Faure, Anatole-France, tous « manquant », estimés via cartes
  Systra ±15 %) et vers les rues de quartier des plans
  Léger/Modéré/Ambitieux, aucune comptée directement.
- Pendant les travaux des Quatre-Chemins, aucun comptage de report
  publié n'est documenté dans les sources du pipeline.

## 6. Prochaine source à aller chercher

- **Comptage après requalification** : Département / DRIEAT, pour
  mesurer l'effet réel du nouveau carrefour sur les ~19 400 véh/j
  de novembre 2024 — critère d'alerte déjà inscrit aux axes
  surveillés (achèvement confirmé, changement de voies/capacité,
  comptage nouveau ; sources : Département, Ville, Plaine Commune).
- **Valeur exacte du comptage de calage** dans les fiches sources du
  simulateur, à relire pour la confronter au comptage DRIEAT.
- **Génération de déplacements de la ZAC du Fort** : étude d'impact
  publique, avant les livraisons de phase 2 dès 2028.
