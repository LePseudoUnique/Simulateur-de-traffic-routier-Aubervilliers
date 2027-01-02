# Installer le relais des bus dans Google Apps Script

À faire une fois, sur un ordinateur : l'éditeur Apps Script est peu pratique sur téléphone. Ensuite, le simulateur lit les bus sur tous les appareils.

Utilise un compte Google **personnel** : un compte d'entreprise peut interdire l'accès à « Tout le monde ».

1. Crée une feuille sur https://sheets.new et nomme-la « Bus Aubervilliers ». Ouvre **Extensions > Apps Script**.
2. Efface le code affiché, colle tout le contenu de `Code.gs`, enregistre.
3. À gauche, **Paramètres du projet** (roue dentée), tout en bas, **Propriétés du script** : ajoute `CLE_IDFM` et ta clé IDFM (PRIM). Enregistre.
4. Reviens à l'éditeur, choisis la fonction **installer** en haut, puis **Exécuter**. Accepte les autorisations. Google prévient que l'application n'est pas vérifiée, car c'est ton propre script : **Paramètres avancés**, puis **Accéder à…**. Le journal doit afficher `Réponses : {"200":11}`.
5. **Déployer > Nouveau déploiement**, type **Application Web**. Exécuter en tant que : **moi**. Accès : **Tout le monde**. Déploie et copie l'adresse, qui finit par `/exec`.

Envoie cette adresse dans le projet. Elle n'est pas secrète : elle ne donne que les temps des bus. Ne colle jamais la clé dans une conversation. L'adresse sera mise dans la version suivante du simulateur.

Entre minuit et 5 h, l'étape 4 marche aussi, mais il y a trop peu de bus pour vérifier.

## Le script est déjà installé ?

Remplace tout le code par celui-ci et enregistre. La collecte suit au passage suivant. La v97 en a besoin pour placer les bus en direct : le relais renvoie en plus les départs annoncés à chaque arrêt. Même nombre de demandes à IDFM. Garde la même adresse : **Déployer > Gérer les déploiements > Modifier > Nouvelle version**.

## Changer quelque chose

Les réglages sont en haut de `Code.gs` : lignes, horaires, fréquence, plafond. Après un changement : **Déployer > Gérer les déploiements > Modifier > Nouvelle version**. L'adresse reste la même. Pour tout arrêter : exécuter **arreter**.

## Budget

| Heures de Paris, tous les jours | Une lecture toutes les | Lectures |
|---|---|---|
| 5 h à 7 h | 30 min | 4 |
| 7 h à 20 h | 5 min | 156 |
| 20 h à minuit | 15 min | 16 |
| **Total** | | **176** |

| Limite | Permis par jour | Utilisé |
|---|---|---|
| IDFM, service « requête par ligne » | 1 000 | 88 × 11 lignes = **968** |
| IDFM, service « requête globale », appelé ligne par ligne | 1 000 | 88 × 11 lignes = **968** |
| Apps Script, durée des déclencheurs | 90 min | **environ 20 à 50 min**, estimé avec 5 à 15 s par lecture et 1 à 2 s par passage sans lecture |
| Apps Script, appels vers l'extérieur | 20 000 | **1 936** |
| Propriétés, lectures et écritures | 50 000 | quelques milliers au plus, sauf affluence |
| Google Sheets, taille d'un fichier | 10 millions de cellules | 7 744 de plus par jour, soit environ 3 ans et demi |

- **Deux services, deux quotas** : IDFM les compte séparément et ils donnent les mêmes temps, vérifié sur 4 lignes le 29/12/2026. Les quotas sont lus dans leurs réponses.
- **Poids du tableur** : environ 0,5 Mo par jour, un onglet par mois. S'il devient lent, copie les vieux onglets dans un autre fichier puis supprime-les.
- **À surveiller la première semaine** : la durée réelle, dans **Exécutions**. Si elle approche 90 min par jour, passe de 5 à 10 minutes dans `PLAGES`.
- **Les visiteurs ne coûtent rien** : ils lisent la dernière lecture, sans appeler IDFM.
- **Trois arrêts de sécurité, pour chaque service** : compteur bloqué à 980, arrêt si IDFM annonce moins de 20 demandes restantes, pause de 30 min puis 1 h, 2 h… si IDFM refuse.
- **N'utilise pas la même clé dans un autre collecteur en même temps** : le quota est partagé. Le relais s'arrêterait, et le soir manquerait.
- Google accepte 30 exécutions en même temps par compte. Avec environ 1 s par lecture de la page (estimation), cela suffit pour des centaines de visiteurs.

Sources : [quotas Apps Script](https://developers.google.com/apps-script/guides/services/quotas), [déclencheurs](https://developers.google.com/apps-script/reference/script/clock-trigger-builder), [réponse JSON et redirection](https://developers.google.com/apps-script/guides/content), [taille des feuilles](https://support.google.com/drive/answer/37603).

## Testé et pas testé

- Testé : `essai_code.js` fait tourner `Code.gs` avec de faux services Google sur des journées entières, puis avec 11 vraies réponses d'IDFM. Aucune clé dans la réponse.
- Testé en vrai le 29/12/2026 chez Google : 11 lignes lues, réponse lisible depuis le simulateur ouvert en fichier, collecte automatique constatée à 11 h 30.
- Pas encore mesuré : la durée totale des déclencheurs sur une journée.
