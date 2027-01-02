"""python3 lisezmoi107.py <dossier v106> <dossier v107> : présentation, limites et données manquantes de la v107"""
import sys
A, Z = sys.argv[1:3]
def lire(n): return open(f'{A}/{n}', encoding='utf8').read()
def ecrire(n, s): open(f'{Z}/{n}', 'w', encoding='utf8').write(s)
s = lire('LISEZMOI.md')
def r(a, b):
    global s
    if s.count(a) < 1: sys.exit('absent : ' + a)
    s = s.replace(a, b, 1)
r('version 106', 'version 107'); r('simulateur_v106.html', 'simulateur_v107.html')
r('## Ce qui change\n', '''## Ce qui change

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

## Contrôles

Lancés le 02/01/2027, sur ordinateur et sur téléphone simulé.

- @TESTS@
- **Nouveau contrôle** `bruit.js` : niveaux refaits hors de la page pour six situations, adresses au-dessus des deux seuils, bruit qui suit le trafic et les vitesses, aucun débordement dès 360 pixels de large.
- **Comparaison à la carte officielle** refaite à chaque construction (`sources/bruit/controle.js`).
- **Aucun essai sur un vrai téléphone.**

## Rappel de la v106
''')
i = s.index('## Rappel de la v106'); t, s = s[:i], s[i:]
r('\n## Contrôles\n', '\n### Contrôles de la v106\n'); s = t + s
r('| `methode_couts.md`', '| `methode_bruit.md`, `calcul/bruit_parametres.json` | Bruit du trafic (v107) : calcul, valeurs sourcées, comparaison officielle, limites |\n| `methode_couts.md`')
r('@TESTS@', sys.argv[3] if len(sys.argv) > 3 else '@TESTS@')
ecrire('LISEZMOI.md', s)
s = lire('hypotheses_et_limites.md')
r('`methode_couts.md`.', '''`methode_couts.md`.
9. Le bruit (v107) est calculé, jamais mesuré. Il reprend les erreurs du trafic, sous-estimé hors des grands axes, et le même mélange de véhicules partout : `methode_bruit.md`.''')
ecrire('hypotheses_et_limites.md', s)
s = lire('donnees_manquantes.md')
l = next(x for x in s.split('\n') if x.startswith('| 8 |'))
r(l, l + '\n| 9 | Mesures de bruit de quelques jours devant des façades, et part des camions et deux-roues par rue | Page « Bruit » : vérifier les niveaux calculés. Sans effet sur le trafic | Bruitparif, Ville, Département | Une petite rue, une rue de bus, un grand axe |')
ecrire('donnees_manquantes.md', s)
