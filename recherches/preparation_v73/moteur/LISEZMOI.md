# Moteur figé de la v73

Copie du 27 décembre 2026, identique à `projet auber circu v73/sources/`. Ne pas modifier : travailler sur une copie.

- `moteur_v73.js`, `etats.js`, `donnees_v73.json` (contient `sim.situations`) ; `feux_73.json` : feux et verts.
- Tirages : `projet auber circu v73/tirages/`. 0 à 4 servent à la publication, 5 à 16 aux choix. Ne pas choisir un plan sur 0 à 4.
- Situation : `d.sim = ETAT.sim(d.sim, d.sim.situations.aujourdhui)`, avant de créer le moteur.
- `evalPlan(brins, ctx, itx)` : `tot` = trafic total par brin, en véh/h. 50 passages pour un résultat stable, 20 pour comparer (environ 0,14 % d'écart), 10 pour trier.
- `sim.forbidden_turns` est relu à chaque calcul.
- Trafic régional : tester aussi `projet auber circu v73/sources/plan2/fond_regional_v72.json` (colonnes 17 et 18 des brins). Un plan qui ne tient qu'avec une seule des deux estimations est à écarter.

Plan de référence : 12 sens uniques, `calcul/plan_sens_uniques_73.json`.
