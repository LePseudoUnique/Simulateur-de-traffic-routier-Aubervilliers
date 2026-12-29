import sys,re
R=sys.argv[1]+'/';p=R+'LISEZMOI.md';t=open(p,encoding='utf8').read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a);t=t.replace(a,b)
i=t.index('## Ce qui change');j=t.index('### 12 ou 13 rues')
t=t[:i]+'''## Ce qui change

Cette version part de la v83. Le trafic et les résultats déjà publiés sont exactement les mêmes. Elle ajoute des cas, une alerte et un contrôle.

- **Le projet République se combine avec tous les autres choix**, y compris la fermeture définitive de la traversée. Avant, choisir l'un retirait l'autre.
- **Une alerte « Projet République non respecté »** apparaît dès qu'un choix contredit le projet : ville de départ, plan ou rue modifiée. Elle dit lequel et pourquoi. Rien n'est bloqué. Méthode et sources : `methode_projet_republique.md`.
- **Chaque résultat publié est vérifié sur 12 autres tirages de trajets.** Quand la conclusion change, la première page le dit. Méthode : `methode_controle_tirages.md`.
- **Bouton « Chercher un plan »** : si une rue est modifiée sans plan choisi, l'outil cherche des sens uniques adaptés. Avec un plan de filtres, la page dit pourquoi rien ne se recalcule.
- **CO2 et accidents** : un gain n'est annoncé que s'il reste net sans aucun trajet reporté vers un autre mode. Le défaut connu de la v83 est corrigé.

### Le projet République et la fermeture définitive

Heure de pointe, moyenne ± écart type. La fermeture définitive est comparée à la traversée rouverte.

| Transit dans les rues de quartier | 5 tirages publiés | 12 autres tirages |
|---|---|---|
| Fermeture définitive, sans plan | +41 % ± 23 (net) | **+64 % ± 18** (net) |
| Fermeture définitive, 12 rues | +9 % ± 15 (pas net) | **+31 % ± 18** (net) |
| Fermeture définitive, projet République | +37 % ± 22 (net) | **+45 % ± 12** (net) |
| Fermeture définitive, projet et 12 rues | +3 % ± 15 (pas net) | **+11 % ± 12** (pas net) |
| Traversée rouverte, projet République | +21 % ± 15 (net) | +20 % ± 14 (net) |
| Traversée rouverte, projet et 12 rues | -7 % ± 11 (pas net) | -9 % ± 9 (pas net) |
| Ville d'aujourd'hui, projet République | -7 % ± 5 (net) | -13 % ± 7 (net) |
| Ville d'aujourd'hui, projet et 12 rues | -28 % ± 6 (net) | -35 % ± 5 (net) |

**À retenir pour la mairie :**

- **Si la traversée ferme pour toujours, les 12 rues ne suffisent pas à éviter une hausse du transit.** Elle est d'environ 31 % sur les 12 tirages de contrôle. La page l'écrit maintenant en premier, à la place de « pas net ».
- **Avec le projet République en plus, la hausse n'est plus nette, mais elle reste probable** : le transit augmente dans 13 tirages sur 17. En échange, les trajets en voiture dans la ville durent environ 7 % de plus (9 % au contrôle), et les petites rues portent environ 9 % de voitures en plus.
- **Cette combinaison est une hypothèse, pas un projet annoncé.** Le calcul suppose que les bus et les vélos traversent la partie fermée. Le résultat est donc plutôt favorable.
- Pour la ville d'aujourd'hui et la traversée rouverte, le contrôle confirme les résultats publiés des plans de sens uniques.

'''+t[j:]
r('version 83\n','version 84\n');r('Ouvrir `simulateur_v83.html`','Ouvrir `simulateur_v84.html`')
r('- **v82.1** : voitures animées réparées.',"- **v83** : quai Adrien Agnés et rue du Landy corrigés, trafic et résultats entièrement recalculés, forme des accidents selon la gravité. `methode_corrections_rues.md`\n- **v82.1** : voitures animées réparées.")
t,n=re.subn(r"- \*\*Défaut connu, corrigé dans la v84\*\*.*\n","""- **Les 5 tirages publiés sont optimistes pour la fermeture définitive.** Les tableaux et la carte viennent toujours de ces 5 tirages. Le contrôle porte sur le transit, les voitures dans la ville, les petites rues et la durée des trajets, pas sur les bus, le CO2, les accidents ni les listes de rues.
- **Le plan à 13 rues inverse la rue Auvry**, qui est probablement sur un itinéraire de remplacement du Département. Le plan schématique ne permet pas de trancher : à confirmer avec le Département.
- La solidité (11 jeux d'hypothèses) n'est pas calculée avec le projet République. Le projet avec les filtres ou les 13 rues n'est calculé que sur un seul tirage.
""",t);assert n==1
i=t.index('## Vérifications');j=t.index('## Fichiers')
t=t[:i]+'@@VERIF@@\n\n'+t[j:]
r('- `methode_corrections_rues.md` : les corrections',"- `methode_projet_republique.md` : le projet combiné aux autres choix, et l'alerte. `methode_controle_tirages.md` : le contrôle sur 12 autres tirages.\n- `methode_corrections_rues.md` : les corrections")
r("- **Refaire l'effet heure par heure**","""- **Changer ce que le projet République demande** : `calcul/projet_republique_regles.json`, puis `construire.sh`.
- **Publier une autre combinaison avec le projet** : `PROJET` dans `sources/cas.js`, puis `bash sources/projet.sh` (environ 45 min), le contrôle ci-dessous, puis `construire.sh`.
- **Refaire le contrôle sur 12 autres tirages**, après un changement de trafic, de plan ou de rue : dans `sources/`, `node controle_tirages.js donnees_page.json moteur.js ../tirages plan2/rend.json controle_tirages.json` (environ 1 h), puis `construire.sh`. Un contrôle périmé est signalé et n'est pas affiché.
- **Refaire l'effet heure par heure**""")
r("le CO2 et les accidents, puis `construire.sh`. Compter environ 4 heures","le CO2 et les accidents, le contrôle sur 12 autres tirages, puis `construire.sh`. Compter environ 5 heures")
r("La v83 n'a été essayée","La v84 n'a été essayée")
open(p,'w',encoding='utf8').write(t)
