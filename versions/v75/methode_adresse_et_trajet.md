# « Et dans ma rue ? » et « Tester mon trajet » (v75)

Estimations du modèle, pas un guidage en temps réel.

## La recherche d'adresse

Source : [Base Adresse Nationale](https://adresse.data.gouv.fr/data/ban/adresses/latest/csv/), fichier du 25 décembre 2026, Licence Ouverte 2.0. 5 139 adresses dans 232 rues. Seuls le numéro, la rue et la position sont gardés : la base ne contient aucun nom d'habitant.

Les adresses sont dans la page. Une adresse tapée ne sort pas de la page et n'est pas gardée quand on la ferme.

Chaque adresse est rattachée à la rue du modèle qui porte son nom, à moins de 150 m. Sinon, à la rue la plus proche : c'est le cas de 585 adresses, et la page le dit.

## Et dans ma rue ?

- **Trafic** : celui du tronçon devant l'adresse, deux sens additionnés. Pour les plans préparés, en pointe moyenne ou en journée, c'est la moyenne de 5 tirages. Avec une rue modifiée, un projet ajouté à un plan ou un plan actualisé, un seul tirage.
- **Plus calme ou plus chargée** : mêmes règles que les commerces, au moins 20 % d'écart et 50 voitures par heure, avec 4 tirages sur 5 dans le même sens.
- **Commerces** : base Sirene, à moins de 300 m. **Écoles et crèches** : OpenStreetMap, chacune rattachée à la rue la plus proche d'elle. Quelques établissements y figurent deux fois, par exemple un collège et son annexe.
- Aucun effet sur les ventes n'est chiffré.

## Tester mon trajet

- **Durée** : somme des temps de passage du modèle, rue par rue, avec les feux et les bouchons de la situation affichée.
- **Le plus rapide** minimise la durée, **le plus court** la distance. Les deux respectent les sens de circulation, les fermetures et les interdictions de tourner. Demi-tour seulement dans une impasse.
- **Avant et après** : le meilleur trajet est cherché dans chaque situation. Les rues suivies peuvent donc changer.
- **Rue fermée à l'adresse** : pour des travaux, le trajet s'arrête au bord et la page donne la distance à finir à pied. Pour un filtre, on entre par un bout de la rue.
- **Arrondi** : 10 secondes sous 10 minutes, 1 minute au-delà.
- **Petit écart** : sous 20 secondes ou 5 %, la page dit que la durée change peu. Sur 250 trajets et 8 cas, un écart annoncé va dans le même sens que les 4 autres tirages dans 99 % des cas ou plus. Ce contrôle ne teste que le hasard des tirages, pas les autres hypothèses.

## Quand le trajet sort de la ville

Les sorties sont celles du réseau du modèle, comme dans `calcul/portes_frontieres.csv`. La sortie conseillée est celle qui donne le total le plus faible : durée du modèle jusqu'à la sortie, puis ligne droite vers la commune avec 30 % de détour à 25 km/h, et 1 minute de plus pour une petite rue. Ces trois valeurs sont des hypothèses, elles ne changent pas la durée affichée.

## Limites

- Les durées n'ont pas été comparées à de vrais trajets en voiture. Sur les lignes de bus, le modèle compte 144 secondes de retard par kilomètre en pointe, contre 118 relevées (v69).
- Le temps pour se garer n'est pas compté.
- Pour une rue précise, le trafic est un ordre de grandeur : écart médian de 35 % sur les repères gardés à part.

## Contrôles

`sources/tests/trajets75.js` (calcul), `sources/tests/moi75.js` (page), `sources/tests/bruit_trajets75.js` (écarts entre tirages).
