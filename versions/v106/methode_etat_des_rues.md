# Changer l'état d'une rue

La ville de départ n'est plus figée dans le programme. Elle est décrite dans un tableau : `calcul/etat_des_rues.csv`. Une rue fermée, rouverte ou remise dans un autre sens = une ligne.

## Les trois situations

- **Avec les travaux** (`aujourdhui`) : la ville d'aujourd'hui. Les plans sont choisis dans cette situation.
- **Traversée rouverte** (`rouverte`) : la ville d'avant le chantier, la seule comparable aux comptages.
- **Fermeture définitive** (`definitive`) : hypothèse à tester. Aucune annonce trouvée au 26 décembre 2026.

## Ajouter une ligne

| Colonne | Contenu |
|---|---|
| `rue` | nom de la rue |
| `noeud_a`, `noeud_b` | identifiants OpenStreetMap des deux carrefours du tronçon |
| `action` | `ferme`, `sens_a_b` (sens unique de a vers b), `sens_b_a`, ou `ajoute_a_b` (ouvre un sens) |
| `situations` | une ou plusieurs situations, séparées par une virgule |
| `du`, `au` | dates, affichées dans la fiche de la rue |
| `source` | lien vers l'arrêté, l'annonce ou la carte |
| `remarque` | précision libre |

## Recalculer

1. `bash sources/situations.sh` : environ 15 minutes sur 4 cœurs. Le mode `essai` va plus vite, pour vérifier la ligne.
2. `bash sources/construire.sh page.html` : quelques secondes.

Les plans restent les mêmes. Après un gros changement, la recherche adapte les sens uniques et les filtres, mais une nouvelle recherche complète est préférable.

Pour essayer une rue sans rien recalculer, « modifier une rue » dans la page suffit.

Pour un chantier qui a un début et une fin, sans refaire les plans : `calcul/travaux.csv`, voir `methode_travaux_dates.md`.
