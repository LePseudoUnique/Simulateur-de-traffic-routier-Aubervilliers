# Données de la journée

- `controle_bus.csv` : retard des bus et du modèle, heure par heure.
- `variantes_du_profil.csv` : toutes les variantes essayées pour le profil.
- `paris_sites.json` : comptages de Paris, moyenne par heure et par point. `id` = arc de la Ville de Paris, `d` = distance à Aubervilliers en mètres, `q` = voitures par heure, heure de fin de comptage. Ville de Paris, licence ODbL. Export CSV du jeu « comptages-routiers-permanents », du 9 novembre au 18 décembre 2026, dans un cercle de 2,2 km autour de 48,8985 / 2,3790.
- `bus_heures.json`, `bus_lignes.json` : durées tirées des horaires d'Île-de-France Mobilités du mardi 12 janvier 2027.
- `niveaux/` : résultats du modèle pour plusieurs niveaux de trafic, 4 tirages.
- `scripts/` : programmes utilisés. Les chemins sont ceux du dossier de travail d'origine, à adapter.
