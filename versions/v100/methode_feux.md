# Les feux et les capacités (v73)

## Ce qui n'allait pas

Dans la v72, tous les feux laissaient passer la même part de la capacité d'une rue. Une petite rue qui débouche sur un boulevard paraissait donc fluide. Les petites rues attiraient trop de voitures, et le modèle trouvait trop facile de les apaiser.

## Ce que calcule la v73

1. **Un feu par carrefour.** Les feux à moins de 35 m l'un de l'autre sont regroupés. Les rues qui arrivent au carrefour sont rangées en phases : celles qui se font face passent ensemble.
2. **Un vert par rue.** Le vert est partagé selon le trafic de chaque phase, avec la formule de Webster (1958), la méthode classique de réglage des feux. Un cycle dure 80 secondes, chaque phase perd 5 secondes et reçoit au moins 6 secondes de vert.
3. **Un débit par feu.** Une voie laisse passer 1 600 voitures par heure de vert. Une petite rue qui a 6 secondes de vert sur 80 laisse donc passer environ 120 voitures par heure.
4. **L'attente.** Elle suit la formule du Highway Capacity Manual, le manuel américain de référence : le rouge, puis la file si trop de voitures arrivent. Une file plus longue que la rue bloque une partie du carrefour précédent.
5. **Des vitesses pratiquées.** Dans une petite rue, une voiture roule moins vite que la limite : 2 secondes de plus tous les 10 mètres environ dans une rue étroite.

**Note v80.** Le partage du vert vient de la v73 et n'a pas été refait. La formule de Webster partage le vert selon les proportions entre rues : baisser tout le trafic du même pourcentage ne le change pas.

Les durées de cycle, de vert minimal et de débit sont des valeurs courantes, pas des relevés d'Aubervilliers. **Les vrais réglages des feux restent à demander à la mairie ou au Département.**

## Quelle attente compte dans le choix de la route

L'attente aux feux et les files comptent quand une voiture choisit son trajet. Le retard supplémentaire relevé sur les horaires de bus compte dans les durées affichées, mais pas dans ce choix : quand on l'y met, l'écart avec les comptages réels passe d'environ 9 % à 20 %.

## Contrôles

Chiffres de la v80, avec une heure de pointe à 7 % de la journée. Avant et après : `methode_heure_de_pointe.md`.

| Contrôle | Résultat |
|---|---|
| 6 comptages réels utilisés pour le réglage | écart moyen 9,7 %, médian 1,6 % |
| Les mêmes, en cachant tour à tour l'axe contrôlé | écart moyen 40,8 % |
| 13 comptages et estimations gardés à part | écart médian 20,2 %, sous les 25 % visés |
| 6 temps de trajet du soir relevés sur Google par Systra pour le Département (éléments de diagnostic technique) | 5 sur 6 dans la fourchette relevée |

Le sixième est la rue du Goulet : 4,7 minutes dans le modèle, 4 dans l'étude. Le modèle est donc proche là où il a des mesures, et incertain ailleurs.

**Rue Sadi Carnot vers le boulevard Félix Faure.** Cet exemple de terrain n'a pas servi au réglage. Le modèle y compte environ 125 voitures par heure pour 160 possibles. L'attente y reste de 2 à 3 minutes, loin des 10 à 15 feux constatés certains jours. Le modèle décrit une heure de pointe moyenne, sans accident, ni double file, ni piétons sur le passage.

**Rue André Karman.** Le modèle n'y voit que 18 % de voitures en plus depuis la fermeture de l'avenue de la République. Sur place, la déviation est ressentie comme massive. Aucun comptage ne date d'après la fermeture : un comptage sur cette rue serait le plus utile de tous.

