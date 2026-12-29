# Installer le relais des bus dans Google Apps Script

À faire une fois, sur un ordinateur : l'éditeur Apps Script est peu pratique sur téléphone. Ensuite, le simulateur lit les bus sur tous les appareils.

Utilisez un compte Google **personnel** : un compte d'entreprise peut interdire l'accès à « Tout le monde ».

1. Créez une feuille sur https://sheets.new et nommez-la « Bus Aubervilliers ». Ouvrez **Extensions > Apps Script**.
2. Effacez le code affiché, collez tout le contenu de `Code.gs`, enregistrez.
3. À gauche, **Paramètres du projet** (roue dentée), tout en bas, **Propriétés du script** : ajoutez `CLE_IDFM` et votre clé IDFM (PRIM). Enregistrez.
4. Revenez à l'éditeur, choisissez la fonction **installer** en haut, puis **Exécuter**. Acceptez les autorisations. Google prévient que l'application n'est pas vérifiée, car c'est votre propre script : **Paramètres avancés**, puis **Accéder à…**. Le journal doit afficher `Réponses : {"200":11}`.
5. **Déployer > Nouveau déploiement**, type **Application Web**. Exécuter en tant que : **moi**. Accès : **Tout le monde**. Déployez et copiez l'adresse, qui finit par `/exec`.

Envoyez cette adresse dans le projet. Elle n'est pas secrète : elle ne donne que les temps des bus. Ne collez jamais la clé dans une conversation. L'adresse sera mise dans la version suivante du simulateur.

Entre minuit et 5 h, l'étape 4 marche aussi, mais il y a trop peu de bus pour vérifier.

## Changer quelque chose

Les réglages sont en haut de `Code.gs` : lignes, horaires, fréquence, plafond. Après un changement : **Déployer > Gérer les déploiements > Modifier > Nouvelle version**. L'adresse reste la même. Pour tout arrêter : exécuter **arreter**.

## Budget

| Heures de Paris, tous les jours | Une lecture toutes les | Lectures |
|---|---|---|
| 5 h à 7 h | 30 min | 4 |
| 7 h à 10 h | 10 min | 18 |
| 10 h à 16 h | 15 min | 24 |
| 16 h à 20 h | 10 min | 24 |
| 20 h à minuit | 15 min | 16 |
| **Total** | | **86** |

| Limite | Permis par jour | Utilisé |
|---|---|---|
| IDFM, demandes par ligne | 1 000 (lu dans les réponses de l'API le 29/12/2026) | 86 × 11 lignes = **946** |
| Apps Script, durée des déclencheurs | 90 min | **environ 15 à 30 min**, estimé avec 5 à 15 s par lecture et 1 à 2 s par passage sans lecture |
| Apps Script, appels vers l'extérieur | 20 000 | **946** |
| Propriétés, lectures et écritures | 50 000 | quelques milliers au plus, sauf affluence |
| Google Sheets, taille d'un fichier | 10 millions de cellules | 3 784 de plus par jour, soit environ 7 ans |

- **Les visiteurs ne coûtent rien** : ils lisent la dernière lecture, sans appeler IDFM.
- **Trois arrêts de sécurité** : compteur bloqué à 980, arrêt si IDFM annonce moins de 20 demandes restantes, pause de 30 min puis 1 h, 2 h… si IDFM refuse.
- **N'utilisez pas la même clé dans un autre collecteur en même temps** : le quota est partagé. Le relais s'arrêterait, et le soir manquerait.
- Google accepte 30 exécutions en même temps par compte. Avec environ 1 s par lecture de la page (estimation), cela suffit pour des centaines de visiteurs.

Sources : [quotas Apps Script](https://developers.google.com/apps-script/guides/services/quotas), [déclencheurs](https://developers.google.com/apps-script/reference/script/clock-trigger-builder), [réponse JSON et redirection](https://developers.google.com/apps-script/guides/content), [taille des feuilles](https://support.google.com/drive/answer/37603).

## Testé et pas testé

- Testé : `essai_code.js` fait tourner `Code.gs` avec de faux services Google sur des journées entières, puis avec 11 vraies réponses d'IDFM. Aucune clé dans la réponse.
- **Pas testé : l'exécution chez Google**, qui demande votre compte. La lecture depuis le simulateur a été essayée avec un serveur qui imite la redirection de Google.
