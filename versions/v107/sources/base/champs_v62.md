# Champs ajoutés ou modifiés pour la v62

- `sim.nodes`, `sim.edges` : les 1 940 premiers noeuds sont inchangés, environ 440 noeuds et 750 brins régionaux s'ajoutent (A1 jusqu'à Roissy, A86, A3, avenues). `n_edges` et les indices de brins changent.
- `sim.od` : champs 9 et 10 ajoutés en fin de ligne, commune de départ et commune d'arrivée (indices dans `sim.communes`). Champs 1 à 8 inchangés.
- `sim.communes` : liste `{code, nom, lat, lon, groupe}`. Groupes : Paris, Seine-Saint-Denis, Val-d'Oise, Hauts-de-Seine, Val-de-Marne, Seine-et-Marne, Yvelines, Essonne, Roissy, Hors Île-de-France.
- `sim.od_communes` : `{catégorie: {n° de paire: [[départ, arrivée, part], ...]}}`, seulement pour les paires à plusieurs communes.
- `sim.origines`, `sim.origines_rues`, `sim.transports` : ajoutés à l'assemblage de la page.
- `sim.edges[17]` et `[18]` (charge de fond creuse et pointe) : charge fixe HORS trafic simulé.
- Moteur, une seule ligne : `var q = usage[i] * scaleMult + bg[i];` au lieu du maximum des deux.
- `params.local_ref_equiv_units` : 48,4 (34,8 avant). `params.insee_local_split` : 0,42 / 0,42 / 0,16.

Application : `python3 patch_v62.py <script v61> <script v62>` ; chaque remplacement échoue si le texte n'est pas trouvé exactement une fois.
