# Rue du Landy (RD20) — état des lieux après réouverture

Deuxième pièce du pipeline, 1er janvier 2027. Manque n°1 de
l'inventaire mesuré/estimé/manquant. Règle : fait sourcé daté ≠
estimation ; ce qui est introuvable publiquement est dit comme tel.
Le simulateur n'est pas modifié, aucun courrier envoyé.

## Faits sourcés

| Fait | Source | Date |
|---|---|---|
| Tronçon Félix-Faure–Heurtault remis en double sens, travaux achevés le 18 déc. | Ville d'Aubervilliers, page travaux | 19 déc. 2026 |
| Sens unique Félix-Faure → Heurtault depuis le 15 mars 2024, 18 mois annoncés, chantier logements 19 rue du Landy | Ville d'Aubervilliers | 15 mars 2024 |
| Chantier Département 8 juin – 15 nov. 2026, quai Lucien-Lefranc → Félix-Faure : carrefour reconfiguré, pistes cyclables protégées, étanchéité du pont, trottoirs, espace planté | Département Seine-Saint-Denis | publié 29 juin 2026, maj 17 août 2026 |
| Pont fermé jusqu'en août 2026 (piétons sur un trottoir), puis rouvert un seul sens vers le centre | Département | 2026 |
| « Premiers travaux » de sécurisation du pont et de ses abords ; présentation et concertation de septembre 2026 jusqu'en 2027 | Département | 2026 |
| Axe traversé par 10 000 à 15 000 véhicules/jour avant travaux | Presse (actu.fr, 4 juin 2026), repris par Wikipédia | juin 2026 |
| ERD022 : élargissement unilatéral sud de la RD20 entre limite Saint-Denis et Félix-Faure, emprise globale 28 m, 3 558 m², bénéficiaire Département | PLUi Plaine Commune, révision approuvée 16 déc. 2025, partie 5 | 16 déc. 2025 |
| Aménagement cyclable RD20 complément ligne 3 du Plan vélo métropolitain, subvention votée | Métropole du Grand Paris, délib. CM2026/10/13/19-2 | 13 oct. 2026 |
| Rue Heurtault barrée jusqu'au 8 janv. 2027 ; rue du Port sens unique temporaire depuis 19 oct. 2026 (~16 mois) | Ville d'Aubervilliers | déc. 2026 |

Sources :
- https://aubervilliers.fr/Tout-savoir-sur-les-travaux-pres-de-chez-vous
- https://www.aubervilliers.fr/Mise-en-sens-unique-de-la-rue-du-Landy
- https://seinesaintdenis.fr/actualite/deplacements-amenagement/Aubervilliers-la-rue-du-Landy-refaite-a-neuf/
- https://plainecommune.fr/fileadmin/user_upload/Portail_Plaine_Commune/LA_DOC/PROJET_DE_TERRITOIRE/PLUI/PLUi_Exutoire/TOME_4-REGLEMENT_ECRIT_ET_GRAPHIQUE/TOME_4-REGLEMENT_ECRIT/4-1-5_Partie_5_Listes_des_ER_SL_PAPAG/4-1-5_Listes_des_ER_SL_PAPAG.pdf
- https://www.metropolegrandparis.fr/sites/default/files/media/document/19-2-%20DEL%20Plan%20velo%20Aubervilliers.PDF

## Introuvable publiquement au 1er janvier 2027

- **Comptages après réouverture** (19 déc. 2026) : aucun. Ni Ville,
  ni Département, ni DRIEAT (aucun point RD20 dans le jeu 2022-2024),
  ni presse. La fourchette 10 000-15 000 véh/j est d'avant travaux,
  sans année, sens ni méthode publiés.
- **Nombre de voies avant/après** et capacité automobile du tronçon
  refait : non publiés. Pistes protégées et trottoirs rénovés sont
  annoncés, pas le profil en travers chiffré.
- **État définitif du tronçon du pont / quai Lucien-Lefranc** :
  réouverture partielle en août puis travaux jusqu'au 15 nov. 2026
  annoncés ; aucun bilan public de fin de chantier retrouvé, et le
  Département parle de « premiers travaux », concertation jusqu'en
  2027 — le plan définitif n'est donc pas arrêté publiquement.
- **Affectation de l'ERD022** (28 m) : voirie, bénéficiaire
  Département ; répartition future entre chaussée, pistes, trottoirs
  et plantations inconnue. Un élargissement réservé ne dit pas si la
  capacité automobile augmentera.
- **Reports** pendant les fermetures (Waldeck-Rochet, Félix-Faure,
  rue du Port) : déviations annoncées, aucun comptage de report publié.

## Ce que ça change pour le simulateur

- **Aucune valeur nouvelle à brancher** : pas de comptage après
  réouverture, donc le Landy reste « manquant » dans l'inventaire.
  Ne pas caler sur 10 000-15 000 véh/j comme si c'était mesuré :
  c'est une fourchette de presse d'avant travaux.
- **Incertitude à afficher** : sens de circulation restauré le
  19 déc. 2026 (fait), capacité et trafic après réouverture
  inconnus ; effet sur l'attractivité de l'itinéraire de transit
  indéterminé tant que voies et comptages ne sont pas publics.
  Contexte perturbant à signaler : Heurtault barrée jusqu'au
  8 janv. 2027 et rue du Port en sens unique temporaire faussent
  toute observation immédiate.
- **Qualification** : mixte/incertain. Favorable : pistes protégées,
  carrefour sécurisé. Défavorable ou neutre : double sens restauré
  sans réduction de capacité annoncée, ERD022 pouvant à terme
  élargir l'emprise.
- **Prochaine source possible** : demande de données au Département
  (capteurs et comptages directionnels attestés, transmis à la
  demande) — une démarche a déjà été engagée fin décembre 2026,
  vérifier son état avant d'en déposer une nouvelle ; ou comptage terrain après le
  8 janv. 2027, une fois Heurtault rouverte.
