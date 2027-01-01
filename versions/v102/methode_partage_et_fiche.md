# Partager un scénario et imprimer une fiche (v82)

Bouton « Partager », en haut de la page.

## Le lien

Il contient seulement : la version, la situation de la ville, le plan, le moment de la journée, les projets ajoutés (avenue de la République, ligne 15), les réglages et les rues modifiées à la main.

**Jamais d'adresse.** Les textes tapés dans « Ma rue » et « Mon trajet » sont gardés à part, dans `page/moi.js`. `page/partage.js` ne les lit pas.

- Si l'outil est en ligne, c'est une adresse web complète. Tout est après le signe `#`, une partie que le navigateur n'envoie pas au serveur (RFC 3986, section 3.5 : https://www.rfc-editor.org/rfc/rfc3986#section-3.5).
- Si l'outil est ouvert comme un fichier, c'est un code court, à envoyer avec le fichier. La personne le colle dans « Ouvrir un scénario reçu ».
- Chaque valeur reçue est vérifiée. Une valeur inconnue est ignorée, et la page le dit.
- Le code reprend la liste complète : rues, filtres, 20 km/h, ce qui est gardé. Les tronçons proposés y sont notés par leur numéro : si une version change le réseau, un code plus ancien peut perdre des rues ou déplacer un filtre. La page prévient quand le code vient d'une autre version.
- Les chiffres sont recalculés à l'ouverture. Une autre version de l'outil peut donc donner d'autres chiffres.

Pour ajouter un réglage au lien : une ligne dans `lienCode()` et une dans `lienLire()`.

## La fiche

Une page A4 : le plan, la carte de la ville, les chiffres avec leur marge, les rues modifiées, les contreparties, le CO2 et les accidents (même règle d'annonce que la page), les rues qui se chargent et s'allègent le plus, et ce qu'il faut savoir sur la fiabilité. Elle reprend les chiffres de la page affichée, sans autre calcul. Si le texte est trop long, elle est un peu réduite. Les listes trop longues finissent par « et N de plus ».

Contrôle : `sources/tests/partage.js` (`PARTIE=1` à `4` pour lancer les parties en parallèle) : tous les plans dans les trois situations, une seule page A4, aucune adresse, liens abîmés refusés, téléphone.
