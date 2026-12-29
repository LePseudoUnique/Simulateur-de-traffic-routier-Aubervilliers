# Collecteur des temps de bus, version 1 (29/12/2026)

Il relève les prochains passages de 13 lignes de bus d'Aubervilliers et en tire les temps réels entre arrêts, heure par heure. Rien à installer à part Python 3.

## Installer (une seule fois)

1. Télécharge `collecteur_bus_v1.zip` et double-clique dessus. Range le dossier `collecteur_bus_v1` dans ton dossier personnel (la petite maison dans le Finder). Évite Bureau et Documents s'ils sont synchronisés avec iCloud.
2. Ouvre l'application **Terminal** et tape :

```
cd ~/collecteur_bus_v1
python3 collecteur_bus.py cle
```

Colle ta clé PRIM puis Entrée, deux fois. Rien ne s'affiche, c'est normal. La clé va dans le Trousseau du Mac : elle n'est dans aucun fichier. Si le Mac propose d'installer les « outils de ligne de commande », accepte, puis recommence.

3. Teste, en journée de préférence :

```
python3 collecteur_bus.py verifier
```

Ce test fait 2 requêtes. Il affiche les lignes trouvées, les champs remplis, le poids d'une réponse et le volume par jour. Copie ce texte dans la conversation : il ne contient pas ta clé.

## Collecter

```
cd ~/collecteur_bus_v1
bash collecter.sh
```

- **Branche le MacBook Air sur le secteur et laisse l'écran ouvert.** Le script empêche la mise en veille automatique, mais fermer le capot endort le Mac et arrête les relevés. L'écran peut s'éteindre.
- Laisse la fenêtre du Terminal ouverte. Pour arrêter : Ctrl-C. Pour reprendre : la même commande, les données s'ajoutent.
- Les relevés se font de 5 h 30 à 22 h 30, toutes les 90 secondes. La nuit, le script attend.
- Après un redémarrage du Mac, il faut relancer la commande.
- `donnees/journal.txt` note chaque relevé, chaque erreur et chaque trou.

**Quand ?** Commence dès maintenant pour vérifier que tout tient. Les jours à garder pour le calage commencent le lundi 4 janvier 2027 : avant, ce sont les vacances de Noël. Vise au moins deux semaines d'école, donc avant les vacances d'hiver du 6 février.

## Récupérer les résultats

```
python3 collecteur_bus.py analyser
```

- `donnees/synthese_par_heure.csv` : temps médian, quart rapide et quart lent, par tronçon, heure et type de jour.
- `donnees/temps_entre_arrets.csv` : chaque trajet de bus mesuré.
- `donnees/bus_AAAA-MM-JJ.csv.gz` : les relevés bruts, à garder.

Dépose le dossier `donnees` compressé dans la conversation du projet.

## Ce qui change par rapport au script de Muse

| Problème | Correction |
|---|---|
| Chaque ligne vue toutes les 15 minutes | Une seule requête « globale » couvre toutes les lignes, toutes les 90 secondes |
| Le numéro de course était pris pour un bus | Voir ci-dessous |
| Clé cherchée dans le « coffre Muse » | Trousseau du Mac |
| Quota non suivi | Compteur gardé sur disque, arrêt à 900 requêtes par jour et par API, pause de 15 minutes si PRIM dit stop |
| Répétitions supprimées, donc on ne savait plus quand un bus avait été vu pour la dernière fois | Chaque relevé est gardé pour les bus attendus dans les 12 minutes |
| 10 lignes | 13 : ajout de 45, 249 et 250, déjà utilisées par le simulateur |

**Le numéro de course.** PRIM prévient que la RATP ne donne pas de vrai numéro de course mais un compteur technique [1]. L'exemple de Muse le confirme. Sur la 150, vers minuit, un bus est attendu à André Karman à 00:22:43 sous le numéro 117, puis à Mairie d'Aubervilliers à 00:26:14 sous le numéro 116. Suivre le numéro 117 donne 16 minutes au lieu de 3 min 31. La méthode du paquet (« pour chaque course, arrêt suivant moins arrêt ») donnerait donc des temps faux.

Ici, le numéro sert seulement à suivre un passage à un même arrêt. L'heure retenue est la dernière annoncée avant le passage. Les départs de deux arrêts qui se suivent sont ensuite associés dans l'ordre, en supposant que les bus d'une ligne ne se doublent pas.

## Limites

- **Ce ne sont pas des positions GPS.** L'heure est la dernière estimation de l'exploitant, prise au plus 3 minutes avant le passage. Au-delà, le passage est écarté.
- **Temps de bus, pas de voiture.** Le temps va de départ à départ, arrêt compris. C'est un signal de congestion.
- **Les horaires prévus sont absents** des réponses vues la nuit du 28 au 29 décembre. Le retard se mesurera avec les horaires publiés (GTFS). `verifier` dira si c'est pareil en journée.
- **Le poids de la réponse globale n'est pas connu**, car je n'ai pas de clé pour l'essayer. Si elle échoue trois fois de suite, le script passe une heure sur les lignes 150, 170 et 173, chacune relevée toutes les 3 min 30 : c'est moins précis, et plus de passages seront écartés.
- Des temps supérieurs à une marche à 4 km/h (plus une minute) sont écartés, comme ceux au-dessus de 50 km/h.

## Modifier

- `lignes.csv` : lignes suivies.
- `reglages.json` : heures, fréquence, plafond, dates de vacances.
- `paires_arrets.csv` : les 177 tronçons entre arrêts, repris du simulateur v87 (`preparation/files_attente_v69/hop.json`). La 153 et la 330 sont collectées mais n'y ont pas encore de tronçon.

## Essais faits

`python3 tests/test_collecteur.py`, avec un faux serveur et les deux vraies réponses captées par Muse : lecture, clé absente des fichiers, quota, pannes, fichier coupé. Une journée simulée de la ligne 150, avec des numéros façon RATP, des bus groupés et 3 % de passages manquants, retrouve 769 temps sur 788, avec un écart médian de 4 secondes. L'erreur des annonces y est supposée (4 secondes ou plus juste avant le passage), donc ce chiffre valide le calcul, pas la précision réelle. L'accès réel à PRIM et le Trousseau n'ont pas été essayés.

## Sources

1. PRIM, « Prise en compte de la réponse » : https://prim.iledefrance-mobilites.fr/en/aide-et-contact/documentation/prise-en-main-des-api/prise-en-main-des-api-prochains-passages/prise-en-compte-de-la-reponse
2. PRIM, requête globale, 1 000 requêtes par jour par défaut : https://prim.iledefrance-mobilites.fr/en/apis/idfm-ivtr-requete_globale
3. PRIM, requête ligne : https://prim.iledefrance-mobilites.fr/fr/jeux-de-donnees/idfm-ivtr-requete_ligne (quota non indiqué ; 1 000 par jour relevé sur un compte par un tiers : https://github.com/leolesimple/HORIZN/issues/36)
4. Codes des lignes, vérifiés le 29/12/2026 : jeu « referentiel-des-lignes », https://data.iledefrance-mobilites.fr
5. Vacances, zone C : https://icalendrier.fr/vacances/zone-c
6. Licence des données : ODbL selon la description officielle de l'API (swagger), « Licence Mobilité » selon la page du site. À trancher avant de publier les données.
