"""python3 lisezmoi106.py <LISEZMOI.md de la v105> <LISEZMOI.md à écrire>"""
import sys
s = open(sys.argv[1], encoding='utf8').read()
def r(a, b):
    global s
    if s.count(a) < 1: sys.exit('absent : ' + a)
    s = s.replace(a, b, 1)
r('version 105', 'version 106'); r('simulateur_v105.html', 'simulateur_v106.html')
r('## Ce qui change\n', '''## Ce qui change

**Les calculs de trafic et les effets des plans sont ceux de la v105.** Les détails ont une nouvelle page, « Coût ».

- **Un ordre de grandeur, pas un devis** : 5 200 à 96 000 € pour les 12 sens uniques, 24 000 à 90 000 € pour les 15 filtres, 52 000 à 210 000 € pour les 35 filtres.
- **Ce qui est compris et ce qui ne l'est pas**, côte à côte, sans rien à déplier.
- **Une comparaison** avec un vrai chantier à Aubervilliers, la rue du Landy.
- **Jusqu'où s'y fier** : chaque élément est noté solide, moyen ou fragile, puis cinq limites sont expliquées.
- **Ce qui n'est pas chiffré est dit** : projet de l'avenue de la République, ligne 15, travaux datés, fermetures.

Le nombre de panneaux et de potelets par rue est une hypothèse. Calcul, sources et limites : `methode_couts.md`. Pour changer un prix ou une quantité : `calcul/couts_prix.csv` et `calcul/couts_regles.json`. Aperçus : `apercu/v106_*.png`.

## Contrôles

Lancés le 02/01/2027, sur ordinateur et sur téléphone simulé.

- **Toutes les séries de contrôles passent** (`sources/tests/tous.sh`).
- **Nouveau contrôle** `couts.js` : prix refaits à la main, total de chaque plan, rues changées une par une, limites visibles, aucun débordement de 360 à 1 440 pixels de large.
- **Détails conservés** : `details.js` compare la v106 à la v105. Deux textes diffèrent, tous voulus : le nombre de sources et le numéro de version.
- **Aucun essai sur un vrai téléphone.**

## Rappel de la v105
''')
i = s.index('## Rappel de la v105'); t, s = s[:i], s[i:]
r('\n## Contrôles\n', '\n### Contrôles de la v105\n'); s = t + s
r('| `methode_co2_arbres.md`', '| `methode_couts.md`, `calcul/couts_prix.csv`, `calcul/couts_regles.json` | Coût des aménagements (v106) : calcul, prix sourcés, quantités supposées, limites |\n| `methode_co2_arbres.md`')
open(sys.argv[2], 'w', encoding='utf8').write(s)
